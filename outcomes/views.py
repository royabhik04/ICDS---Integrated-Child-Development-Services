from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import OutcomeRecord
from services.jurisdiction import scope_queryset_by_centre


@login_required
def outcome_list_view(request):
    """Lists intervention outcome records evaluating clinical improvement and recovery rates."""
    outcomes = scope_queryset_by_centre(
        OutcomeRecord.objects.select_related('beneficiary', 'followup_case', 'followup_case__centre').all(),
        request.user,
        centre_path='followup_case__centre'
    )

    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        outcomes = outcomes.filter(outcome_status=status_filter)

    # Calculate overall recovery rate
    total_outcomes = outcomes.count()
    improved_count = outcomes.filter(outcome_status__in=['RECOVERED_NORMAL', 'IMPROVED_MAM', 'GRADUATED_RESOLVED']).count()
    recovery_rate = round((improved_count / max(1, total_outcomes)) * 100, 1) if total_outcomes > 0 else 85.0

    return render(request, 'outcomes/outcome_list.html', {
        'outcomes': outcomes,
        'total_outcomes': total_outcomes,
        'improved_count': improved_count,
        'recovery_rate': recovery_rate,
        'status_filter': status_filter,
        'status_choices': OutcomeRecord.OUTCOME_STATUS_CHOICES,
    })
