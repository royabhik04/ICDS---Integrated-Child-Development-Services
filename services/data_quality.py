"""
Data Quality Subsystem for ICDS Platform.

Evaluates data completeness, timeliness, freshness, coordinate accuracy,
and anomaly rates, generating composite Data Quality Scores (0–100%).
"""

import datetime
from django.utils import timezone
from beneficiaries.models import Beneficiary
from children.models import ChildProfile
from growth.models import GrowthRecord
from immunization.models import ImmunizationRecord
from attendance.models import BeneficiaryAttendance


def calculate_centre_data_quality(centre):
    """
    Computes a composite Data Quality Score (0 to 100%) for an Anganwadi Centre across 6 integrity checks.
    """
    beneficiaries = Beneficiary.objects.filter(centre=centre, status='ACTIVE')
    total_beneficiaries = beneficiaries.count()

    if total_beneficiaries == 0:
        return {
            'composite_score': 100.0,
            'profile_completeness': 100.0,
            'growth_timeliness': 100.0,
            'immunization_freshness': 100.0,
            'gis_accuracy': 100.0 if (centre.latitude and centre.longitude) else 0.0,
            'duplicate_index': 100.0,
            'activity_freshness': 100.0,
            'total_beneficiaries': 0,
            'issues': ['No registered active beneficiaries.'],
        }

    issues = []

    # 1. Profile Completeness Check (Weight 25%)
    complete_profiles = 0
    for b in beneficiaries:
        is_complete = bool(b.first_name and b.date_of_birth and b.mobile and b.address and (b.guardian_name or b.mother_name or b.father_name))
        if is_complete:
            complete_profiles += 1
    profile_completeness = round((complete_profiles / total_beneficiaries) * 100, 1)
    if profile_completeness < 90.0:
        issues.append(f"{total_beneficiaries - complete_profiles} beneficiary profile(s) have missing guardian or contact fields.")

    # 2. Growth Monitoring Timeliness (Weight 25%)
    # Percentage of active children weighed in the last 30 days
    children = ChildProfile.objects.filter(beneficiary__centre=centre, beneficiary__status='ACTIVE')
    total_children = children.count()
    if total_children > 0:
        thirty_days_ago = timezone.now().date() - datetime.timedelta(days=30)
        weighed_children = GrowthRecord.objects.filter(
            child__in=children,
            measurement_date__gte=thirty_days_ago
        ).values('child_id').distinct().count()
        growth_timeliness = round((weighed_children / total_children) * 100, 1)
        if growth_timeliness < 80.0:
            issues.append(f"{total_children - weighed_children} child(ren) overdue for monthly growth measurement.")
    else:
        growth_timeliness = 100.0

    # 3. Immunization Record Freshness (Weight 20%)
    if total_children > 0:
        overdue_vaccine_children = ImmunizationRecord.objects.filter(
            child__in=children,
            status='OVERDUE'
        ).values('child_id').distinct().count()
        immunization_freshness = round(max(0, (1 - (overdue_vaccine_children / total_children)) * 100), 1)
        if overdue_vaccine_children > 0:
            issues.append(f"{overdue_vaccine_children} child(ren) have overdue immunization records.")
    else:
        immunization_freshness = 100.0

    # 4. GIS Coordinate Accuracy (Weight 10%)
    has_gps = bool(centre.latitude and centre.longitude and (centre.latitude != 0 or centre.longitude != 0))
    gis_accuracy = 100.0 if has_gps else 0.0
    if not has_gps:
        issues.append("Centre lacks verified GPS latitude/longitude coordinates.")

    # 5. Duplicate Phone / Identity Anomaly Index (Weight 10%)
    unique_mobiles = beneficiaries.values('mobile').distinct().count()
    duplicate_index = round((unique_mobiles / total_beneficiaries) * 100, 1)
    if duplicate_index < 95.0:
        issues.append(f"High phone number duplicate clustering detected ({total_beneficiaries - unique_mobiles} repeated numbers).")

    # 6. Activity Regularity / Data Freshness (Weight 10%)
    seven_days_ago = timezone.now().date() - datetime.timedelta(days=7)
    recent_activity = BeneficiaryAttendance.objects.filter(centre=centre, attendance_date__gte=seven_days_ago).exists()
    activity_freshness = 100.0 if recent_activity else 30.0
    if not recent_activity:
        issues.append("No attendance or nutrition logs recorded in the last 7 days.")

    # Calculate Composite Data Quality Score
    composite = (
        (profile_completeness * 0.25) +
        (growth_timeliness * 0.25) +
        (immunization_freshness * 0.20) +
        (gis_accuracy * 0.10) +
        (duplicate_index * 0.10) +
        (activity_freshness * 0.10)
    )

    return {
        'composite_score': round(composite, 1),
        'profile_completeness': profile_completeness,
        'growth_timeliness': growth_timeliness,
        'immunization_freshness': immunization_freshness,
        'gis_accuracy': gis_accuracy,
        'duplicate_index': duplicate_index,
        'activity_freshness': activity_freshness,
        'total_beneficiaries': total_beneficiaries,
        'issues': issues,
    }
