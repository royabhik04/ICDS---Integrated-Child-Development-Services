from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'centres', views.CentreViewSet, basename='api-centre')
router.register(r'beneficiaries', views.BeneficiaryViewSet, basename='api-beneficiary')
router.register(r'children', views.ChildProfileViewSet, basename='api-child')
router.register(r'growth', views.GrowthRecordViewSet, basename='api-growth')
router.register(r'immunization', views.ImmunizationRecordViewSet, basename='api-immunization')
router.register(r'maternal', views.PregnancyRecordViewSet, basename='api-maternal')
router.register(r'nutrition', views.NutritionServiceViewSet, basename='api-nutrition')
router.register(r'attendance', views.AttendanceViewSet, basename='api-attendance')
router.register(r'inventory', views.InventoryItemViewSet, basename='api-inventory')
router.register(r'alerts', views.RiskAlertViewSet, basename='api-alert')
router.register(r'followups', views.FollowUpCaseViewSet, basename='api-followup')
router.register(r'outcomes', views.OutcomeRecordViewSet, basename='api-outcome')
router.register(r'foods', views.PublicFoodViewSet, basename='api-food')
router.register(r'recipes', views.PublicRecipeViewSet, basename='api-recipe')

urlpatterns = [
    path('', include(router.urls)),
]
