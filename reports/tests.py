import datetime
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from accounts.models import User
from locations.models import State, District, Block, Sector
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from dashboard.models import CPISettings


class ReportExportTests(TestCase):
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
            username='dpo_kol',
            password='password123',
            role=User.ROLE_DISTRICT_OFFICER,
            district=self.district
        )

        CPISettings.objects.create(is_active=True)

        self.beneficiary = Beneficiary.objects.create(
            centre=self.centre,
            category='CHILD',
            first_name='Ananya',
            last_name='Ghosh',
            gender='F',
            date_of_birth=timezone.now().date() - datetime.timedelta(days=365),
            mobile='9876543211',
            address='Park Circus, Kolkata',
            mother_name='Sunita Ghosh',
            status='ACTIVE'
        )

        self.client = Client()
        self.client.login(username='dpo_kol', password='password123')

    def test_reports_hub_view(self):
        res = self.client.get(reverse('reports_hub'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Park Circus AWC')

    def test_export_beneficiaries_excel(self):
        res = self.client.get(reverse('export_beneficiaries_excel'))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            res['Content-Type'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        self.assertIn('attachment; filename="ICDS_Beneficiaries_', res['Content-Disposition'])

    def test_export_centre_cpi_pdf(self):
        res = self.client.get(reverse('export_centre_cpi_pdf', args=[self.centre.id]))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res['Content-Type'], 'application/pdf')
        self.assertTrue(res.content.startswith(b'%PDF'))
