from django.db import models
from django.utils import timezone
from beneficiaries.models import Beneficiary
from centres.models import AnganwadiCentre
from accounts.models import User


class BeneficiaryAttendance(models.Model):
    """Daily attendance log for registered beneficiaries with duplicate protection."""

    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('ON_LEAVE', 'Permitted Leave'),
    ]

    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='attendance_records')
    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='beneficiary_attendances')
    attendance_date = models.DateField(default=timezone.localdate, db_index=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PRESENT')
    nutrition_received = models.BooleanField(default=True, help_text="Supplementary nutrition received today")
    
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='recorded_beneficiary_attendances')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attendance_date', '-id']
        unique_together = ('beneficiary', 'attendance_date')
        verbose_name = 'Beneficiary Attendance'
        verbose_name_plural = 'Beneficiary Attendances'
        indexes = [
            models.Index(fields=['centre', 'attendance_date', 'status']),
        ]

    def __str__(self):
        return f"{self.beneficiary.full_name} ({self.attendance_date}): {self.get_status_display()}"


class StaffAttendance(models.Model):
    """Daily attendance tracking for Anganwadi Workers and Helpers."""

    STATUS_CHOICES = [
        ('PRESENT', 'Present at Centre'),
        ('ABSENT', 'Absent'),
        ('LEAVE', 'Official Leave'),
        ('TRAINING', 'Attending Sector / Project Training'),
        ('FIELD_VISIT', 'On Home Visit / Survey Duty'),
    ]

    staff_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='staff_attendances')
    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='staff_attendances')
    attendance_date = models.DateField(default=timezone.localdate, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PRESENT')
    
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)
    remarks = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attendance_date', '-id']
        unique_together = ('staff_user', 'attendance_date')
        verbose_name = 'Staff Attendance'
        verbose_name_plural = 'Staff Attendances'

    def __str__(self):
        return f"{self.staff_user.get_full_name()} ({self.attendance_date}): {self.get_status_display()}"
