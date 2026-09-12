from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import PregnancyRecord
from services.jurisdiction import scope_queryset_by_centre


@login_required
def maternal_list_view(request):
    """Lists maternal pregnancy tracking records with high-risk filters."""
    records = scope_queryset_by_centre(
        PregnancyRecord.objects.select_related('beneficiary', 'beneficiary__centre').all(),
        request.user,
        centre_path='beneficiary__centre'
    )

    high_risk_only = request.GET.get('high_risk') == '1'
    if high_risk_only:
        records = records.filter(is_high_risk=True)

    return render(request, 'maternal/maternal_list.html', {
        'records': records,
        'high_risk_only': high_risk_only,
    })
