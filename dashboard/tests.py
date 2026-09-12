import datetime
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from accounts.models import User
from locations.models import State, District, Block, Sector
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from children.models import ChildProfile
from dashboard.models import CPISettings, CentrePerformanceScore
from services.cpi_calculator import calculate_and_save_centre_cpi
from services.data_quality import calculate_centre_data_quality


class DashboardAndCPITests(TestCase):
    def setUp(self):
        self.state = State.objects.create(name='West Bengal', code='WB')
        self.district = District.objects.create(state=self.state, name='Kolkata', code='KOL')
        self.block = Block.objects.create(district=self.district, name='Urban Block 1', code='UB1')
        self.sector = Sector.objects.create(block=self.block, name='Sector A', code='SEC_A')
        self.centre = AnganwadiCentre.objects.create(
            sector=self.sector,
            centre_code='WB-KOL-AWC001',
            name='Park Circus AWC',
            address='Park Circus, Kolkata',
            latitude=Decimal('22.541234'),
            longitude=Decimal('88.364567'),
            building_status='GOVT_OWNED',
            electricity_available=True,
            water_available=True,
            toilet_available=True
        )

        self.user = User.objects.create_user(
            username='dpo_test',
            password='password123',
            role=User.ROLE_DISTRICT_OFFICER,
            district=self.district
        )

        CPISettings.objects.create(is_active=True)

    def test_centre_data_quality_empty(self):
        dq = calculate_centre_data_quality(self.centre)
        self.assertEqual(dq['composite_score'], 100.0)
        self.assertEqual(dq['total_beneficiaries'], 0)

    def test_cpi_calculation_and_grading(self):
        # Create an active beneficiary
        b = Beneficiary.objects.create(
            centre=self.centre,
            category='CHILD',
            first_name='Aarav',
            last_name='Das',
            gender='M',
            date_of_birth=timezone.localdate() - datetime.timedelta(days=400),
            mobile='9876543210',
            address='123 Park Street',
            father_name='Suman Das',
            status='ACTIVE'
        )
        ChildProfile.objects.create(
            beneficiary=b,
            birth_weight_kg=Decimal('3.2')
        )

        score_obj = calculate_and_save_centre_cpi(self.centre)
        self.assertIsNotNone(score_obj)
        self.assertGreater(score_obj.composite_cpi, 0)
        self.assertIn(score_obj.performance_grade, [
            CentrePerformanceScore.GRADE_A,
            CentrePerformanceScore.GRADE_B,
            CentrePerformanceScore.GRADE_C,
            CentrePerformanceScore.GRADE_D,
        ])

    def test_dashboard_authenticated_view(self):
        client = Client()
        client.login(username='dpo_test', password='password123')
        res = client.get(reverse('dashboard'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Operational & Intelligence Dashboard')
