from django.db import models
from accounts.models import User


class AuditLog(models.Model):
    """System-wide audit trail recording critical user actions and entity state mutations."""

    ACTION_CHOICES = [
        ('CREATE', 'Record Created'),
        ('UPDATE', 'Record Updated'),
        ('DELETE', 'Record Deleted'),
        ('LOGIN', 'User Logged In'),
        ('LOGOUT', 'User Logged Out'),
        ('EXPORT', 'Data Report Exported (PDF/Excel)'),
        ('ALERT_RESOLVED', 'Risk Alert Marked Resolved'),
        ('FOLLOWUP_VERIFIED', 'Follow-up Case Verified & Signed Off'),
        ('JURISDICTION_OVERRIDE', 'Administrative Jurisdiction Override'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    action_type = models.CharField(max_length=30, choices=ACTION_CHOICES, db_index=True)
    module_name = models.CharField(max_length=50, db_index=True)
    target_model = models.CharField(max_length=100)
    target_object_id = models.CharField(max_length=100)
    
    old_values = models.JSONField(default=dict, blank=True)
    new_values = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        indexes = [
            models.Index(fields=['module_name', 'action_type']),
            models.Index(fields=['user', '-timestamp']),
        ]

    def __str__(self):
        user_name = self.user.username if self.user else 'System'
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M')}] {user_name} - {self.action_type} on {self.target_model} #{self.target_object_id}"
