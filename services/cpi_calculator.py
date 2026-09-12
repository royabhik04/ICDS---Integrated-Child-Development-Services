"""
Centre Performance Index (CPI) Calculation Engine.

Combines 8 operational and clinical performance dimensions with configurable weights:
Attendance (20%) + Nutrition (20%) + Growth (15%) + Immunization (15%) +
Data Quality (10%) + Stock (10%) + Follow-up Completion (5%) + Outcome Improvement (5%)
"""

import datetime
from django.utils import timezone
from dashboard.models import CPISettings, CentrePerformanceScore
from beneficiaries.models import Beneficiary
from attendance.models import BeneficiaryAttendance
from nutrition.models import NutritionServiceRecord
from children.models import ChildProfile
from growth.models import GrowthRecord
from immunization.models import ImmunizationRecord
from inventory.models import InventoryItem
from followups.models import FollowUpCase
from outcomes.models import OutcomeRecord
from services.data_quality import calculate_centre_data_quality


def calculate_and_save_centre_cpi(centre, month_year=None):
    """
    Calculates the 8 dimension scores and composite CPI for an AnganwadiCentre,
    persisting the result in CentrePerformanceScore.
    """
    if not month_year:
        today = timezone.now().date()
        month_year = f"{today.year}-{today.month:02d}"

    # Fetch active settings or use standard defaults
    settings = CPISettings.objects.filter(is_active=True).first()
    w_att = float(settings.weight_attendance) if settings else 0.20
    w_nut = float(settings.weight_nutrition) if settings else 0.20
    w_gro = float(settings.weight_growth) if settings else 0.15
    w_imm = float(settings.weight_immunization) if settings else 0.15
    w_dq = float(settings.weight_data_quality) if settings else 0.10
    w_stk = float(settings.weight_stock) if settings else 0.10
    w_fup = float(settings.weight_followup) if settings else 0.05
    w_out = float(settings.weight_outcome) if settings else 0.05

    beneficiaries = Beneficiary.objects.filter(centre=centre, status='ACTIVE')
    total_b = beneficiaries.count()

    # 1. Attendance Score (20%)
    thirty_days_ago = timezone.now().date() - datetime.timedelta(days=30)
    attendance_records = BeneficiaryAttendance.objects.filter(
        centre=centre,
        attendance_date__gte=thirty_days_ago
    )
    if attendance_records.exists():
        present_count = attendance_records.filter(status='PRESENT').count()
        total_logs = attendance_records.count()
        attendance_score = min(100.0, round((present_count / total_logs) * 100, 1))
    else:
        attendance_score = 70.0  # Default baseline

    # 2. Nutrition Coverage Score (20%)
    nutrition_records = NutritionServiceRecord.objects.filter(
        centre=centre,
        date__gte=thirty_days_ago
    )
    if nutrition_records.exists() and total_b > 0:
        meals_served = nutrition_records.filter(meal_provided=True).count()
        expected_meals = total_b * 20  # Assuming 20 working days
        nutrition_score = min(100.0, round((meals_served / max(1, expected_meals)) * 100, 1))
    else:
        nutrition_score = 75.0

    # 3. Growth Monitoring Score (15%)
    children = ChildProfile.objects.filter(beneficiary__centre=centre, beneficiary__status='ACTIVE')
    total_ch = children.count()
    if total_ch > 0:
        weighed_count = GrowthRecord.objects.filter(
            child__in=children,
            measurement_date__gte=thirty_days_ago
        ).values('child_id').distinct().count()
        growth_score = min(100.0, round((weighed_count / total_ch) * 100, 1))
    else:
        growth_score = 100.0

    # 4. Immunization Score (15%)
    if total_ch > 0:
        overdue_vax = ImmunizationRecord.objects.filter(
            child__in=children,
            status='OVERDUE'
        ).values('child_id').distinct().count()
        immunization_score = max(0.0, min(100.0, round((1 - (overdue_vax / total_ch)) * 100, 1)))
    else:
        immunization_score = 100.0

    # 5. Data Quality Score (10%)
    dq_result = calculate_centre_data_quality(centre)
    data_quality_score = float(dq_result['composite_score'])

    # 6. Stock Management Score (10%)
    items = InventoryItem.objects.filter(centre=centre)
    if items.exists():
        adequate_items = items.filter(status='ADEQUATE').count()
        total_items = items.count()
        stock_score = round((adequate_items / total_items) * 100, 1)
    else:
        stock_score = 80.0

    # 7. Follow-up Completion Score (5%)
    fup_cases = FollowUpCase.objects.filter(centre=centre)
    if fup_cases.exists():
        resolved_fup = fup_cases.filter(status__in=['VISIT_COMPLETED', 'VERIFIED_RESOLVED']).count()
        followup_score = round((resolved_fup / fup_cases.count()) * 100, 1)
    else:
        followup_score = 100.0

    # 8. Outcome Improvement Score (5%)
    outcomes = OutcomeRecord.objects.filter(followup_case__centre=centre)
    if outcomes.exists():
        improved = outcomes.filter(outcome_status__in=['RECOVERED_NORMAL', 'IMPROVED_MAM', 'GRADUATED_RESOLVED']).count()
        outcome_score = round((improved / outcomes.count()) * 100, 1)
    else:
        outcome_score = 85.0

    # Composite CPI
    composite = (
        (attendance_score * w_att) +
        (nutrition_score * w_nut) +
        (growth_score * w_gro) +
        (immunization_score * w_imm) +
        (data_quality_score * w_dq) +
        (stock_score * w_stk) +
        (followup_score * w_fup) +
        (outcome_score * w_out)
    )
    composite_cpi = round(composite, 1)

    # Grading
    if composite_cpi >= 90.0:
        grade = CentrePerformanceScore.GRADE_A
    elif composite_cpi >= 75.0:
        grade = CentrePerformanceScore.GRADE_B
    elif composite_cpi >= 60.0:
        grade = CentrePerformanceScore.GRADE_C
    else:
        grade = CentrePerformanceScore.GRADE_D

    # Persist or update record
    score_obj, _ = CentrePerformanceScore.objects.update_or_create(
        centre=centre,
        month_year=month_year,
        defaults={
            'attendance_score': attendance_score,
            'nutrition_score': nutrition_score,
            'growth_score': growth_score,
            'immunization_score': immunization_score,
            'data_quality_score': data_quality_score,
            'stock_score': stock_score,
            'followup_score': followup_score,
            'outcome_score': outcome_score,
            'composite_cpi': composite_cpi,
            'performance_grade': grade,
        }
    )

    return score_obj
