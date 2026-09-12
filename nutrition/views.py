from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import NutritionServiceRecord
from services.jurisdiction import scope_queryset_by_centre


@login_required
def nutrition_list_view(request):
    """Lists supplementary nutrition delivery records scoped to user jurisdiction."""
    records = scope_queryset_by_centre(
        NutritionServiceRecord.objects.select_related('beneficiary', 'centre').all(),
        request.user
    )

    meal_type = request.GET.get('meal_type', '').strip()
    if meal_type:
        records = records.filter(meal_type=meal_type)

    return render(request, 'nutrition/nutrition_list.html', {
        'records': records,
        'selected_meal_type': meal_type,
        'meal_choices': NutritionServiceRecord.MEAL_TYPE_CHOICES,
    })
