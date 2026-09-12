from django.db import models
from beneficiaries.models import Beneficiary


class ChildProfile(models.Model):
    """Detailed clinical and developmental profile for a registered Child beneficiary."""

    DELIVERY_TYPE_CHOICES = [
        ('NORMAL', 'Normal Vaginal Delivery'),
        ('CESAREAN', 'Cesarean Section (C-Section)'),
        ('ASSISTED', 'Assisted (Forceps/Vacuum)'),
    ]

    DELIVERY_LOCATION_CHOICES = [
        ('HOSPITAL_GOVT', 'Government Hospital / Medical College'),
        ('PHC_CHC', 'Primary / Community Health Centre (PHC/CHC)'),
        ('HOSPITAL_PVT', 'Private Hospital / Nursing Home'),
        ('HOME', 'Home Delivery'),
    ]

    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('UNKNOWN', 'Unknown / Not Tested'),
    ]

    NUTRITION_STATUS_CHOICES = [
        ('NORMAL', 'Normal / Well Nourished'),
        ('MAM', 'Moderate Acute Malnutrition (MAM)'),
        ('SAM', 'Severe Acute Malnutrition (SAM)'),
        ('UNDERWEIGHT', 'Moderately Underweight'),
        ('SEVERE_UNDERWEIGHT', 'Severely Underweight'),
        ('OVERWEIGHT', 'Overweight / Obese'),
    ]

    RISK_LEVEL_CHOICES = [
        ('LOW', 'Low Risk (Healthy Routine)'),
        ('MEDIUM', 'Medium Risk (Monitor closely)'),
        ('HIGH', 'High Risk (Targeted Follow-up Required)'),
        ('CRITICAL', 'Critical Risk (Immediate NRC / Hospital Referral)'),
    ]

    beneficiary = models.OneToOneField(Beneficiary, on_delete=models.CASCADE, related_name='child_profile')
    birth_weight_kg = models.DecimalField(max_digits=4, decimal_places=2, help_text="Birth weight in kg (e.g. 2.85)")
    birth_height_cm = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Birth length in cm")
    gestational_age_weeks = models.PositiveIntegerField(default=39, help_text="Gestational age at birth in weeks")
    
    delivery_type = models.CharField(max_length=20, choices=DELIVERY_TYPE_CHOICES, default='NORMAL')
    delivery_location = models.CharField(max_length=25, choices=DELIVERY_LOCATION_CHOICES, default='HOSPITAL_GOVT')
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUP_CHOICES, default='UNKNOWN')

    mother_beneficiary = models.ForeignKey(
        Beneficiary,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='registered_children',
        help_text="Link to registered mother beneficiary record if available"
    )

    is_low_birth_weight = models.BooleanField(default=False, help_text="True if birth weight < 2.5 kg")
    current_nutrition_status = models.CharField(max_length=25, choices=NUTRITION_STATUS_CHOICES, default='NORMAL', db_index=True)
    current_risk_status = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES, default='LOW', db_index=True)

    special_care_needed = models.BooleanField(default=False)
    special_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-beneficiary__date_of_birth']
        verbose_name = 'Child Profile'
        verbose_name_plural = 'Child Profiles'

    def __str__(self):
        return f"Child Profile: {self.beneficiary.full_name} ({self.beneficiary.beneficiary_code})"

    def save(self, *args, **kwargs):
        if self.birth_weight_kg and self.birth_weight_kg < 2.50:
            self.is_low_birth_weight = True
        super().save(*args, **kwargs)
