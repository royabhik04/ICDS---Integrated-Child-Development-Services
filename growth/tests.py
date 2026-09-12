import datetime
from decimal import Decimal
from django.test import TestCase
from locations.models import State, District, Block, Sector
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from children.models import ChildProfile
from growth.models import GrowthReferenceStandard, GrowthRecord
from services.growth_engine import calculate_lms_zscore, evaluate_child_growth


class GrowthEngineTests(TestCase):
    def setUp(self):
        state = State.objects.create(code='WB', name='West Bengal')
        district = District.objects.create(code='WB-KOL', name='Kolkata', state=state)
        block = Block.objects.create(code='WB-KOL-B1', name='Block 1', district=district)
        sector = Sector.objects.create(code='WB-KOL-S1', name='Sector 1', block=block)
        centre = AnganwadiCentre.objects.create(centre_code='AWC-001', name='Centre 1', sector=sector, address='Address')

        self.beneficiary = Beneficiary.objects.create(
            centre=centre,
            beneficiary_code='ICDS-2026-WB-000001',
            category=Beneficiary.CATEGORY_CHILD,
            first_name='Rahul',
            date_of_birth=datetime.date(2024, 1, 1),
            gender='M',
            mobile='9830000000',
            address='Kolkata'
        )
        self.child = ChildProfile.objects.create(
            beneficiary=self.beneficiary,
            birth_weight_kg=Decimal('3.10')
        )

        # Seed reference standards for 24 months male
        GrowthReferenceStandard.objects.create(
            metric_type=GrowthReferenceStandard.METRIC_WFA,
            gender='M',
            age_months=24,
            l_value=Decimal('-0.0610'),
            m_value=Decimal('12.152'),
            s_value=Decimal('0.1100')
        )

    def test_lms_formula_accuracy(self):
        # When measurement matches M median, Z-score should be 0.0
        z = calculate_lms_zscore(12.152, -0.0610, 12.152, 0.1100)
        self.assertEqual(z, 0.0)

        # When measurement is lower, Z-score should be negative
        z_low = calculate_lms_zscore(8.0, -0.0610, 12.152, 0.1100)
        self.assertLess(z_low, -2.5)

    def test_growth_evaluation_normal(self):
        eval_res = evaluate_child_growth(
            child_profile=self.child,
            measurement_date=datetime.date(2026, 1, 1), # Exactly 24 months
            weight_kg=12.2,
            height_cm=87.0
        )
        self.assertEqual(eval_res['age_months'], 24)
        self.assertEqual(eval_res['wfa_classification'], 'Normal Weight')

    def test_growth_evaluation_edema_emergency(self):
        eval_res = evaluate_child_growth(
            child_profile=self.child,
            measurement_date=datetime.date(2026, 1, 1),
            weight_kg=12.2,
            height_cm=87.0,
            bilateral_edema=True
        )
        self.assertEqual(eval_res['overall_status'], GrowthRecord.STATUS_SAM)
