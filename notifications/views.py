from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import RiskAlert
from services.jurisdiction import scope_queryset_by_centre


@login_required
def alerts_list_view(request):
    """Lists automated risk alerts with severity and status filters."""
    alerts = scope_queryset_by_centre(
        RiskAlert.objects.select_related('centre', 'beneficiary').all(),
        request.user
    )

    severity = request.GET.get('severity', '').strip()
    status = request.GET.get('status', '').strip()

    if severity:
        alerts = alerts.filter(severity=severity)
    if status:
        alerts = alerts.filter(status=status)

    return render(request, 'notifications/alerts_list.html', {
        'alerts': alerts,
        'selected_severity': severity,
        'selected_status': status,
        'severity_choices': RiskAlert.SEVERITY_CHOICES,
        'status_choices': RiskAlert.STATUS_CHOICES,
    })


@login_required
def resolve_alert_view(request, pk):
    """Marks a risk alert as resolved."""
    alerts_qs = scope_queryset_by_centre(RiskAlert.objects.all(), request.user)
    alert = get_object_or_404(alerts_qs, pk=pk)

    if request.method == 'POST':
        alert.status = 'RESOLVED'
        alert.resolved_at = timezone.now()
        alert.resolved_by = request.user
        alert.resolution_notes = request.POST.get('resolution_notes', 'Resolved by authorized officer.')
        alert.save()
        messages.success(request, f"Alert '{alert.title}' marked as resolved.")

    return redirect('alerts_list')
