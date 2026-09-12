from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Beneficiary
from children.models import ChildProfile
from maternal.models import PregnancyRecord
from growth.models import GrowthRecord
from immunization.models import ImmunizationRecord
from nutrition.models import NutritionServiceRecord
from attendance.models import BeneficiaryAttendance
from followups.models import FollowUpCase
from outcomes.models import OutcomeRecord
from notifications.models import RiskAlert
from centres.models import AnganwadiCentre
from services.jurisdiction import scope_queryset_by_centre


@login_required
def beneficiary_list_view(request):
    """Lists registered beneficiaries scoped to user jurisdiction with category & search filters."""
    beneficiaries = scope_queryset_by_centre(
        Beneficiary.objects.select_related('centre', 'centre__sector', 'centre__sector__block').all(),
        request.user
    )

    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    centre_id = request.GET.get('centre', '').strip()

    if query:
        beneficiaries = beneficiaries.filter(
            Q(beneficiary_code__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(mobile__icontains=query) |
            Q(mother_name__icontains=query) |
            Q(guardian_name__icontains=query)
        )

    if category:
        beneficiaries = beneficiaries.filter(category=category)

    if centre_id:
        beneficiaries = beneficiaries.filter(centre_id=centre_id)

    centres = scope_queryset_by_centre(AnganwadiCentre.objects.filter(status='ACTIVE'), request.user, centre_path='id')

    return render(request, 'beneficiaries/beneficiary_list.html', {
        'beneficiaries': beneficiaries,
        'search_query': query,
        'selected_category': category,
        'selected_centre': centre_id,
        'centres': centres,
        'categories': Beneficiary.CATEGORY_CHOICES,
    })


@login_required
def beneficiary_create_view(request):
    """Registers a new beneficiary with automatic code generation and duplicate detection."""
    user = request.user
    centres = scope_queryset_by_centre(AnganwadiCentre.objects.filter(status='ACTIVE'), user, centre_path='id')

    if request.method == 'POST':
        centre_id = request.POST.get('centre')
        category = request.POST.get('category')
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        dob = request.POST.get('date_of_birth')
        gender = request.POST.get('gender', 'F')
        mobile = request.POST.get('mobile', '').strip()
        guardian_name = request.POST.get('guardian_name', '').strip()
        mother_name = request.POST.get('mother_name', '').strip()
        father_name = request.POST.get('father_name', '').strip()
        address = request.POST.get('address', '').strip()
        social_category = request.POST.get('social_category', 'GEN')
        bpl_status = request.POST.get('bpl_status') == 'on'

        centre = get_object_or_404(centres, pk=centre_id)

        # Duplicate detection check
        existing = Beneficiary.objects.filter(
            centre=centre,
            first_name__iexact=first_name,
            date_of_birth=dob,
            mobile=mobile
        ).first()

        if existing:
            messages.warning(request, f"Duplicate Warning: Beneficiary '{first_name}' with identical DOB and Mobile is already registered ({existing.beneficiary_code}).")
            return redirect('beneficiary_detail', pk=existing.id)

        # Generate unique code
        code = Beneficiary.generate_next_code(centre)

        beneficiary = Beneficiary.objects.create(
            centre=centre,
            beneficiary_code=code,
            category=category,
            first_name=first_name,
            last_name=last_name,
            date_of_birth=dob,
            gender=gender,
            mobile=mobile,
            guardian_name=guardian_name,
            mother_name=mother_name,
            father_name=father_name,
            address=address,
            social_category=social_category,
            bpl_status=bpl_status,
        )

        # Auto-create child profile if category is CHILD
        if category == Beneficiary.CATEGORY_CHILD:
            birth_weight = request.POST.get('birth_weight', '2.80')
            blood_group = request.POST.get('blood_group', 'UNKNOWN')
            ChildProfile.objects.create(
                beneficiary=beneficiary,
                birth_weight_kg=birth_weight or 2.80,
                blood_group=blood_group,
            )

        # Auto-create pregnancy record if category is PREGNANT
        if category == Beneficiary.CATEGORY_PREGNANT:
            lmp_date = request.POST.get('lmp_date')
            if lmp_date:
                PregnancyRecord.objects.create(
                    beneficiary=beneficiary,
                    lmp_date=lmp_date,
                )

        messages.success(request, f"Beneficiary successfully registered with Code: {beneficiary.beneficiary_code}")
        return redirect('beneficiary_detail', pk=beneficiary.id)

    return render(request, 'beneficiaries/beneficiary_form.html', {
        'centres': centres,
        'categories': Beneficiary.CATEGORY_CHOICES,
        'social_categories': Beneficiary.SOCIAL_CATEGORY_CHOICES,
    })


@login_required
def beneficiary_detail_view(request, pk):
    """360-Degree Comprehensive Beneficiary Profile View."""
    beneficiaries_qs = scope_queryset_by_centre(Beneficiary.objects.all(), request.user)
    beneficiary = get_object_or_404(beneficiaries_qs, pk=pk)

    child_profile = getattr(beneficiary, 'child_profile', None)
    pregnancy_records = beneficiary.pregnancy_records.all()
    growth_records = child_profile.growth_records.all().order_by('-measurement_date') if child_profile else []
    immunizations = child_profile.immunizations.select_related('vaccine').all() if child_profile else []
    nutrition_records = beneficiary.nutrition_records.all().order_by('-date')[:10]
    attendances = beneficiary.attendance_records.all().order_by('-attendance_date')[:15]
    risk_alerts = beneficiary.risk_alerts.all().order_by('-created_at')
    followup_cases = beneficiary.followup_cases.select_related('assigned_to').all()
    outcome_evaluations = beneficiary.outcome_evaluations.all()

    return render(request, 'beneficiaries/beneficiary_detail.html', {
        'beneficiary': beneficiary,
        'child_profile': child_profile,
        'pregnancy_records': pregnancy_records,
        'growth_records': growth_records,
        'immunizations': immunizations,
        'nutrition_records': nutrition_records,
        'attendances': attendances,
        'risk_alerts': risk_alerts,
        'followup_cases': followup_cases,
        'outcome_evaluations': outcome_evaluations,
    })
