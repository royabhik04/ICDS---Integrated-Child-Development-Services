"""
WHO Child Growth Calculation & Nutritional Status Engine.

Implements the LMS Box-Cox transformation method for accurate Z-score calculation:
  Z = ((Measurement / M)^L - 1) / (L * S)  [for L != 0]
  Z = ln(Measurement / M) / S               [for L == 0]
"""

import math
from decimal import Decimal
from growth.models import GrowthReferenceStandard, GrowthRecord


def calculate_lms_zscore(measurement, l_val, m_val, s_val):
    """Computes LMS Z-score with float/decimal safety."""
    y = float(measurement)
    l = float(l_val)
    m = float(m_val)
    s = float(s_val)

    if m <= 0 or s <= 0 or y <= 0:
        return 0.0

    if abs(l) > 0.0001:
        z = ((math.pow(y / m, l)) - 1.0) / (l * s)
    else:
        z = math.log(y / m) / s

    return round(z, 2)


def evaluate_child_growth(child_profile, measurement_date, weight_kg, height_cm, muac_mm=None, bilateral_edema=False):
    """
    Evaluates child growth measurements against database-stored WHO LMS Reference Standards.
    
    Returns a dictionary of computed Z-scores and clinical classifications.
    """
    dob = child_profile.beneficiary.date_of_birth
    gender = child_profile.beneficiary.gender if child_profile.beneficiary.gender in ['M', 'F'] else 'F'
    
    # Calculate age in months at measurement
    age_days = (measurement_date - dob).days
    age_months = max(0, min(60, age_days // 30))

    wfa_z = None
    hfa_z = None
    wfh_z = None
    wfa_class = "Normal"
    hfa_class = "Normal"
    wfh_class = "Normal"
    overall_status = GrowthRecord.STATUS_NORMAL

    # 1. Weight-for-Age (WFA)
    wfa_ref = GrowthReferenceStandard.objects.filter(
        metric_type=GrowthReferenceStandard.METRIC_WFA,
        gender=gender,
        age_months=age_months
    ).first()
    if wfa_ref:
        wfa_z = calculate_lms_zscore(weight_kg, wfa_ref.l_value, wfa_ref.m_value, wfa_ref.s_value)
        if wfa_z < -3.0:
            wfa_class = "Severely Underweight"
            overall_status = GrowthRecord.STATUS_SEVERE_UNDERWEIGHT
        elif wfa_z < -2.0:
            wfa_class = "Moderately Underweight"
            overall_status = GrowthRecord.STATUS_UNDERWEIGHT
        elif wfa_z > 2.0:
            wfa_class = "Overweight"
        else:
            wfa_class = "Normal Weight"

    # 2. Height-for-Age (HFA) - Stunting
    hfa_ref = GrowthReferenceStandard.objects.filter(
        metric_type=GrowthReferenceStandard.METRIC_HFA,
        gender=gender,
        age_months=age_months
    ).first()
    if hfa_ref:
        hfa_z = calculate_lms_zscore(height_cm, hfa_ref.l_value, hfa_ref.m_value, hfa_ref.s_value)
        if hfa_z < -3.0:
            hfa_class = "Severely Stunted"
        elif hfa_z < -2.0:
            hfa_class = "Moderately Stunted"
        else:
            hfa_class = "Normal Height"

    # 3. Weight-for-Height (WFH) - Wasting / SAM / MAM
    # Height rounded to nearest 0.5 cm for lookup
    rounded_height = round(float(height_cm) * 2) / 2
    wfh_ref = GrowthReferenceStandard.objects.filter(
        metric_type=GrowthReferenceStandard.METRIC_WFH,
        gender=gender,
        height_cm=Decimal(str(rounded_height))
    ).first()
    if not wfh_ref:
        # Fallback to closest available height
        wfh_ref = GrowthReferenceStandard.objects.filter(
            metric_type=GrowthReferenceStandard.METRIC_WFH,
            gender=gender
        ).order_by(models_abs_diff('height_cm', Decimal(str(rounded_height)))).first()

    if wfh_ref:
        wfh_z = calculate_lms_zscore(weight_kg, wfh_ref.l_value, wfh_ref.m_value, wfh_ref.s_value)
        if wfh_z < -3.0:
            wfh_class = "Severe Acute Malnutrition (SAM)"
            overall_status = GrowthRecord.STATUS_SAM
        elif wfh_z < -2.0:
            wfh_class = "Moderate Acute Malnutrition (MAM)"
            if overall_status != GrowthRecord.STATUS_SAM:
                overall_status = GrowthRecord.STATUS_MAM
        elif wfh_z > 2.0:
            wfh_class = "Overweight / Obese"
            if overall_status == GrowthRecord.STATUS_NORMAL:
                overall_status = GrowthRecord.STATUS_OVERWEIGHT
        else:
            wfh_class = "Normal"

    # 4. MUAC Assessment (6 to 59 months)
    if muac_mm and age_months >= 6:
        muac_val = float(muac_mm)
        if muac_val < 115.0:
            overall_status = GrowthRecord.STATUS_SAM
            wfh_class = "Severe Acute Malnutrition (SAM by MUAC < 115mm)"
        elif muac_val < 125.0 and overall_status not in [GrowthRecord.STATUS_SAM, GrowthRecord.STATUS_SEVERE_UNDERWEIGHT]:
            overall_status = GrowthRecord.STATUS_MAM
            if wfh_class == "Normal":
                wfh_class = "Moderate Acute Malnutrition (MAM by MUAC)"

    # 5. Bilateral Edema Rule
    if bilateral_edema:
        overall_status = GrowthRecord.STATUS_SAM
        wfh_class = "Clinical SAM (Nutritional Bilateral Pitting Edema)"

    return {
        'age_months': age_months,
        'wfa_zscore': wfa_z,
        'hfa_zscore': hfa_z,
        'wfh_zscore': wfh_z,
        'wfa_classification': wfa_class,
        'hfa_classification': hfa_class,
        'wfh_classification': wfh_class,
        'overall_status': overall_status,
    }


def models_abs_diff(field_name, target_value):
    """Helper for closest height matching in WFH lookup."""
    from django.db.models import Func, F
    return Func(F(field_name) - target_value, function='ABS')
