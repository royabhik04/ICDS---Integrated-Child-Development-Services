from django.db import models
from django.utils import timezone
from children.models import ChildProfile
from accounts.models import User


class GrowthReferenceStandard(models.Model):
    """WHO Child Growth Reference Tables (LMS Parameters) for data-driven Z-Score calculation."""

    METRIC_WFA = 'WFA'       # Weight for Age
    METRIC_HFA = 'HFA'       # Height / Length for Age
    METRIC_WFH = 'WFH'       # Weight for Height / Length
    METRIC_MUAC = 'MUAC_AGE' # MUAC for Age

    METRIC_CHOICES = [
        (METRIC_WFA, 'Weight-for-Age (WFA)'),
        (METRIC_HFA, 'Height-for-Age (HFA)'),
        (METRIC_WFH, 'Weight-for-Height (WFH)'),
        (METRIC_MUAC, 'MUAC-for-Age'),
    ]

    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female')]

    metric_type = models.CharField(max_length=15, choices=METRIC_CHOICES, db_index=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, db_index=True)
    age_months = models.PositiveIntegerField(null=True, blank=True, db_index=True, help_text="Age in completed months (0 to 60)")
    height_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, db_index=True, help_text="Height in cm (for WFH table)")

    l_value = models.DecimalField(max_digits=10, decimal_places=6, help_text="Box-Cox Power (L)")
    m_value = models.DecimalField(max_digits=10, decimal_places=6, help_text="Median Value (M)")
    s_value = models.DecimalField(max_digits=10, decimal_places=6, help_text="Coefficient of Variation (S)")

    sd3_neg = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    sd2_neg = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    sd1_neg = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    sd0 = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    sd1_pos = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    sd2_pos = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    sd3_pos = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)

    class Meta:
        ordering = ['metric_type', 'gender', 'age_months', 'height_cm']
        unique_together = ('metric_type', 'gender', 'age_months', 'height_cm')
        verbose_name = 'WHO Growth Reference Standard'
        verbose_name_plural = 'WHO Growth Reference Standards'

    def __str__(self):
        point = f"{self.age_months}m" if self.age_months is not None else f"{self.height_cm}cm"
        return f"{self.get_metric_type_display()} [{self.gender}] @ {point} (M={self.m_value})"


class GrowthRecord(models.Model):
    """Clinical measurement record for child growth tracking and risk categorization."""

    STATUS_NORMAL = 'NORMAL'
    STATUS_MAM = 'MAM'
    STATUS_SAM = 'SAM'
    STATUS_UNDERWEIGHT = 'UNDERWEIGHT'
    STATUS_SEVERE_UNDERWEIGHT = 'SEVERE_UNDERWEIGHT'
    STATUS_STUNTED = 'STUNTED'
    STATUS_OVERWEIGHT = 'OVERWEIGHT'

    OVERALL_STATUS_CHOICES = [
        (STATUS_NORMAL, 'Normal / Well Nourished'),
        (STATUS_MAM, 'Moderate Acute Malnutrition (MAM)'),
        (STATUS_SAM, 'Severe Acute Malnutrition (SAM)'),
        (STATUS_UNDERWEIGHT, 'Moderately Underweight'),
        (STATUS_SEVERE_UNDERWEIGHT, 'Severely Underweight'),
        (STATUS_STUNTED, 'Stunted'),
        (STATUS_OVERWEIGHT, 'Overweight'),
    ]

    child = models.ForeignKey(ChildProfile, on_delete=models.CASCADE, related_name='growth_records')
    measurement_date = models.DateField(default=timezone.localdate, db_index=True)
    age_in_months_at_measurement = models.PositiveIntegerField(default=0)

    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, help_text="Weight in kilograms (e.g. 10.45)")
    height_cm = models.DecimalField(max_digits=5, decimal_places=2, help_text="Height / Length in cm (e.g. 82.5)")
    muac_mm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, help_text="Mid-Upper Arm Circumference in mm")
    bilateral_edema = models.BooleanField(default=False, help_text="Presence of nutritional bilateral pitting edema")

    # Computed WHO Z-Scores
    wfa_zscore = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    hfa_zscore = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    wfh_zscore = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    # Classifications
    wfa_classification = models.CharField(max_length=30, blank=True)
    hfa_classification = models.CharField(max_length=30, blank=True)
    wfh_classification = models.CharField(max_length=30, blank=True)
    overall_status = models.CharField(max_length=30, choices=OVERALL_STATUS_CHOICES, default=STATUS_NORMAL, db_index=True)

    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='recorded_growth_records')
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-measurement_date', '-id']
        verbose_name = 'Growth Record'
        verbose_name_plural = 'Growth Records'
        indexes = [
            models.Index(fields=['child', '-measurement_date']),
            models.Index(fields=['overall_status', 'measurement_date']),
        ]

    def __str__(self):
        return f"{self.child.beneficiary.full_name} ({self.measurement_date}) - {self.get_overall_status_display()}"
