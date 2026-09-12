import datetime
from django.db import models
from beneficiaries.models import Beneficiary


class PregnancyRecord(models.Model):
    """Maternal pregnancy tracking record including ANC visits, supplements, and risk status."""

    STATUS_CHOICES = [
        ('ONGOING', 'Ongoing Pregnancy'),
        ('DELIVERED', 'Delivered (Post-Natal / Lactating)'),
        ('MISCARRIAGE', 'Miscarriage / Spontaneous Abortion'),
        ('MIGRATED', 'Migrated During Pregnancy'),
    ]

    DELIVERY_OUTCOME_CHOICES = [
        ('LIVE_BIRTH', 'Live Birth'),
        ('STILL_BIRTH', 'Still Birth'),
        ('ABORTION', 'Abortion / Miscarriage'),
    ]

    beneficiary = models.ForeignKey(
        Beneficiary,
        on_delete=models.CASCADE,
        related_name='pregnancy_records',
        limit_choices_to={'category__in': [Beneficiary.CATEGORY_PREGNANT, Beneficiary.CATEGORY_LACTATING]}
    )
    
    lmp_date = models.DateField(help_text="Last Menstrual Period (LMP)")
    edd_date = models.DateField(help_text="Estimated Date of Delivery (EDD: LMP + 280 days)")
    pregnancy_order = models.PositiveIntegerField(default=1, help_text="Gravida / Order of this pregnancy")
    living_children_count = models.PositiveIntegerField(default=0)

    # ANC Milestones
    anc_visits_completed = models.PositiveIntegerField(default=0)
    anc1_date = models.DateField(null=True, blank=True, help_text="ANC 1 (Within 12 weeks)")
    anc2_date = models.DateField(null=True, blank=True, help_text="ANC 2 (14 - 26 weeks)")
    anc3_date = models.DateField(null=True, blank=True, help_text="ANC 3 (28 - 34 weeks)")
    anc4_date = models.DateField(null=True, blank=True, help_text="ANC 4 (36 weeks to delivery)")

    # Supplements & Vaccines
    ifa_tablets_issued = models.PositiveIntegerField(default=0, help_text="Iron & Folic Acid tablets issued (target: 180+)")
    calcium_tablets_issued = models.PositiveIntegerField(default=0, help_text="Calcium tablets issued")
    tt1_date = models.DateField(null=True, blank=True, help_text="Tetanus Toxoid / Td Dose 1")
    tt2_date = models.DateField(null=True, blank=True, help_text="Tetanus Toxoid / Td Dose 2")
    tt_booster_date = models.DateField(null=True, blank=True, help_text="TT / Td Booster Dose")

    # Clinical & Risk Assessment
    hemoglobin_level = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, help_text="Hemoglobin level in g/dL")
    is_high_risk = models.BooleanField(default=False, db_index=True)
    high_risk_reasons = models.TextField(blank=True, help_text="e.g. Severe anemia (<7 g/dL), hypertension, high parity, extreme age")
    last_checkup_date = models.DateField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ONGOING', db_index=True)
    actual_delivery_date = models.DateField(null=True, blank=True)
    delivery_outcome = models.CharField(max_length=20, choices=DELIVERY_OUTCOME_CHOICES, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-lmp_date']
        verbose_name = 'Pregnancy Record'
        verbose_name_plural = 'Pregnancy Records'

    def __str__(self):
        return f"Pregnancy #{self.pregnancy_order}: {self.beneficiary.full_name} (EDD: {self.edd_date})"

    def save(self, *args, **kwargs):
        # Auto-calculate EDD from LMP if not explicitly overridden (LMP + 280 days)
        if self.lmp_date and not self.edd_date:
            self.edd_date = self.lmp_date + datetime.timedelta(days=280)
        
        # Auto-flag high risk if severe anemia is logged
        if self.hemoglobin_level and self.hemoglobin_level < 7.0:
            self.is_high_risk = True
            if 'Severe Anemia (Hb < 7.0 g/dL)' not in self.high_risk_reasons:
                self.high_risk_reasons = f"{self.high_risk_reasons}; Severe Anemia (Hb < 7.0 g/dL)".strip("; ")

        super().save(*args, **kwargs)

    @property
    def gestational_age_weeks(self):
        """Current gestational age in weeks."""
        if not self.lmp_date:
            return 0
        today = datetime.date.today()
        if self.status == 'DELIVERED' and self.actual_delivery_date:
            today = self.actual_delivery_date
        days = (today - self.lmp_date).days
        return max(0, days // 7)
