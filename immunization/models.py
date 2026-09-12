from django.db import models
from django.utils import timezone
from children.models import ChildProfile
from accounts.models import User


class VaccineSchedule(models.Model):
    """Master National Immunization Schedule (NIS) definitions."""

    ROUTE_CHOICES = [
        ('INTRAMUSCULAR', 'Intramuscular (IM)'),
        ('ORAL', 'Oral (PO)'),
        ('SUBCUTANEOUS', 'Subcutaneous (SC)'),
        ('INTRADERMAL', 'Intradermal (ID)'),
    ]

    vaccine_code = models.CharField(max_length=30, unique=True, db_index=True, help_text="e.g. BCG, OPV_0, PENTA_1, MR_1")
    name = models.CharField(max_length=120)
    target_age_days = models.PositiveIntegerField(help_text="Standard scheduled age in days from birth")
    dose_number = models.PositiveIntegerField(default=1)
    route = models.CharField(max_length=20, choices=ROUTE_CHOICES, default='INTRAMUSCULAR')
    target_disease = models.CharField(max_length=200, help_text="Diseases prevented e.g. Polio, Diphtheria, Pertussis, Tetanus, HepB, Hib")
    is_mandatory = models.BooleanField(default=True)
    sequence_order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['sequence_order', 'target_age_days']
        verbose_name = 'Vaccine Schedule'
        verbose_name_plural = 'Vaccine Schedules'

    def __str__(self):
        return f"{self.name} (Dose {self.dose_number}) @ Day {self.target_age_days}"


class ImmunizationRecord(models.Model):
    """Vaccination administration tracking record for a child."""

    STATUS_SCHEDULED = 'SCHEDULED'
    STATUS_DUE = 'DUE'
    STATUS_OVERDUE = 'OVERDUE'
    STATUS_COMPLETED = 'COMPLETED'
    STATUS_MISSED = 'MISSED'

    STATUS_CHOICES = [
        (STATUS_SCHEDULED, 'Scheduled (Upcoming)'),
        (STATUS_DUE, 'Due Now (Window Open)'),
        (STATUS_OVERDUE, 'Overdue (>14 Days Past Due)'),
        (STATUS_COMPLETED, 'Successfully Administered'),
        (STATUS_MISSED, 'Missed / Contraindicated'),
    ]

    child = models.ForeignKey(ChildProfile, on_delete=models.CASCADE, related_name='immunizations')
    vaccine = models.ForeignKey(VaccineSchedule, on_delete=models.CASCADE, related_name='records')
    scheduled_date = models.DateField(db_index=True)
    administered_date = models.DateField(null=True, blank=True, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_SCHEDULED, db_index=True)
    
    batch_number = models.CharField(max_length=50, blank=True)
    administered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='administered_vaccines')
    facility_name = models.CharField(max_length=150, default='Anganwadi Centre (VHSND Session)')
    adverse_effects = models.TextField(blank=True, help_text="Adverse Events Following Immunization (AEFI) if any")
    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['scheduled_date', 'vaccine__sequence_order']
        unique_together = ('child', 'vaccine')
        verbose_name = 'Immunization Record'
        verbose_name_plural = 'Immunization Records'
        indexes = [
            models.Index(fields=['child', 'status']),
            models.Index(fields=['status', 'scheduled_date']),
        ]

    def __str__(self):
        return f"{self.child.beneficiary.full_name} - {self.vaccine.name}: {self.get_status_display()}"
