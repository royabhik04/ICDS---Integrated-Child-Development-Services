from rest_framework import viewsets, permissions
from accounts.models import User
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from children.models import ChildProfile
from growth.models import GrowthRecord
from immunization.models import ImmunizationRecord
from maternal.models import PregnancyRecord
from nutrition.models import NutritionServiceRecord
from attendance.models import BeneficiaryAttendance
from inventory.models import InventoryItem
from notifications.models import RiskAlert
from followups.models import FollowUpCase
from outcomes.models import OutcomeRecord
from awareness.models import FoodItem, Recipe
from services.jurisdiction import scope_queryset_by_centre
from .serializers import (
    UserSerializer, AnganwadiCentreSerializer, BeneficiarySerializer,
    ChildProfileSerializer, GrowthRecordSerializer, ImmunizationRecordSerializer,
    PregnancyRecordSerializer, NutritionServiceRecordSerializer,
    AttendanceSerializer, InventoryItemSerializer, RiskAlertSerializer,
    FollowUpCaseSerializer, OutcomeRecordSerializer, FoodItemSerializer,
    RecipeSerializer
)


class CentreViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AnganwadiCentreSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(AnganwadiCentre.objects.all(), self.request.user, centre_path='id')


class BeneficiaryViewSet(viewsets.ModelViewSet):
    serializer_class = BeneficiarySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(Beneficiary.objects.all(), self.request.user)

    def perform_create(self, serializer):
        if not serializer.validated_data.get('beneficiary_code'):
            centre = serializer.validated_data.get('centre')
            code = Beneficiary.generate_next_code(centre)
            serializer.save(beneficiary_code=code)
        else:
            serializer.save()


class ChildProfileViewSet(viewsets.ModelViewSet):
    serializer_class = ChildProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(ChildProfile.objects.all(), self.request.user, centre_path='beneficiary__centre')


class GrowthRecordViewSet(viewsets.ModelViewSet):
    serializer_class = GrowthRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(GrowthRecord.objects.all(), self.request.user, centre_path='child__beneficiary__centre')


class ImmunizationRecordViewSet(viewsets.ModelViewSet):
    serializer_class = ImmunizationRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(ImmunizationRecord.objects.all(), self.request.user, centre_path='child__beneficiary__centre')


class PregnancyRecordViewSet(viewsets.ModelViewSet):
    serializer_class = PregnancyRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(PregnancyRecord.objects.all(), self.request.user, centre_path='beneficiary__centre')


class NutritionServiceViewSet(viewsets.ModelViewSet):
    serializer_class = NutritionServiceRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(NutritionServiceRecord.objects.all(), self.request.user)


class AttendanceViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(BeneficiaryAttendance.objects.all(), self.request.user)


class InventoryItemViewSet(viewsets.ModelViewSet):
    serializer_class = InventoryItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(InventoryItem.objects.all(), self.request.user)


class RiskAlertViewSet(viewsets.ModelViewSet):
    serializer_class = RiskAlertSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(RiskAlert.objects.all(), self.request.user)


class FollowUpCaseViewSet(viewsets.ModelViewSet):
    serializer_class = FollowUpCaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(FollowUpCase.objects.all(), self.request.user)


class OutcomeRecordViewSet(viewsets.ModelViewSet):
    serializer_class = OutcomeRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return scope_queryset_by_centre(OutcomeRecord.objects.all(), self.request.user, centre_path='followup_case__centre')


class PublicFoodViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FoodItem.objects.filter(is_active=True)
    serializer_class = FoodItemSerializer
    permission_classes = [permissions.AllowAny]


class PublicRecipeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer
    permission_classes = [permissions.AllowAny]
