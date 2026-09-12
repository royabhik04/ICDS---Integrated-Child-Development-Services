"""
Automated Risk Detection & Anomaly Processing Engine.

Detects critical health and operational anomalies, generates prioritized RiskAlert records,
and creates closed-loop FollowUpCase items for field worker and supervisor action.
"""

import datetime
from django.utils import timezone
from notifications.models import RiskAlert
from followups.models import FollowUpCase
from growth.models import GrowthRecord
from inventory.models import InventoryItem


def process_growth_alert(growth_record):
    """
    Evaluates a new growth measurement for acute malnutrition (SAM/MAM) or severe faltering,
    creating an alert and follow-up case where necessary.
    """
    child = growth_record.child
    beneficiary = child.beneficiary
    centre = beneficiary.centre
    status = growth_record.overall_status

    if status == GrowthRecord.STATUS_SAM or growth_record.bilateral_edema:
        alert, created = RiskAlert.objects.get_or_create(
            beneficiary=beneficiary,
            centre=centre,
            alert_type=RiskAlert.ALERT_SAM,
            status='ACTIVE',
            defaults={
                'severity': 'CRITICAL',
                'title': f'CRITICAL: SAM Detected for {beneficiary.full_name}',
                'message': f'Child {beneficiary.full_name} measured on {growth_record.measurement_date} has Severe Acute Malnutrition (WFH Z-Score: {growth_record.wfh_zscore}, MUAC: {growth_record.muac_mm}mm, Edema: {growth_record.bilateral_edema}). Immediate NRC referral and therapeutic feeding required.',
            }
        )
        # Create Follow-up Case
        fup_case, _ = FollowUpCase.objects.get_or_create(
            beneficiary=beneficiary,
            centre=centre,
            status='PENDING_VISIT',
            defaults={
                'case_code': FollowUpCase.generate_case_code(centre),
                'alert': alert,
                'priority': 'CRITICAL',
                'reason': f'Severe Acute Malnutrition (SAM) / Edema on {growth_record.measurement_date}',
                'target_date': timezone.now().date() + datetime.timedelta(days=2),
                'intervention_type': 'NRC_REFERRAL',
            }
        )
        child.current_nutrition_status = 'SAM'
        child.current_risk_status = 'CRITICAL'
        child.save(update_fields=['current_nutrition_status', 'current_risk_status'])
        return alert

    elif status in [GrowthRecord.STATUS_MAM, GrowthRecord.STATUS_SEVERE_UNDERWEIGHT]:
        alert, created = RiskAlert.objects.get_or_create(
            beneficiary=beneficiary,
            centre=centre,
            alert_type=RiskAlert.ALERT_MAM,
            status='ACTIVE',
            defaults={
                'severity': 'HIGH',
                'title': f'HIGH: Moderate Malnutrition (MAM) for {beneficiary.full_name}',
                'message': f'Child {beneficiary.full_name} on {growth_record.measurement_date} is Moderately Malnourished (WFH Z-Score: {growth_record.wfh_zscore}, Weight: {growth_record.weight_kg}kg). Double THR and counseling needed.',
            }
        )
        fup_case, _ = FollowUpCase.objects.get_or_create(
            beneficiary=beneficiary,
            centre=centre,
            status='PENDING_VISIT',
            defaults={
                'case_code': FollowUpCase.generate_case_code(centre),
                'alert': alert,
                'priority': 'HIGH',
                'reason': f'Moderate Acute Malnutrition (MAM) on {growth_record.measurement_date}',
                'target_date': timezone.now().date() + datetime.timedelta(days=7),
                'intervention_type': 'SUPPLEMENTARY_NUTRITION',
            }
        )
        child.current_nutrition_status = 'MAM'
        child.current_risk_status = 'HIGH'
        child.save(update_fields=['current_nutrition_status', 'current_risk_status'])
        return alert

    return None


def process_maternal_alert(pregnancy_record):
    """Evaluates pregnancy record for high-risk maternal status."""
    beneficiary = pregnancy_record.beneficiary
    centre = beneficiary.centre

    if pregnancy_record.is_high_risk and pregnancy_record.status == 'ONGOING':
        alert, created = RiskAlert.objects.get_or_create(
            beneficiary=beneficiary,
            centre=centre,
            alert_type=RiskAlert.ALERT_HIGH_RISK_PREG,
            status='ACTIVE',
            defaults={
                'severity': 'HIGH',
                'title': f'High-Risk Pregnancy: {beneficiary.full_name}',
                'message': f'Pregnant mother {beneficiary.full_name} flagged as high-risk. Reasons: {pregnancy_record.high_risk_reasons}. EDD: {pregnancy_record.edd_date}. Ensure 4 ANC visits and institutional delivery.',
            }
        )
        FollowUpCase.objects.get_or_create(
            beneficiary=beneficiary,
            centre=centre,
            status='PENDING_VISIT',
            defaults={
                'case_code': FollowUpCase.generate_case_code(centre),
                'alert': alert,
                'priority': 'HIGH',
                'reason': f'High-risk pregnancy: {pregnancy_record.high_risk_reasons}',
                'target_date': timezone.now().date() + datetime.timedelta(days=5),
                'intervention_type': 'MEDICAL_CHECKUP',
            }
        )
        return alert
    return None


def process_stock_alert(inventory_item):
    """Evaluates centre inventory balance and raises alerts for low stock or stock-out."""
    centre = inventory_item.centre

    if inventory_item.current_stock <= 0:
        alert, created = RiskAlert.objects.get_or_create(
            centre=centre,
            alert_type=RiskAlert.ALERT_LOW_STOCK,
            title=f'STOCK-OUT: {inventory_item.item_name} at {centre.name}',
            status='ACTIVE',
            defaults={
                'severity': 'CRITICAL',
                'message': f'{inventory_item.item_name} is completely out of stock at {centre.name} ({centre.centre_code}). Immediate indent supply required.',
            }
        )
        return alert
    elif inventory_item.current_stock <= inventory_item.minimum_stock:
        alert, created = RiskAlert.objects.get_or_create(
            centre=centre,
            alert_type=RiskAlert.ALERT_LOW_STOCK,
            title=f'LOW STOCK: {inventory_item.item_name} at {centre.name}',
            status='ACTIVE',
            defaults={
                'severity': 'MEDIUM',
                'message': f'{inventory_item.item_name} has reached low stock threshold ({inventory_item.current_stock} {inventory_item.unit} remaining vs minimum {inventory_item.minimum_stock} {inventory_item.unit}).',
            }
        )
        return alert
    return None
