"""
Balanced Meal Builder & Nutritional Adequacy Calculation Service.

Aggregates nutritional composition across chosen plate components
(Carbohydrate Base + Protein Anchor + Vegetable Component + Micronutrient Booster)
and computes dietary adequacy against target Recommended Dietary Allowances (RDA).
"""

from decimal import Decimal
from awareness.models import FoodItem, NutrientMaster


def calculate_balanced_meal_profile(food_ids, target_group='CHILD_2_6'):
    """
    Calculates composite nutritional metrics for a combination of selected food items.
    
    :param food_ids: List of FoodItem primary keys.
    :param target_group: Demographic group ('CHILD_UNDER5', 'PREGNANT', 'LACTATING', 'ADOLESCENT_GIRL').
    :return: Dictionary containing aggregated nutrients, RDA percentages, and clinical insights.
    """
    foods = FoodItem.objects.filter(id__in=food_ids, is_active=True)
    if not foods.exists():
        return {
            'foods': [],
            'totals': {},
            'rda_percentages': {},
            'insights': ['Select foods from each category to build a nutritious balanced meal.'],
            'adequacy_score': 0.0,
        }

    # Initialize totals
    totals = {
        'calories_kcal': Decimal('0.0'),
        'protein_g': Decimal('0.0'),
        'carbohydrates_g': Decimal('0.0'),
        'fat_g': Decimal('0.0'),
        'fiber_g': Decimal('0.0'),
        'iron_mg': Decimal('0.0'),
        'calcium_mg': Decimal('0.0'),
        'vitamin_a_mcg': Decimal('0.0'),
        'vitamin_c_mg': Decimal('0.0'),
        'zinc_mg': Decimal('0.0'),
        'folate_mcg': Decimal('0.0'),
    }

    selected_food_details = []
    has_citrus_or_vit_c = False
    has_iron_rich = False
    has_protein_anchor = False

    for food in foods:
        selected_food_details.append({
            'id': food.id,
            'name': food.name,
            'category': food.category.name,
            'meal_role': food.category.get_meal_builder_role_display(),
            'serving': food.serving_unit,
            'calories': float(food.calories_kcal),
            'protein': float(food.protein_g),
            'iron': float(food.iron_mg),
            'calcium': float(food.calcium_mg),
            'vit_c': float(food.vitamin_c_mg),
        })

        totals['calories_kcal'] += food.calories_kcal
        totals['protein_g'] += food.protein_g
        totals['carbohydrates_g'] += food.carbohydrates_g
        totals['fat_g'] += food.fat_g
        totals['fiber_g'] += food.fiber_g
        totals['iron_mg'] += food.iron_mg
        totals['calcium_mg'] += food.calcium_mg
        totals['vitamin_a_mcg'] += food.vitamin_a_mcg
        totals['vitamin_c_mg'] += food.vitamin_c_mg
        totals['zinc_mg'] += food.zinc_mg
        totals['folate_mcg'] += food.folate_mcg

        if food.vitamin_c_mg >= Decimal('10.0'):
            has_citrus_or_vit_c = True
        if food.iron_mg >= Decimal('2.0'):
            has_iron_rich = True
        if food.category.meal_builder_role == 'PROTEIN_ANCHOR' or food.protein_g >= Decimal('6.0'):
            has_protein_anchor = True

    # Standard per-meal target (1/3 of daily RDA)
    target_field = 'daily_rda_child_under5'
    if target_group == 'PREGNANT':
        target_field = 'daily_rda_pregnant'
    elif target_group == 'LACTATING':
        target_field = 'daily_rda_lactating'
    elif target_group == 'ADOLESCENT_GIRL':
        target_field = 'daily_rda_adolescent_girl'

    # Benchmark RDA values per single meal (~33% of daily recommendation)
    benchmark_meal_targets = {
        'CHILD_UNDER5': {'calories': 450, 'protein': 12.0, 'iron': 4.0, 'calcium': 180.0, 'vitamin_c': 15.0},
        'PREGNANT': {'calories': 750, 'protein': 25.0, 'iron': 12.0, 'calcium': 350.0, 'vitamin_c': 25.0},
        'LACTATING': {'calories': 800, 'protein': 24.0, 'iron': 8.0, 'calcium': 400.0, 'vitamin_c': 35.0},
        'ADOLESCENT_GIRL': {'calories': 650, 'protein': 18.0, 'iron': 10.0, 'calcium': 280.0, 'vitamin_c': 20.0},
    }
    targets = benchmark_meal_targets.get(target_group, benchmark_meal_targets['CHILD_UNDER5'])

    rda_percentages = {
        'calories': min(150, round((float(totals['calories_kcal']) / targets['calories']) * 100, 1)),
        'protein': min(150, round((float(totals['protein_g']) / targets['protein']) * 100, 1)),
        'iron': min(150, round((float(totals['iron_mg']) / targets['iron']) * 100, 1)),
        'calcium': min(150, round((float(totals['calcium_mg']) / targets['calcium']) * 100, 1)),
        'vitamin_c': min(150, round((float(totals['vitamin_c_mg']) / targets['vitamin_c']) * 100, 1)),
    }

    # Generate Evidence-Based Clinical Insights & Synergy Rules
    insights = []
    if has_iron_rich and has_citrus_or_vit_c:
        insights.append("⭐ **Synergistic Nutrient Pairing**: Combining Vitamin C with plant-based iron increases non-heme iron absorption by up to 300%!")
    elif has_iron_rich and not has_citrus_or_vit_c:
        insights.append("💡 **Absorption Tip**: Add a slice of lemon, amla, or guava to this meal to boost iron absorption from pulses and greens.")

    if not has_protein_anchor:
        insights.append("⚠️ **Protein Deficit**: Consider adding a protein anchor such as lentils (dal), boiled egg, milk, or roasted chana.")

    if rda_percentages['protein'] >= 80.0 and rda_percentages['iron'] >= 80.0 and rda_percentages['calories'] >= 80.0:
        insights.append("✅ **Nutritionally Complete Plate**: This combination satisfies all primary macronutrient and micronutrient thresholds for this meal.")

    # Overall meal adequacy score
    adequacy_score = round(sum([
        min(100.0, rda_percentages['calories']),
        min(100.0, rda_percentages['protein']),
        min(100.0, rda_percentages['iron']),
        min(100.0, rda_percentages['calcium']),
        min(100.0, rda_percentages['vitamin_c']),
    ]) / 5, 1)

    return {
        'foods': selected_food_details,
        'totals': {k: float(v) for k, v in totals.items()},
        'rda_percentages': rda_percentages,
        'insights': insights,
        'adequacy_score': adequacy_score,
    }
