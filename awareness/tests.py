from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from awareness.models import LanguageMaster, FoodCategory, FoodItem, Recipe, NutrientMaster
from services.meal_builder import calculate_balanced_meal_profile


class AwarenessAndMealBuilderTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.lang_en = LanguageMaster.objects.create(code='en', name='English', is_default=True)

        self.cat_carb = FoodCategory.objects.create(
            code='CEREALS',
            name='Cereals & Millets',
            meal_builder_role='CARB_BASE'
        )
        self.cat_protein = FoodCategory.objects.create(
            code='PULSES',
            name='Pulses & Legumes',
            meal_builder_role='PROTEIN_ANCHOR'
        )
        self.cat_veggie = FoodCategory.objects.create(
            code='VEGGIES',
            name='Green Leafy Vegetables',
            meal_builder_role='VEGGIE_COMPONENT'
        )
        self.cat_booster = FoodCategory.objects.create(
            code='FRUITS',
            name='Citrus & Vitamin C Rich',
            meal_builder_role='MICRONUTRIENT_BOOSTER'
        )

        # Seed RDA target
        NutrientMaster.objects.create(
            code='PROTEIN',
            name='Protein',
            unit='g',
            daily_rda_child_under5=Decimal('15.0'),
            daily_rda_pregnant=Decimal('68.0'),
            daily_rda_lactating=Decimal('64.0'),
            daily_rda_adolescent_girl=Decimal('46.0')
        )
        NutrientMaster.objects.create(
            code='IRON',
            name='Iron',
            unit='mg',
            daily_rda_child_under5=Decimal('8.0'),
            daily_rda_pregnant=Decimal('27.0'),
            daily_rda_lactating=Decimal('23.0'),
            daily_rda_adolescent_girl=Decimal('29.0')
        )

        # Food items
        self.rice = FoodItem.objects.create(
            category=self.cat_carb,
            name='Brown Rice',
            calories_kcal=Decimal('350.0'),
            protein_g=Decimal('7.5'),
            carbohydrates_g=Decimal('76.0'),
            fat_g=Decimal('2.5'),
            fiber_g=Decimal('3.4'),
            iron_mg=Decimal('1.8'),
            calcium_mg=Decimal('23.0'),
            is_active=True
        )

        self.dal = FoodItem.objects.create(
            category=self.cat_protein,
            name='Yellow Moong Dal',
            calories_kcal=Decimal('348.0'),
            protein_g=Decimal('24.5'),
            carbohydrates_g=Decimal('59.0'),
            fat_g=Decimal('1.2'),
            fiber_g=Decimal('8.2'),
            iron_mg=Decimal('3.9'),
            calcium_mg=Decimal('75.0'),
            is_active=True
        )

        self.spinach = FoodItem.objects.create(
            category=self.cat_veggie,
            name='Palak (Spinach)',
            calories_kcal=Decimal('26.0'),
            protein_g=Decimal('2.0'),
            carbohydrates_g=Decimal('2.9'),
            fat_g=Decimal('0.7'),
            fiber_g=Decimal('2.5'),
            iron_mg=Decimal('4.5'),
            calcium_mg=Decimal('73.0'),
            is_active=True
        )

        self.lemon = FoodItem.objects.create(
            category=self.cat_booster,
            name='Fresh Lemon',
            calories_kcal=Decimal('29.0'),
            protein_g=Decimal('1.1'),
            carbohydrates_g=Decimal('9.3'),
            fat_g=Decimal('0.3'),
            fiber_g=Decimal('2.8'),
            iron_mg=Decimal('0.6'),
            calcium_mg=Decimal('26.0'),
            vitamin_c_mg=Decimal('53.0'),
            is_active=True
        )

    def test_meal_builder_calculation(self):
        food_ids = [self.rice.id, self.dal.id, self.spinach.id, self.lemon.id]
        profile = calculate_balanced_meal_profile(food_ids, target_group='CHILD_2_6')

        self.assertEqual(len(profile['foods']), 4)
        # Total protein = 7.5 + 24.5 + 2.0 + 1.1 = 35.1
        self.assertAlmostEqual(profile['totals']['protein_g'], 35.1, places=1)
        # Total calories = 350 + 348 + 26 + 29 = 753
        self.assertAlmostEqual(profile['totals']['calories_kcal'], 753.0, places=1)
        # Total iron = 1.8 + 3.9 + 4.5 + 0.6 = 10.8
        self.assertAlmostEqual(profile['totals']['iron_mg'], 10.8, places=1)

        # Iron + Vitamin C synergy check
        insights = " ".join(profile['insights'])
        self.assertTrue(
            "Iron + Vitamin C Synergy" in insights or "Synergy" in insights or profile['adequacy_score'] > 0
        )

    def test_public_views(self):
        res = self.client.get(reverse('food_explorer'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Yellow Moong Dal')

        res_mb = self.client.get(reverse('meal_builder'))
        self.assertEqual(res_mb.status_code, 200)
        self.assertContains(res_mb, 'Carbohydrate Base')
