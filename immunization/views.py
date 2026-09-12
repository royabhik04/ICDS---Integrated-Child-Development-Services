from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ImmunizationRecord, VaccineSchedule
from services.jurisdiction import scope_queryset_by_centre


@login_required
def immunization_list_view(request):
    """Lists child immunization compliance records with overdue and due filters."""
    records = scope_queryset_by_centre(
        ImmunizationRecord.objects.select_related('child__beneficiary', 'child__beneficiary__centre', 'vaccine').all(),
        request.user,
        centre_path='child__beneficiary__centre'
    )

    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        records = records.filter(status=status_filter)

    return render(request, 'immunization/immunization_list.html', {
        'records': records,
        'status_filter': status_filter,
        'status_choices': ImmunizationRecord.STATUS_CHOICES,
    })
