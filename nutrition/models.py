from django.db import models
from django.utils import timezone
from beneficiaries.models import Beneficiary
from centres.models import AnganwadiCentre
from accounts.models import User


class NutritionServiceRecord(models.Model):
    """Daily tracking of Supplementary Nutrition Programme (SNP) services delivered."""

    MEAL_THR = 'THR'                     # Take Home Ration
    MEAL_HCM = 'HCM'                     # Hot Cooked Meal
    MEAL_MORNING_SNACKS = 'MORNING_SNACK' # Morning Snacks / Egg / Milk
    MEAL_ENERGY_DENSE = 'ENERGY_DENSE'   # Specialized Nutrition for SAM/MAM

    MEAL_TYPE_CHOICES = [
        (MEAL_THR, 'Take Home Ration (THR - Weekly / Monthly Pack)'),
        (MEAL_HCM, 'Hot Cooked Meal (Daily Nutrition)'),
        (MEAL_MORNING_SNACKS, 'Morning Snacks (Boiled Egg / Fruits / Milk)'),
        (MEAL_ENERGY_DENSE, 'Energy Dense Supplementary Food (SAM/MAM Support)'),
    ]

    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='nutrition_records')
    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='nutrition_services')
    date = models.DateField(default=timezone.localdate, db_index=True)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES, db_index=True)
    meal_provided = models.BooleanField(default=True)
    
    quantity_grams = models.DecimalField(max_digits=6, decimal_places=2, default=100.0, help_text="Quantity in grams / portion size")
    calories_provided_kcal = models.PositiveIntegerField(default=500, help_text="Calculated energy in kcal")
    protein_provided_g = models.DecimalField(max_digits=4, decimal_places=1, default=12.0, help_text="Calculated protein in grams")
    
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='recorded_nutrition_services')
    remarks = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-id']
        verbose_name = 'Nutrition Service Record'
        verbose_name_plural = 'Nutrition Service Records'
        indexes = [
            models.Index(fields=['centre', 'date', 'meal_type']),
            models.Index(fields=['beneficiary', 'date']),
        ]

    def __str__(self):
        return f"{self.beneficiary.full_name} - {self.get_meal_type_display()} on {self.date}"
