from django.urls import path
from . import views

urlpatterns = [
    # Citizen Landing & Public Information
    path('', views.public_home_view, name='public_home'),
    path('about/', views.public_about_view, name='public_about'),
    path('services/', views.public_services_view, name='public_services'),
    path('schemes/', views.public_schemes_view, name='public_schemes'),

    # Nutrition & Food Science Hub
    path('nutrition/foods/', views.food_explorer_view, name='food_explorer'),
    path('nutrition/foods/<int:pk>/', views.food_detail_view, name='food_detail'),
    path('nutrition/compare/', views.food_compare_view, name='food_compare'),
    path('nutrition/meal-builder/', views.meal_builder_view, name='meal_builder'),
    path('nutrition/recipes/', views.healthy_recipes_view, name='healthy_recipes'),
    path('nutrition/recipes/<int:pk>/', views.recipe_detail_view, name='recipe_detail'),
    path('nutrition/guides/', views.nutrition_guides_list_view, name='nutrition_guides_list'),

    # Awareness CMS & Myth Busters
    path('awareness/myths-facts/', views.myths_facts_list_view, name='myths_facts_list'),
    path('awareness/articles/', views.articles_list_view, name='articles_list'),
    path('awareness/articles/<slug:slug>/', views.article_detail_view, name='article_detail'),

    # GIS Map Locator
    path('gis/centres/', views.gis_map_view, name='gis_map'),
    path('gis/api/centres.geojson', views.gis_centres_geojson, name='gis_centres_geojson'),
]
