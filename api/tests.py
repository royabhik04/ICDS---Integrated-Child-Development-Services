import datetime
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import User
from locations.models import State, District, Block, Sector
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from awareness.models import FoodCategory, FoodItem


class RESTAPITests(TestCase):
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

        self.user = User.objects.create_user(
            username='api_admin',
            password='password123',
            role=User.ROLE_SUPER_ADMIN
        )

        self.client = APIClient()

        # Public food items
        self.cat = FoodCategory.objects.create(code='PULSES', name='Pulses', meal_builder_role='PROTEIN_ANCHOR')
        self.food = FoodItem.objects.create(
            category=self.cat,
            name='Moong Dal',
            calories_kcal=Decimal('348.0'),
            protein_g=Decimal('24.0'),
            is_active=True
        )

    def test_public_foods_api(self):
        res = self.client.get('/api/v1/foods/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        results = res.data.get('results', res.data)
        self.assertGreaterEqual(len(results), 1)
        self.assertTrue(any(item['name'] == 'Moong Dal' for item in results))

    def test_authenticated_centres_api_unauthorized(self):
        res = self.client.get('/api/v1/centres/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_authenticated_centres_api(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.get('/api/v1/centres/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        results = res.data.get('results', res.data)
        self.assertGreaterEqual(len(results), 1)
        self.assertTrue(any(c['name'] == 'Park Circus AWC' for c in results))

    def test_create_beneficiary_api(self):
        self.client.force_authenticate(user=self.user)
        payload = {
            'centre': self.centre.id,
            'category': 'CHILD',
            'first_name': 'Ishaan',
            'last_name': 'Sen',
            'gender': 'M',
            'date_of_birth': '2024-05-10',
            'mobile': '9876543299',
            'address': 'Kolkata, WB',
            'status': 'ACTIVE'
        }
        res = self.client.post('/api/v1/beneficiaries/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['first_name'], 'Ishaan')
        self.assertTrue(res.data['beneficiary_code'].startswith('ICDS-'))
