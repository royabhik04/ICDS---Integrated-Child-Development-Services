from django.db import models
from django.utils import timezone
from beneficiaries.models import Beneficiary
from accounts.models import User


class ClinicalRecord(models.Model):
    """Routine medical checkup and health assessment record."""

    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='clinical_records')
    checkup_date = models.DateField(default=timezone.localdate, db_index=True)
    
    temperature_f = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, help_text="Body temperature in °F")
    pulse_rate = models.PositiveIntegerField(null=True, blank=True, help_text="Beats per minute")
    systolic_bp = models.PositiveIntegerField(null=True, blank=True, help_text="Systolic Blood Pressure (mmHg)")
    diastolic_bp = models.PositiveIntegerField(null=True, blank=True, help_text="Diastolic Blood Pressure (mmHg)")
    
    symptoms = models.TextField(blank=True)
    diagnosis = models.TextField(blank=True)
    treatment_given = models.TextField(blank=True)
    medicines_prescribed = models.TextField(blank=True)
    
    examined_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='clinical_checkups')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-checkup_date', '-id']
        verbose_name = 'Clinical Record'
        verbose_name_plural = 'Clinical Records'

    def __str__(self):
        return f"Checkup: {self.beneficiary.full_name} on {self.checkup_date}"


class IllnessEpisode(models.Model):
    """Episode of common childhood/maternal illness requiring monitoring or referral."""

    ILLNESS_TYPE_CHOICES = [
        ('DIARRHEA', 'Acute Diarrhea / Dehydration'),
        ('ARI_PNEUMONIA', 'Acute Respiratory Infection (ARI) / Pneumonia'),
        ('SEVERE_ANEMIA', 'Severe Nutritional Anemia'),
        ('MALARIA', 'Malaria / Vector-borne Fever'),
        ('MEASLES', 'Measles / Rubella'),
        ('SKIN_INFECTION', 'Skin Infection / Scabies'),
        ('FEVER_UNKNOWN', 'High Grade Fever of Unknown Origin'),
        ('OTHER', 'Other Illness / Complication'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Active Illness Episode'),
        ('RECOVERED', 'Fully Recovered'),
        ('ESCALATED', 'Escalated / Admitted to Hospital'),
    ]

    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='illness_episodes')
    illness_type = models.CharField(max_length=30, choices=ILLNESS_TYPE_CHOICES, db_index=True)
    onset_date = models.DateField(default=timezone.localdate, db_index=True)
    resolved_date = models.DateField(null=True, blank=True)
    
    ors_zinc_given = models.BooleanField(default=False, help_text="ORS and Zinc distributed for diarrhea management")
    deworming_given = models.BooleanField(default=False, help_text="Albendazole deworming administered")
    hospital_referred = models.BooleanField(default=False, help_text="Referred to PHC, CHC, or District Hospital")
    referral_facility = models.CharField(max_length=150, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE', db_index=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-onset_date']
        verbose_name = 'Illness Episode'
        verbose_name_plural = 'Illness Episodes'

    def __str__(self):
        return f"{self.get_illness_type_display()} - {self.beneficiary.full_name} ({self.get_status_display()})"
