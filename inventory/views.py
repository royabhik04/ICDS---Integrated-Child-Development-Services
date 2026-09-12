from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import InventoryItem, StockTransaction
from services.jurisdiction import scope_queryset_by_centre
from services.risk_engine import process_stock_alert


@login_required
def inventory_list_view(request):
    """Lists Anganwadi Centre inventory balances with low-stock and category filters."""
    items = scope_queryset_by_centre(
        InventoryItem.objects.select_related('centre').all(),
        request.user
    )

    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        items = items.filter(status=status_filter)

    return render(request, 'inventory/inventory_list.html', {
        'items': items,
        'status_filter': status_filter,
        'status_choices': InventoryItem.STATUS_CHOICES,
    })
