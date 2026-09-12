from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import GrowthRecord
from children.models import ChildProfile
from services.jurisdiction import scope_queryset_by_centre
from services.growth_engine import evaluate_child_growth
from services.risk_engine import process_growth_alert


@login_required
def growth_list_view(request):
    """Lists growth monitoring records scoped to user jurisdiction with malnutrition status filters."""
    records = scope_queryset_by_centre(
        GrowthRecord.objects.select_related('child__beneficiary', 'child__beneficiary__centre').all(),
        request.user,
        centre_path='child__beneficiary__centre'
    )

    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        records = records.filter(overall_status=status_filter)

    return render(request, 'growth/growth_list.html', {
        'records': records,
        'status_filter': status_filter,
        'status_choices': GrowthRecord.OVERALL_STATUS_CHOICES,
    })


@login_required
def growth_create_view(request):
    """
    Logs a new child growth measurement, auto-calculates WHO LMS Z-scores,
    categorizes risk status, and triggers automated alerts if acute malnutrition is detected.
    """
    child_id = request.GET.get('child') or request.POST.get('child')
    child = None
    if child_id:
        child = get_object_or_404(ChildProfile, pk=child_id)

    children = scope_queryset_by_centre(
        ChildProfile.objects.select_related('beneficiary', 'beneficiary__centre').filter(beneficiary__status='ACTIVE'),
        request.user,
        centre_path='beneficiary__centre'
    )

    if request.method == 'POST':
        child_id = request.POST.get('child')
        child = get_object_or_404(children, pk=child_id)
        
        measurement_date_str = request.POST.get('measurement_date')
        from datetime import datetime
        measurement_date = datetime.strptime(measurement_date_str, '%Y-%m-%d').date()

        weight_kg = float(request.POST.get('weight_kg'))
        height_cm = float(request.POST.get('height_cm'))
        muac_mm = request.POST.get('muac_mm')
        muac_mm_val = float(muac_mm) if muac_mm else None
        bilateral_edema = request.POST.get('bilateral_edema') == 'on'
        remarks = request.POST.get('remarks', '').strip()

        # Execute WHO Growth LMS Evaluation Engine
        eval_res = evaluate_child_growth(
            child_profile=child,
            measurement_date=measurement_date,
            weight_kg=weight_kg,
            height_cm=height_cm,
            muac_mm=muac_mm_val,
            bilateral_edema=bilateral_edema
        )

        growth_record = GrowthRecord.objects.create(
            child=child,
            measurement_date=measurement_date,
            age_in_months_at_measurement=eval_res['age_months'],
            weight_kg=weight_kg,
            height_cm=height_cm,
            muac_mm=muac_mm_val,
            bilateral_edema=bilateral_edema,
            wfa_zscore=eval_res['wfa_zscore'],
            hfa_zscore=eval_res['hfa_zscore'],
            wfh_zscore=eval_res['wfh_zscore'],
            wfa_classification=eval_res['wfa_classification'],
            hfa_classification=eval_res['hfa_classification'],
            wfh_classification=eval_res['wfh_classification'],
            overall_status=eval_res['overall_status'],
            recorded_by=request.user,
            remarks=remarks,
        )

        # Trigger automated risk evaluation & follow-up assignment
        alert = process_growth_alert(growth_record)
        if alert:
            messages.warning(request, f"Risk Alert Generated: {alert.title}. Follow-up case created.")
        else:
            messages.success(request, f"Growth record logged successfully for {child.beneficiary.full_name} (Status: {growth_record.get_overall_status_display()}).")

        return redirect('beneficiary_detail', pk=child.beneficiary.id)

    return render(request, 'growth/growth_form.html', {
        'selected_child': child,
        'children': children,
    })
