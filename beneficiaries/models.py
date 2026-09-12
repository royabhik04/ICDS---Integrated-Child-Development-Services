import datetime
from django.db import models
from django.utils import timezone
from centres.models import AnganwadiCentre


class Beneficiary(models.Model):
    """Core master record for an ICDS beneficiary."""

    CATEGORY_CHILD = 'CHILD'
    CATEGORY_PREGNANT = 'PREGNANT_WOMAN'
    CATEGORY_LACTATING = 'LACTATING_MOTHER'
    CATEGORY_ADOLESCENT = 'ADOLESCENT_GIRL'

    CATEGORY_CHOICES = [
        (CATEGORY_CHILD, 'Child (0 to 6 Years)'),
        (CATEGORY_PREGNANT, 'Pregnant Woman'),
        (CATEGORY_LACTATING, 'Lactating Mother'),
        (CATEGORY_ADOLESCENT, 'Adolescent Girl (11 to 18 Years)'),
    ]

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    SOCIAL_CATEGORY_CHOICES = [
        ('GEN', 'General'),
        ('SC', 'Scheduled Caste (SC)'),
        ('ST', 'Scheduled Tribe (ST)'),
        ('OBC', 'Other Backward Class (OBC)'),
        ('MINORITY', 'Minority Community'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Active Beneficiary'),
        ('MIGRATED', 'Migrated / Relocated'),
        ('GRADUATED', 'Graduated (Exceeded Category Age Limit)'),
        ('DECEASED', 'Deceased'),
        ('TEMPORARILY_AWAY', 'Temporarily Away / Inactive'),
    ]

    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='beneficiaries')
    beneficiary_code = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Format: ICDS-YYYY-STATE-XXXXXX"
    )
    category = models.CharField(max_length=25, choices=CATEGORY_CHOICES, db_index=True)
    first_name = models.CharField(max_length=100, db_index=True)
    last_name = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField(db_index=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='F')

    father_name = models.CharField(max_length=150, blank=True)
    mother_name = models.CharField(max_length=150, blank=True)
    guardian_name = models.CharField(max_length=150, blank=True)
    mobile = models.CharField(max_length=15, db_index=True)
    aadhaar_hash = models.CharField(max_length=64, blank=True, db_index=True, help_text="Secure SHA-256 hash of Aadhaar for duplicate detection")
    address = models.TextField()

    social_category = models.CharField(max_length=20, choices=SOCIAL_CATEGORY_CHOICES, default='GEN')
    bpl_status = models.BooleanField(default=False, help_text="BPL (Below Poverty Line) card holder")
    registration_date = models.DateField(default=timezone.localdate, db_index=True)
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='ACTIVE', db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-registration_date', 'first_name']
        verbose_name = 'Beneficiary'
        verbose_name_plural = 'Beneficiaries'
        indexes = [
            models.Index(fields=['centre', 'status', 'category']),
            models.Index(fields=['first_name', 'last_name']),
        ]

    def __str__(self):
        full_name = f"{self.first_name} {self.last_name}".strip()
        return f"{self.beneficiary_code} - {full_name} ({self.get_category_display()})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def age_in_months(self):
        """Calculates age in completed months."""
        if not self.date_of_birth:
            return 0
        today = datetime.date.today()
        return (today.year - self.date_of_birth.year) * 12 + (today.month - self.date_of_birth.month)

    @property
    def age_display(self):
        """Returns age in human readable string (years and months)."""
        months = self.age_in_months
        years = months // 12
        rem_months = months % 12
        if years == 0:
            return f"{rem_months} mo"
        if rem_months == 0:
            return f"{years} yr"
        return f"{years} yr {rem_months} mo"

    @classmethod
    def generate_next_code(cls, centre):
        """Generates an official unique beneficiary code e.g. ICDS-2026-WB-000123."""
        year = timezone.now().year
        state_code = centre.sector.block.district.state.code if centre and hasattr(centre, 'sector') else 'IN'
        prefix = f"ICDS-{year}-{state_code}-"
        last_rec = cls.objects.filter(beneficiary_code__startswith=prefix).order_by('-id').first()
        if last_rec and last_rec.beneficiary_code.startswith(prefix):
            try:
                seq = int(last_rec.beneficiary_code.split('-')[-1]) + 1
            except (ValueError, IndexError):
                seq = 1
        else:
            seq = 1
        return f"{prefix}{seq:06d}"
