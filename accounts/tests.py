from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import User
from locations.models import State, District, Block, Sector
from centres.models import AnganwadiCentre


class AccountsAndJurisdictionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.state = State.objects.create(code='WB', name='West Bengal')
        self.district = District.objects.create(code='WB-KOL', name='Kolkata', state=self.state)
        self.block = Block.objects.create(code='WB-KOL-B1', name='Kolkata Block 1', district=self.district)
        self.sector = Sector.objects.create(code='WB-KOL-S1', name='Sector 1', block=self.block)
        self.centre = AnganwadiCentre.objects.create(
            centre_code='AWC-WB-001',
            name='Park Circus Centre',
            sector=self.sector,
            address='Park Circus, Kolkata'
        )

        self.aww_user = User.objects.create_user(
            username='test_aww',
            password='password123',
            role=User.ROLE_AWW,
            centre=self.centre
        )

        self.sup_user = User.objects.create_user(
            username='test_sup',
            password='password123',
            role=User.ROLE_SUPERVISOR,
            sector=self.sector
        )

    def test_user_roles_and_properties(self):
        self.assertTrue(self.aww_user.is_aww)
        self.assertFalse(self.aww_user.is_supervisor)
        self.assertTrue(self.sup_user.is_supervisor)
        self.assertIn('Centre: Park Circus Centre', self.aww_user.jurisdiction_display)

    def test_login_flow(self):
        response = self.client.post(reverse('login'), {
            'username': 'test_aww',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('dashboard'))

    def test_invalid_login(self):
        response = self.client.post(reverse('login'), {
            'username': 'test_aww',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid username or password")
