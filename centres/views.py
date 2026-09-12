from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import AnganwadiCentre
from services.jurisdiction import scope_queryset_by_centre
from beneficiaries.models import Beneficiary
from dashboard.models import CentrePerformanceScore


@login_required
def centre_list_view(request):
    """Lists Anganwadi Centres within user jurisdiction with infrastructure scores and status."""
    centres = scope_queryset_by_centre(
        AnganwadiCentre.objects.select_related('sector', 'sector__block', 'sector__block__district').all(),
        request.user,
        centre_path='id'
    )

    query = request.GET.get('q', '').strip()
    if query:
        centres = centres.filter(name__icontains=query) | centres.filter(centre_code__icontains=query)

    return render(request, 'centres/centre_list.html', {
        'centres': centres,
        'search_query': query,
    })


@login_required
def centre_detail_view(request, pk):
    """Detailed profile for an Anganwadi Centre including infrastructure checklist, staff, and beneficiaries."""
    centres_qs = scope_queryset_by_centre(AnganwadiCentre.objects.all(), request.user, centre_path='id')
    centre = get_object_or_404(centres_qs, pk=pk)

    beneficiaries = Beneficiary.objects.filter(centre=centre, status='ACTIVE')
    latest_cpi = CentrePerformanceScore.objects.filter(centre=centre).order_by('-month_year').first()
    assigned_workers = centre.assigned_workers.filter(is_active=True)

    return render(request, 'centres/centre_detail.html', {
        'centre': centre,
        'beneficiaries_count': beneficiaries.count(),
        'children_count': beneficiaries.filter(category=Beneficiary.CATEGORY_CHILD).count(),
        'pregnant_count': beneficiaries.filter(category=Beneficiary.CATEGORY_PREGNANT).count(),
        'lactating_count': beneficiaries.filter(category=Beneficiary.CATEGORY_LACTATING).count(),
        'latest_cpi': latest_cpi,
        'assigned_workers': assigned_workers,
    })
