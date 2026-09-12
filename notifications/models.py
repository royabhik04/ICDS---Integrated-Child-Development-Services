from django.db import models
from django.utils import timezone
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from accounts.models import User


class RiskAlert(models.Model):
    """System-generated risk notification triggered by anomalous health, nutrition, or stock metrics."""

    ALERT_SAM = 'GROWTH_DROP_SAM'
    ALERT_MAM = 'GROWTH_DROP_MAM'
    ALERT_VACCINE = 'IMMUNIZATION_OVERDUE'
    ALERT_NUTRITION = 'MISSED_NUTRITION'
    ALERT_HIGH_RISK_PREG = 'HIGH_RISK_PREGNANCY'
    ALERT_LOW_STOCK = 'LOW_INVENTORY'
    ALERT_DATA_QUALITY = 'DATA_QUALITY_ISSUE'
    ALERT_ATTENDANCE = 'MISSED_ATTENDANCE'

    ALERT_TYPE_CHOICES = [
        (ALERT_SAM, 'Child Growth Anomaly - SAM Detected'),
        (ALERT_MAM, 'Child Growth Anomaly - MAM Detected'),
        (ALERT_VACCINE, 'Overdue Immunization (>14 Days)'),
        (ALERT_NUTRITION, 'Consecutive Missed Nutrition Services'),
        (ALERT_HIGH_RISK_PREG, 'High-Risk Pregnancy Flagged'),
        (ALERT_LOW_STOCK, 'Critical Low Stock / Stock-out Warning'),
        (ALERT_DATA_QUALITY, 'Data Quality Anomaly / Incomplete Record'),
        (ALERT_ATTENDANCE, 'Chronic Beneficiary Absence (>5 Consecutive Days)'),
    ]

    SEVERITY_CHOICES = [
        ('CRITICAL', 'Critical (Immediate Action Required)'),
        ('HIGH', 'High Priority'),
        ('MEDIUM', 'Medium Priority'),
        ('LOW', 'Low Priority'),
        ('INFO', 'Informational'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Active / Unresolved'),
        ('IN_PROGRESS', 'In Progress / Assigned to Follow-up'),
        ('RESOLVED', 'Resolved & Verified'),
        ('ESCALATED', 'Escalated to CDPO / Medical Officer'),
    ]

    alert_type = models.CharField(max_length=35, choices=ALERT_TYPE_CHOICES, db_index=True)
    severity = models.CharField(max_length=15, choices=SEVERITY_CHOICES, default='HIGH', db_index=True)
    
    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='risk_alerts')
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, null=True, blank=True, related_name='risk_alerts')
    
    title = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE', db_index=True)
    
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_alerts')
    resolution_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Risk Alert'
        verbose_name_plural = 'Risk Alerts'
        indexes = [
            models.Index(fields=['centre', 'status', 'severity']),
            models.Index(fields=['status', '-created_at']),
        ]

    def __str__(self):
        return f"[{self.severity}] {self.title} ({self.centre.centre_code})"


class Notification(models.Model):
    """User-targeted system notifications and dispatch badges."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=150)
    message = models.TextField()
    link_url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return f"To {self.user.username}: {self.title} ({'Read' if self.is_read else 'Unread'})"
