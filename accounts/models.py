from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom User model with 7-tier Role-Based Access Control (RBAC) and Jurisdiction Mapping."""

    ROLE_SUPER_ADMIN = 'SUPER_ADMIN'
    ROLE_STATE_ADMIN = 'STATE_ADMIN'
    ROLE_DISTRICT_OFFICER = 'DISTRICT_OFFICER'
    ROLE_CDPO = 'CDPO'
    ROLE_SUPERVISOR = 'SUPERVISOR'
    ROLE_AWW = 'AWW'
    ROLE_AWH = 'AWH'

    ROLE_CHOICES = [
        (ROLE_SUPER_ADMIN, 'Super Administrator (National / Central)'),
        (ROLE_STATE_ADMIN, 'State Administrator'),
        (ROLE_DISTRICT_OFFICER, 'District Program Officer (DPO)'),
        (ROLE_CDPO, 'Child Development Project Officer (CDPO)'),
        (ROLE_SUPERVISOR, 'Sector Supervisor'),
        (ROLE_AWW, 'Anganwadi Worker (AWW)'),
        (ROLE_AWH, 'Anganwadi Helper (AWH)'),
    ]

    role = models.CharField(
        max_length=25,
        choices=ROLE_CHOICES,
        default=ROLE_AWW,
        db_index=True,
        help_text="Administrative role determining permissions and operational scope"
    )

    employee_id = models.CharField(max_length=50, unique=True, null=True, blank=True, db_index=True)
    mobile = models.CharField(max_length=15, unique=True, null=True, blank=True, db_index=True)
    designation = models.CharField(max_length=100, blank=True)

    # Jurisdiction Assignments (Row-Level Scoping)
    state = models.ForeignKey(
        'locations.State',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_users',
        help_text="Assigned State jurisdiction"
    )
    district = models.ForeignKey(
        'locations.District',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_users',
        help_text="Assigned District jurisdiction"
    )
    block = models.ForeignKey(
        'locations.Block',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_users',
        help_text="Assigned Block / ICDS Project jurisdiction"
    )
    sector = models.ForeignKey(
        'locations.Sector',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_users',
        help_text="Assigned Sector jurisdiction"
    )
    centre = models.ForeignKey(
        'centres.AnganwadiCentre',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_workers',
        help_text="Assigned Anganwadi Centre (for AWW and AWH)"
    )

    profile_image = models.ImageField(upload_to='profiles/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['username']
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        full_name = self.get_full_name()
        display = full_name if full_name else self.username
        return f"{display} ({self.get_role_display()})"

    @property
    def is_super_admin(self):
        return self.role == self.ROLE_SUPER_ADMIN or self.is_superuser

    @property
    def is_state_admin(self):
        return self.role == self.ROLE_STATE_ADMIN or self.is_super_admin

    @property
    def is_district_officer(self):
        return self.role == self.ROLE_DISTRICT_OFFICER or self.is_state_admin

    @property
    def is_cdpo(self):
        return self.role == self.ROLE_CDPO or self.is_district_officer

    @property
    def is_supervisor(self):
        return self.role == self.ROLE_SUPERVISOR or self.is_cdpo

    @property
    def is_aww(self):
        return self.role == self.ROLE_AWW

    @property
    def is_awh(self):
        return self.role == self.ROLE_AWH

    @property
    def jurisdiction_display(self):
        """Returns a human-readable string of the user's operational jurisdiction."""
        if self.is_super_admin:
            return "National / Central Level (All States)"
        if self.role == self.ROLE_STATE_ADMIN and self.state:
            return f"State: {self.state.name}"
        if self.role == self.ROLE_DISTRICT_OFFICER and self.district:
            return f"District: {self.district.name}, {self.district.state.name}"
        if self.role == self.ROLE_CDPO and self.block:
            return f"Block: {self.block.name}, {self.block.district.name}"
        if self.role == self.ROLE_SUPERVISOR and self.sector:
            return f"Sector: {self.sector.name} ({self.sector.block.name})"
        if self.role in [self.ROLE_AWW, self.ROLE_AWH] and self.centre:
            return f"Centre: {self.centre.name} ({self.centre.centre_code})"
        return "Unassigned Jurisdiction"
