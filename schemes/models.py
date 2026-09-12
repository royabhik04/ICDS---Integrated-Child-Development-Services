from django.db import models
from django.utils import timezone
from beneficiaries.models import Beneficiary


class WelfareScheme(models.Model):
    """Government welfare and maternal-child nutrition support schemes."""

    code = models.CharField(max_length=30, unique=True, db_index=True, help_text="e.g. PMMVY, POSHAN, SAG, JSY")
    name = models.CharField(max_length=150)
    description = models.TextField()
    eligibility_criteria = models.TextField()
    financial_benefit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0, help_text="Monetary cash transfer amount if applicable (INR)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Welfare Scheme'
        verbose_name_plural = 'Welfare Schemes'

    def __str__(self):
        return f"{self.name} ({self.code})"


class BeneficiarySchemeEnrollment(models.Model):
    """Enrollment of a beneficiary into an eligible government welfare scheme."""

    STATUS_CHOICES = [
        ('APPLIED', 'Application Submitted'),
        ('VERIFIED', 'Verified by Supervisor'),
        ('APPROVED', 'Approved by CDPO'),
        ('DISBURSED', 'Benefit Disbursed / Credited'),
        ('REJECTED', 'Application Rejected'),
    ]

    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='scheme_enrollments')
    scheme = models.ForeignKey(WelfareScheme, on_delete=models.CASCADE, related_name='enrollments')
    enrollment_date = models.DateField(default=timezone.localdate, db_index=True)
    
    application_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='APPLIED', db_index=True)
    disbursed_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    disbursement_date = models.DateField(null=True, blank=True)
    bank_account_verified = models.BooleanField(default=False)
    
    application_reference_number = models.CharField(max_length=60, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-enrollment_date']
        unique_together = ('beneficiary', 'scheme')
        verbose_name = 'Scheme Enrollment'
        verbose_name_plural = 'Scheme Enrollments'

    def __str__(self):
        return f"{self.beneficiary.full_name} - {self.scheme.name}: {self.get_application_status_display()}"
