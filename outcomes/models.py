from django.db import models
from django.utils import timezone
from followups.models import FollowUpCase
from beneficiaries.models import Beneficiary
from accounts.models import User


class OutcomeRecord(models.Model):
    """Clinical and developmental outcome measurement evaluating intervention impact over time."""

    OUTCOME_STATUS_CHOICES = [
        ('RECOVERED_NORMAL', 'Full Clinical Recovery / Normal Status'),
        ('IMPROVED_MAM', 'Significant Improvement (SAM to MAM / Weight Gain)'),
        ('STABILIZED', 'Condition Stabilized (Faltering Arrested)'),
        ('UNCHANGED', 'Unchanged / Under Extended Observation'),
        ('DETERIORATED', 'Deteriorated / Escalated to Medical Specialist'),
        ('GRADUATED_RESOLVED', 'Case Successfully Closed & Resolved'),
    ]

    followup_case = models.ForeignKey(FollowUpCase, on_delete=models.CASCADE, related_name='outcome_records')
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='outcome_evaluations')
    
    initial_condition = models.TextField(help_text="Baseline status when alert was detected (e.g. SAM weight 7.2kg, MUAC 110mm)")
    baseline_metrics = models.CharField(max_length=255, blank=True, help_text="e.g. Weight: 7.2kg | Z: -3.4 | MUAC: 110mm")
    
    intervention_details = models.TextField(help_text="Summary of treatments, supplementary food, and counseling given")
    current_condition = models.TextField(help_text="Observed health and nutrition status at follow-up measurement")
    current_metrics = models.CharField(max_length=255, blank=True, help_text="e.g. Weight: 8.5kg | Z: -1.8 | MUAC: 126mm")
    
    metric_delta = models.DecimalField(max_digits=6, decimal_places=2, default=0.0, help_text="Quantitative change (e.g. +1.30 kg weight gain)")
    outcome_status = models.CharField(max_length=25, choices=OUTCOME_STATUS_CHOICES, default='IMPROVED_MAM', db_index=True)
    outcome_evaluation_date = models.DateField(default=timezone.localdate, db_index=True)
    
    evaluated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='evaluated_outcomes')
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-outcome_evaluation_date', '-id']
        verbose_name = 'Outcome Record'
        verbose_name_plural = 'Outcome Records'

    def __str__(self):
        return f"Outcome: {self.beneficiary.full_name} - {self.get_outcome_status_display()} ({self.outcome_evaluation_date})"
