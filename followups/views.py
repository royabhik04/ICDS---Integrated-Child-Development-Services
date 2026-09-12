from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import FollowUpCase
from outcomes.models import OutcomeRecord
from services.jurisdiction import scope_queryset_by_centre


@login_required
def followup_list_view(request):
    """Lists closed-loop follow-up cases with priority and status filters."""
    cases = scope_queryset_by_centre(
        FollowUpCase.objects.select_related('beneficiary', 'centre', 'assigned_to').all(),
        request.user
    )

    priority = request.GET.get('priority', '').strip()
    status = request.GET.get('status', '').strip()

    if priority:
        cases = cases.filter(priority=priority)
    if status:
        cases = cases.filter(status=status)

    return render(request, 'followups/followup_list.html', {
        'cases': cases,
        'selected_priority': priority,
        'selected_status': status,
        'priority_choices': FollowUpCase.PRIORITY_CHOICES,
        'status_choices': FollowUpCase.STATUS_CHOICES,
    })


@login_required
def followup_detail_view(request, pk):
    """Inspects a follow-up case, records field action taken, and enables supervisor sign-off."""
    cases_qs = scope_queryset_by_centre(FollowUpCase.objects.all(), request.user)
    case = get_object_or_404(cases_qs, pk=pk)

    if request.method == 'POST':
        action = request.POST.get('form_action')

        if action == 'record_action':
            intervention_type = request.POST.get('intervention_type')
            action_taken = request.POST.get('action_taken_summary', '').strip()
            case.intervention_type = intervention_type
            case.action_taken_summary = action_taken
            case.visit_completed_at = timezone.now()
            case.status = 'VISIT_COMPLETED'
            case.save()
            messages.success(request, f"Field visit & action recorded for Case {case.case_code}.")

        elif action == 'verify_resolve':
            case.verified_by = request.user
            case.verified_at = timezone.now()
            case.status = 'VERIFIED_RESOLVED'
            remarks = request.POST.get('verification_remarks', 'Verified by supervisor.')
            case.remarks = remarks
            case.save()
            
            # If linked to alert, resolve the alert as well
            if case.alert:
                case.alert.status = 'RESOLVED'
                case.alert.resolved_at = timezone.now()
                case.alert.resolved_by = request.user
                case.alert.save()

            OutcomeRecord.objects.get_or_create(
                followup_case=case,
                defaults={
                    'beneficiary': case.beneficiary,
                    'initial_condition': case.reason,
                    'intervention_details': case.action_taken_summary or 'Targeted nutrition & counseling',
                    'current_condition': 'Stabilized following completed field intervention and supervisor review.',
                    'outcome_status': 'GRADUATED_RESOLVED',
                    'evaluated_by': request.user,
                    'remarks': remarks,
                }
            )

            messages.success(request, f"Case {case.case_code} officially verified and resolved.")

        return redirect('followup_detail', pk=case.id)

    outcome_records = case.outcome_records.all()

    return render(request, 'followups/followup_detail.html', {
        'case': case,
        'outcome_records': outcome_records,
        'intervention_choices': FollowUpCase.INTERVENTION_CHOICES,
    })
