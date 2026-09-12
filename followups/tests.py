import datetime
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from accounts.models import User
from locations.models import State, District, Block, Sector
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from followups.models import FollowUpCase
from outcomes.models import OutcomeRecord


class FollowUpAndOutcomeTests(TestCase):
    def setUp(self):
        self.state = State.objects.create(name='West Bengal', code='WB')
        self.district = District.objects.create(state=self.state, name='Kolkata', code='KOL')
        self.block = Block.objects.create(district=self.district, name='Urban Block 1', code='UB1')
        self.sector = Sector.objects.create(block=self.block, name='Sector A', code='SEC_A')
        self.centre = AnganwadiCentre.objects.create(
            sector=self.sector,
            centre_code='WB-KOL-AWC001',
            name='Park Circus AWC',
            address='Park Circus, Kolkata'
        )

        self.supervisor = User.objects.create_user(
            username='sup_test',
            password='password123',
            role=User.ROLE_SUPERVISOR,
            sector=self.sector
        )

        self.beneficiary = Beneficiary.objects.create(
            centre=self.centre,
            category='CHILD',
            first_name='Rohan',
            last_name='Roy',
            gender='M',
            date_of_birth=timezone.now().date() - datetime.timedelta(days=500),
            mobile='9876543212',
            address='Park Circus, Kolkata',
            father_name='Subhash Roy',
            status='ACTIVE'
        )

        self.case = FollowUpCase.objects.create(
            case_code='FUP-2026-WB-000001',
            beneficiary=self.beneficiary,
            centre=self.centre,
            reason='Severe Acute Malnutrition (SAM) identified in growth monitoring.',
            priority='CRITICAL',
            assigned_to=self.supervisor,
            target_date=timezone.now().date() + datetime.timedelta(days=2),
            status='PENDING_VISIT'
        )

        self.client = Client()
        self.client.login(username='sup_test', password='password123')

    def test_followup_list_and_filter(self):
        res = self.client.get(reverse('followup_list') + '?priority=CRITICAL')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'FUP-2026-WB-000001')

    def test_record_action_post(self):
        res = self.client.post(reverse('followup_detail', args=[self.case.id]), {
            'form_action': 'record_action',
            'intervention_type': 'SUPPLEMENTARY_NUTRITION',
            'action_taken_summary': 'Provided high-protein supplementary nutrition and conducted maternal counseling.'
        }, follow=True)

        self.assertEqual(res.status_code, 200)
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, 'VISIT_COMPLETED')
        self.assertEqual(self.case.intervention_type, 'SUPPLEMENTARY_NUTRITION')
        self.assertIsNotNone(self.case.visit_completed_at)

    def test_supervisor_verify_resolve_post(self):
        res = self.client.post(reverse('followup_detail', args=[self.case.id]), {
            'form_action': 'verify_resolve',
            'verification_remarks': 'Child demonstrated healthy weight gain upon 14-day visit.'
        }, follow=True)

        self.assertEqual(res.status_code, 200)
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, 'VERIFIED_RESOLVED')
        self.assertEqual(self.case.verified_by, self.supervisor)

        # Check outcome record auto-creation
        outcome = OutcomeRecord.objects.filter(followup_case=self.case).first()
        self.assertIsNotNone(outcome)
        self.assertEqual(outcome.outcome_status, 'GRADUATED_RESOLVED')
