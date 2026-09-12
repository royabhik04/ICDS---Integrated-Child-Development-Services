from django.db import models
from centres.models import AnganwadiCentre
from accounts.models import User


class CPISettings(models.Model):
    """Configurable weights for the 8-dimension Centre Performance Index (CPI) formula."""

    weight_attendance = models.DecimalField(max_digits=4, decimal_places=2, default=0.20, help_text="Weight for daily attendance coverage (default: 0.20)")
    weight_nutrition = models.DecimalField(max_digits=4, decimal_places=2, default=0.20, help_text="Weight for SNP nutrition distribution coverage (default: 0.20)")
    weight_growth = models.DecimalField(max_digits=4, decimal_places=2, default=0.15, help_text="Weight for monthly growth monitoring coverage (default: 0.15)")
    weight_immunization = models.DecimalField(max_digits=4, decimal_places=2, default=0.15, help_text="Weight for child immunization compliance (default: 0.15)")
    weight_data_quality = models.DecimalField(max_digits=4, decimal_places=2, default=0.10, help_text="Weight for data completeness and accuracy (default: 0.10)")
    weight_stock = models.DecimalField(max_digits=4, decimal_places=2, default=0.10, help_text="Weight for inventory health & zero stock-outs (default: 0.10)")
    weight_followup = models.DecimalField(max_digits=4, decimal_places=2, default=0.05, help_text="Weight for high-risk follow-up completion (default: 0.05)")
    weight_outcome = models.DecimalField(max_digits=4, decimal_places=2, default=0.05, help_text="Weight for clinical recovery & outcome rate (default: 0.05)")

    is_active = models.BooleanField(default=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'CPI Weight Settings'
        verbose_name_plural = 'CPI Weight Settings'

    def __str__(self):
        return f"CPI Configuration (Active: {self.is_active})"


class CentrePerformanceScore(models.Model):
    """Monthly calculated performance indices and grades for each Anganwadi Centre."""

    GRADE_A = 'A_EXCELLENT'
    GRADE_B = 'B_GOOD'
    GRADE_C = 'C_NEEDS_IMPROVEMENT'
    GRADE_D = 'D_CRITICAL'

    GRADE_CHOICES = [
        (GRADE_A, 'Grade A (90–100%): Model Centre / Excellent'),
        (GRADE_B, 'Grade B (75–89%): Good / Performing'),
        (GRADE_C, 'Grade C (60–74%): Needs Improvement / Monitored'),
        (GRADE_D, 'Grade D (<60%): Critical / Priority Intervention'),
    ]

    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='performance_scores')
    month_year = models.CharField(max_length=7, db_index=True, help_text="Format: YYYY-MM e.g. 2026-09")
    
    # 8 Dimension Scores (0 to 100)
    attendance_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    nutrition_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    growth_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    immunization_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    data_quality_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    stock_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    followup_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    outcome_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    
    # Aggregated Centre Performance Index (0 to 100)
    composite_cpi = models.DecimalField(max_digits=5, decimal_places=2, default=0.0, db_index=True)
    performance_grade = models.CharField(max_length=25, choices=GRADE_CHOICES, default=GRADE_B, db_index=True)
    
    calculated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-month_year', '-composite_cpi']
        unique_together = ('centre', 'month_year')
        verbose_name = 'Centre Performance Score'
        verbose_name_plural = 'Centre Performance Scores'

    def __str__(self):
        return f"{self.centre.centre_code} ({self.month_year}) - CPI: {self.composite_cpi}% [{self.get_performance_grade_display()}]"
