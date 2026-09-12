from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import (
    FoodCategory, FoodItem, NutrientMaster, Recipe, NutritionGuide,
    MythFactItem, AwarenessArticle, LanguageMaster
)
from schemes.models import WelfareScheme
from centres.models import AnganwadiCentre
from services.meal_builder import calculate_balanced_meal_profile
from dashboard.models import CentrePerformanceScore


def public_home_view(request):
    """Citizen-facing home landing page."""
    featured_foods = FoodItem.objects.filter(is_active=True).order_by('?')[:4]
    featured_recipes = Recipe.objects.filter(is_featured=True)[:3]
    if not featured_recipes.exists():
        featured_recipes = Recipe.objects.all()[:3]
    featured_myth = MythFactItem.objects.filter(is_published=True).order_by('?').first()
    recent_articles = AwarenessArticle.objects.filter(is_published=True).order_by('-published_date')[:3]

    total_centres = AnganwadiCentre.objects.filter(status='ACTIVE').count()

    return render(request, 'public/home.html', {
        'featured_foods': featured_foods,
        'featured_recipes': featured_recipes,
        'featured_myth': featured_myth,
        'recent_articles': recent_articles,
        'total_centres': total_centres,
    })


def public_about_view(request):
    """About ICDS, mission, and POSHAN Abhiyaan framework."""
    return render(request, 'public/about.html')


def public_services_view(request):
    """Overview of the 6 core services under Integrated Child Development Services."""
    return render(request, 'public/services.html')


def food_explorer_view(request):
    """Public Food Nutrient Explorer with search and category filters."""
    categories = FoodCategory.objects.all()
    foods = FoodItem.objects.filter(is_active=True).select_related('category')

    query = request.GET.get('q', '').strip()
    category_code = request.GET.get('category', '').strip()

    if query:
        foods = foods.filter(name__icontains=query) | foods.filter(regional_names__icontains=query)
    if category_code:
        foods = foods.filter(category__code=category_code)

    return render(request, 'awareness/food_explorer.html', {
        'foods': foods,
        'categories': categories,
        'search_query': query,
        'selected_category': category_code,
    })


def food_detail_view(request, pk):
    """Detailed verified nutritional profile for a specific food item."""
    food = get_object_or_404(FoodItem, pk=pk, is_active=True)
    return render(request, 'awareness/food_detail.html', {'food': food})


def food_compare_view(request):
    """Interactive 2–3 Food Comparison Tool."""
    food_ids = request.GET.getlist('food_id')
    selected_foods = FoodItem.objects.filter(id__in=food_ids, is_active=True)[:3]
    all_foods = FoodItem.objects.filter(is_active=True).order_by('name')

    return render(request, 'awareness/food_compare.html', {
        'all_foods': all_foods,
        'selected_foods': selected_foods,
    })


def meal_builder_view(request):
    """Interactive 'Build a Balanced Meal' Simulation Platform."""
    carbs = FoodItem.objects.filter(category__meal_builder_role='CARB_BASE', is_active=True)
    proteins = FoodItem.objects.filter(category__meal_builder_role='PROTEIN_ANCHOR', is_active=True)
    veggies = FoodItem.objects.filter(category__meal_builder_role='VEGGIE_COMPONENT', is_active=True)
    boosters = FoodItem.objects.filter(category__meal_builder_role='MICRONUTRIENT_BOOSTER', is_active=True)

    food_ids = request.GET.getlist('foods')
    target_group = request.GET.get('target_group', 'CHILD_UNDER5')

    meal_profile = None
    if food_ids:
        meal_profile = calculate_balanced_meal_profile(food_ids, target_group=target_group)

    return render(request, 'awareness/meal_builder.html', {
        'carbs': carbs,
        'proteins': proteins,
        'veggies': veggies,
        'boosters': boosters,
        'selected_food_ids': [int(fid) for fid in food_ids if fid.isdigit()],
        'target_group': target_group,
        'meal_profile': meal_profile,
    })


def healthy_recipes_view(request):
    """Browse low-cost, nutritious regional recipes."""
    recipes = Recipe.objects.all()
    age_group = request.GET.get('age_group', '').strip()
    if age_group:
        recipes = recipes.filter(age_group_suitability=age_group)

    return render(request, 'awareness/recipes_list.html', {
        'recipes': recipes,
        'selected_age_group': age_group,
        'age_group_choices': Recipe.AGE_GROUP_CHOICES,
    })


def recipe_detail_view(request, pk):
    """Recipe preparation guide, ingredients, and nutritional values."""
    recipe = get_object_or_404(Recipe, pk=pk)
    return render(request, 'awareness/recipe_detail.html', {'recipe': recipe})


def nutrition_guides_list_view(request):
    """Age-specific feeding manuals and dietary guidelines."""
    guides = NutritionGuide.objects.all()
    return render(request, 'awareness/nutrition_guides.html', {'guides': guides})


def myths_facts_list_view(request):
    """Myth vs Fact educational cards to dispel cultural misconceptions."""
    myths = MythFactItem.objects.filter(is_published=True)
    category = request.GET.get('topic', '').strip()
    if category:
        myths = myths.filter(topic_category=category)

    return render(request, 'awareness/myths_facts.html', {
        'myths': myths,
        'selected_topic': category,
        'topic_choices': MythFactItem.TOPIC_CHOICES,
    })


def articles_list_view(request):
    """Educational articles, infographics, and awareness media."""
    articles = AwarenessArticle.objects.filter(is_published=True)
    return render(request, 'awareness/articles_list.html', {'articles': articles})


def article_detail_view(request, slug):
    """Article reader page."""
    article = get_object_or_404(AwarenessArticle, slug=slug, is_published=True)
    return render(request, 'awareness/article_detail.html', {'article': article})


def public_schemes_view(request):
    """Welfare schemes overview (PMMVY, POSHAN, SAG, JSY)."""
    schemes = WelfareScheme.objects.filter(is_active=True)
    return render(request, 'public/schemes.html', {'schemes': schemes})


def gis_map_view(request):
    """Interactive GIS Anganwadi Centre Locator with Leaflet.js & OpenStreetMap."""
    centres = AnganwadiCentre.objects.filter(status='ACTIVE')
    return render(request, 'gis/map.html', {'total_centres': centres.count()})


def gis_centres_geojson(request):
    """Delivers JSON feature collection of Anganwadi Centres for Leaflet.js map."""
    centres = AnganwadiCentre.objects.filter(status='ACTIVE').select_related('sector', 'sector__block', 'sector__block__district')

    features = []
    for c in centres:
        if c.latitude and c.longitude:
            latest_score = CentrePerformanceScore.objects.filter(centre=c).order_by('-month_year').first()
            cpi_val = float(latest_score.composite_cpi) if latest_score else 85.0
            grade = latest_score.get_performance_grade_display() if latest_score else 'Grade B'

            features.append({
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [float(c.longitude), float(c.latitude)],
                },
                'properties': {
                    'id': c.id,
                    'code': c.centre_code,
                    'name': c.name,
                    'address': c.address,
                    'sector': c.sector.name,
                    'block': c.sector.block.name,
                    'district': c.sector.block.district.name,
                    'capacity': c.capacity,
                    'cpi': cpi_val,
                    'grade': grade,
                    'water': c.water_available,
                    'electricity': c.electricity_available,
                    'toilet': c.toilet_available,
                    'kitchen': c.kitchen_available,
                }
            })

    return JsonResponse({
        'type': 'FeatureCollection',
        'features': features,
    })
