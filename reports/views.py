from django.shortcuts import render, get_object_or_404, HttpResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from beneficiaries.models import Beneficiary
from centres.models import AnganwadiCentre
from dashboard.models import CentrePerformanceScore
from services.jurisdiction import scope_queryset_by_centre
from services.export_service import export_beneficiaries_to_excel, generate_centre_performance_pdf


@login_required
def reports_hub_view(request):
    """Reporting and Export Hub for state, district, and centre level data generation."""
    centres = scope_queryset_by_centre(AnganwadiCentre.objects.filter(status='ACTIVE'), request.user, centre_path='id')

    return render(request, 'reports/reports_hub.html', {
        'centres': centres,
    })


@login_required
def export_beneficiaries_excel_view(request):
    """Exports scoped beneficiaries master roster to styled Excel (.xlsx)."""
    beneficiaries = scope_queryset_by_centre(
        Beneficiary.objects.select_related('centre', 'centre__sector', 'centre__sector__block', 'centre__sector__block__district').all(),
        request.user
    )

    excel_file = export_beneficiaries_to_excel(beneficiaries, title="ICDS Master Beneficiary Register")
    response = HttpResponse(
        excel_file.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    timestamp = timezone.now().strftime('%Y%m%d_%H%M')
    response['Content-Disposition'] = f'attachment; filename="ICDS_Beneficiaries_{timestamp}.xlsx"'
    return response


@login_required
def export_centre_cpi_pdf_view(request, centre_id):
    """Exports an Anganwadi Centre's monthly performance scorecard to PDF via ReportLab."""
    centres_qs = scope_queryset_by_centre(AnganwadiCentre.objects.all(), request.user, centre_path='id')
    centre = get_object_or_404(centres_qs, pk=centre_id)

    today = timezone.now().date()
    month_year = f"{today.year}-{today.month:02d}"

    score = CentrePerformanceScore.objects.filter(centre=centre, month_year=month_year).first()
    if not score:
        from services.cpi_calculator import calculate_and_save_centre_cpi
        score = calculate_and_save_centre_cpi(centre, month_year)

    pdf_stream = generate_centre_performance_pdf(centre, score)
    response = HttpResponse(pdf_stream.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ICDS_Scorecard_{centre.centre_code}_{month_year}.pdf"'
    return response
