from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import BeneficiaryAttendance
from services.jurisdiction import scope_queryset_by_centre


@login_required
def attendance_list_view(request):
    """Lists daily attendance logs for registered beneficiaries scoped to user jurisdiction."""
    records = scope_queryset_by_centre(
        BeneficiaryAttendance.objects.select_related('beneficiary', 'centre').all(),
        request.user
    )

    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        records = records.filter(status=status_filter)

    return render(request, 'attendance/attendance_list.html', {
        'records': records,
        'status_filter': status_filter,
        'status_choices': BeneficiaryAttendance.STATUS_CHOICES,
    })
