from rest_framework import serializers
from accounts.models import User
from centres.models import AnganwadiCentre
from beneficiaries.models import Beneficiary
from children.models import ChildProfile
from growth.models import GrowthRecord
from immunization.models import ImmunizationRecord, VaccineSchedule
from maternal.models import PregnancyRecord
from nutrition.models import NutritionServiceRecord
from attendance.models import BeneficiaryAttendance
from inventory.models import InventoryItem
from notifications.models import RiskAlert
from followups.models import FollowUpCase
from outcomes.models import OutcomeRecord
from awareness.models import FoodItem, Recipe


class UserSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    jurisdiction = serializers.CharField(source='jurisdiction_display', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'role', 'role_display', 'jurisdiction', 'mobile']


class AnganwadiCentreSerializer(serializers.ModelSerializer):
    sector_name = serializers.CharField(source='sector.name', read_only=True)
    block_name = serializers.CharField(source='sector.block.name', read_only=True)
    district_name = serializers.CharField(source='sector.block.district.name', read_only=True)

    class Meta:
        model = AnganwadiCentre
        fields = '__all__'


class BeneficiarySerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    centre_name = serializers.CharField(source='centre.name', read_only=True)
    beneficiary_code = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Beneficiary
        fields = '__all__'


class ChildProfileSerializer(serializers.ModelSerializer):
    beneficiary = BeneficiarySerializer(read_only=True)

    class Meta:
        model = ChildProfile
        fields = '__all__'


class GrowthRecordSerializer(serializers.ModelSerializer):
    child_name = serializers.CharField(source='child.beneficiary.full_name', read_only=True)

    class Meta:
        model = GrowthRecord
        fields = '__all__'


class ImmunizationRecordSerializer(serializers.ModelSerializer):
    vaccine_name = serializers.CharField(source='vaccine.name', read_only=True)
    child_name = serializers.CharField(source='child.beneficiary.full_name', read_only=True)

    class Meta:
        model = ImmunizationRecord
        fields = '__all__'


class PregnancyRecordSerializer(serializers.ModelSerializer):
    mother_name = serializers.CharField(source='beneficiary.full_name', read_only=True)

    class Meta:
        model = PregnancyRecord
        fields = '__all__'


class NutritionServiceRecordSerializer(serializers.ModelSerializer):
    beneficiary_name = serializers.CharField(source='beneficiary.full_name', read_only=True)

    class Meta:
        model = NutritionServiceRecord
        fields = '__all__'


class AttendanceSerializer(serializers.ModelSerializer):
    beneficiary_name = serializers.CharField(source='beneficiary.full_name', read_only=True)

    class Meta:
        model = BeneficiaryAttendance
        fields = '__all__'


class InventoryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryItem
        fields = '__all__'


class RiskAlertSerializer(serializers.ModelSerializer):
    centre_name = serializers.CharField(source='centre.name', read_only=True)

    class Meta:
        model = RiskAlert
        fields = '__all__'


class FollowUpCaseSerializer(serializers.ModelSerializer):
    beneficiary_name = serializers.CharField(source='beneficiary.full_name', read_only=True)
    centre_name = serializers.CharField(source='centre.name', read_only=True)

    class Meta:
        model = FollowUpCase
        fields = '__all__'


class OutcomeRecordSerializer(serializers.ModelSerializer):
    beneficiary_name = serializers.CharField(source='beneficiary.full_name', read_only=True)

    class Meta:
        model = OutcomeRecord
        fields = '__all__'


class FoodItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = FoodItem
        fields = '__all__'


class RecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = '__all__'
