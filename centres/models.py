from django.db import models
from locations.models import Sector


class AnganwadiCentre(models.Model):
    """Represents an Anganwadi Centre (AWC) under a Sector."""
    BUILDING_STATUS_CHOICES = [
        ('GOVT_OWNED', 'Government Owned Building (Pucca)'),
        ('RENTED_PUCCA', 'Rented (Pucca)'),
        ('RENTED_KUCHA', 'Rented (Kucha)'),
        ('COMMUNITY_BUILDING', 'Community / Panchayat Building'),
        ('SCHOOL_PREMISES', 'Primary School Premises'),
        ('OTHER', 'Other / Temporary Structure'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Active & Operational'),
        ('INACTIVE', 'Temporarily Inactive'),
        ('UNDER_MAINTENANCE', 'Under Renovation / Maintenance'),
    ]

    sector = models.ForeignKey(Sector, on_delete=models.CASCADE, related_name='centres')
    centre_code = models.CharField(max_length=50, unique=True, db_index=True, help_text="Unique Centre Identification Code e.g. AWC-WB-KOL-001")
    name = models.CharField(max_length=150, db_index=True)
    address = models.TextField()
    pincode = models.CharField(max_length=10, blank=True)
    
    # Geographic Location (GIS)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, help_text="GPS Latitude (e.g. 22.572645)")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, help_text="GPS Longitude (e.g. 88.363892)")
    
    # Infrastructure Attributes
    building_status = models.CharField(max_length=30, choices=BUILDING_STATUS_CHOICES, default='GOVT_OWNED')
    water_available = models.BooleanField(default=True, help_text="Safe drinking water access")
    electricity_available = models.BooleanField(default=True, help_text="Functional electricity supply")
    toilet_available = models.BooleanField(default=True, help_text="Functional hygienic toilet facility")
    kitchen_available = models.BooleanField(default=True, help_text="Dedicated kitchen / cooking shed")
    weighing_scale_available = models.BooleanField(default=True, help_text="Functional adult & baby weighing scale")
    infantometer_available = models.BooleanField(default=True, help_text="Functional infantometer / stadiometer")
    
    capacity = models.PositiveIntegerField(default=40, help_text="Registered beneficiary capacity")
    contact_number = models.CharField(max_length=15, blank=True)
    operational_since = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='ACTIVE')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['centre_code']
        verbose_name = 'Anganwadi Centre'
        verbose_name_plural = 'Anganwadi Centres'

    def __str__(self):
        return f"{self.centre_code} - {self.name}"

    @property
    def district(self):
        return self.sector.block.district

    @property
    def block(self):
        return self.sector.block

    @property
    def state(self):
        return self.sector.block.district.state

    @property
    def infrastructure_score_percentage(self):
        """Calculates basic infrastructure completeness percentage (0 to 100)."""
        attrs = [
            self.water_available,
            self.electricity_available,
            self.toilet_available,
            self.kitchen_available,
            self.weighing_scale_available,
            self.infantometer_available,
            self.building_status in ['GOVT_OWNED', 'RENTED_PUCCA', 'COMMUNITY_BUILDING'],
        ]
        return round((sum(1 for a in attrs if a) / len(attrs)) * 100, 1)
