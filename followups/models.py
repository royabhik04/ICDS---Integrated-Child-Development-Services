from django.db import models
from django.utils import timezone
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from accounts.models import User
from notifications.models import RiskAlert


class FollowUpCase(models.Model):
    """Closed-loop case management tracking home visits, clinical referrals, and interventions."""

    PRIORITY_CHOICES = [
        ('CRITICAL', 'Critical Priority (24–48 Hours)'),
        ('HIGH', 'High Priority (Within 7 Days)'),
        ('MEDIUM', 'Medium Priority (Within 14 Days)'),
        ('LOW', 'Low / Routine Priority'),
    ]

    STATUS_CHOICES = [
        ('PENDING_VISIT', 'Pending Home Visit / Action'),
        ('VISIT_COMPLETED', 'Action Taken / Visit Completed'),
        ('UNDER_OBSERVATION', 'Under Observation (30-Day Follow-up)'),
        ('VERIFIED_RESOLVED', 'Supervisor Verified & Resolved'),
        ('ESCALATED_HOSPITAL', 'Escalated to Medical Officer / NRC'),
    ]

    INTERVENTION_CHOICES = [
        ('HOME_VISIT_COUNSELING', 'Home Visit & Infant/Young Child Feeding Counseling'),
        ('SUPPLEMENTARY_NUTRITION', 'Enhanced Supplementary Nutrition / Double THR'),
        ('NRC_REFERRAL', 'Referral to Nutrition Rehabilitation Centre (NRC)'),
        ('VACCINATION_SESSION', 'Special Immunization Outreach Visit'),
        ('MEDICAL_CHECKUP', 'Primary Health Centre (PHC) Medical Checkup'),
        ('OTHER', 'Other Targeted Intervention'),
    ]

    case_code = models.CharField(max_length=50, unique=True, db_index=True, help_text="e.g. FUP-2026-WB-000001")
    alert = models.ForeignKey(RiskAlert, on_delete=models.SET_NULL, null=True, blank=True, related_name='followup_cases')
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='followup_cases')
    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='followup_cases')

    reason = models.TextField(help_text="Reason for follow-up case e.g. Growth faltering, SAM, missed DPT vaccine, high-risk pregnancy")
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default='HIGH', db_index=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_followup_cases')
    target_date = models.DateField(help_text="Scheduled deadline for home visit/action")
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='PENDING_VISIT', db_index=True)

    intervention_type = models.CharField(max_length=30, choices=INTERVENTION_CHOICES, default='HOME_VISIT_COUNSELING')
    action_taken_summary = models.TextField(blank=True, help_text="Detailed notes of counseling provided, supplements distributed, or referral made")
    visit_completed_at = models.DateTimeField(null=True, blank=True)

    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_followup_cases')
    verified_at = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['target_date', '-priority']
        verbose_name = 'Follow-up Case'
        verbose_name_plural = 'Follow-up Cases'
        indexes = [
            models.Index(fields=['centre', 'status', 'priority']),
            models.Index(fields=['assigned_to', 'status']),
        ]

    def __str__(self):
        return f"{self.case_code} - {self.beneficiary.full_name} ({self.get_status_display()})"

    @classmethod
    def generate_case_code(cls, centre):
        year = timezone.now().year
        state_code = centre.sector.block.district.state.code if centre and hasattr(centre, 'sector') else 'IN'
        prefix = f"FUP-{year}-{state_code}-"
        last_rec = cls.objects.filter(case_code__startswith=prefix).order_by('-id').first()
        if last_rec and last_rec.case_code.startswith(prefix):
            try:
                seq = int(last_rec.case_code.split('-')[-1]) + 1
            except (ValueError, IndexError):
                seq = 1
        else:
            seq = 1
        return f"{prefix}{seq:06d}"
