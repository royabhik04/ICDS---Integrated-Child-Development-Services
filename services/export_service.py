"""
Export & Reporting Service for PDF (ReportLab) and Excel (OpenPyXL) generation.
"""

import io
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def export_beneficiaries_to_excel(beneficiaries_queryset, title="ICDS Beneficiary Master Register"):
    """
    Generates a professionally styled Excel workbook from a queryset of Beneficiaries.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Beneficiaries"

    # Title Header
    ws.merge_cells("A1:K1")
    ws["A1"] = f"{title} - Exported on {timezone.now().strftime('%d-%b-%Y %H:%M')}"
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    # Column Headers
    headers = [
        "Beneficiary Code", "Full Name", "Category", "Gender", "Date of Birth",
        "Age", "Guardian / Parents", "Mobile", "Anganwadi Centre", "Sector / Block", "Status"
    ]
    ws.append(headers)
    
    header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )

    ws.row_dimensions[2].height = 22
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=2, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # Data Rows
    for row_idx, b in enumerate(beneficiaries_queryset, start=3):
        guardian = b.guardian_name or f"{b.father_name} / {b.mother_name}".strip(" / ") or "N/A"
        centre_name = b.centre.name if b.centre else "N/A"
        loc = f"{b.centre.sector.name} / {b.centre.sector.block.name}" if b.centre and hasattr(b.centre, 'sector') else "N/A"
        
        row_data = [
            b.beneficiary_code,
            b.full_name,
            b.get_category_display(),
            b.get_gender_display(),
            b.date_of_birth.strftime('%d-%m-%Y') if b.date_of_birth else "N/A",
            b.age_display,
            guardian,
            b.mobile,
            centre_name,
            loc,
            b.get_status_display(),
        ]
        ws.append(row_data)
        
        row_fill = PatternFill(start_color="F8FAFC" if row_idx % 2 == 0 else "FFFFFF", fill_type="solid")
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_num)
            cell.fill = row_fill
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center")

    # Adjust Column Widths automatically
    from openpyxl.utils import get_column_letter
    for col_idx in range(1, len(headers) + 1):
        col_letter = get_column_letter(col_idx)
        max_len = max(len(str(ws.cell(row=r, column=col_idx).value or '')) for r in range(2, ws.max_row + 1))
        ws.column_dimensions[col_letter].width = max(max_len + 3, 14)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def generate_centre_performance_pdf(centre, performance_score):
    """
    Generates a comprehensive PDF report for an Anganwadi Centre's monthly performance.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    story = []
    styles = getSampleStyleSheet()

    # Custom typography styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E3A8A'),
        alignment=1
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748B'),
        alignment=1
    )
    section_heading = ParagraphStyle(
        'SecHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )

    # Header Section
    story.append(Paragraph("INTEGRATED CHILD DEVELOPMENT SERVICES (ICDS)", subtitle_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"Anganwadi Centre Performance & Quality Scorecard", title_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"Report Period: {performance_score.month_year} | Generated: {timezone.now().strftime('%d-%b-%Y %H:%M')}", subtitle_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1E3A8A'), spaceBefore=0, spaceAfter=12))

    # Centre Metadata Table
    loc = centre.sector.block.district if hasattr(centre, 'sector') else None
    centre_meta = [
        [Paragraph("<b>Centre Code:</b>", body_style), Paragraph(centre.centre_code, body_style),
         Paragraph("<b>Centre Name:</b>", body_style), Paragraph(centre.name, body_style)],
        [Paragraph("<b>District / State:</b>", body_style), Paragraph(f"{loc.name}, {loc.state.name}" if loc else "N/A", body_style),
         Paragraph("<b>Building Status:</b>", body_style), Paragraph(centre.get_building_status_display(), body_style)],
        [Paragraph("<b>Infrastructure Score:</b>", body_style), Paragraph(f"{centre.infrastructure_score_percentage}%", body_style),
         Paragraph("<b>Operating Status:</b>", body_style), Paragraph(centre.get_status_display(), body_style)],
    ]
    t_meta = Table(centre_meta, colWidths=[1.5*inch, 2.0*inch, 1.5*inch, 2.2*inch])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 14))

    # CPI Performance Summary Banner
    story.append(Paragraph("Overall Centre Performance Index (CPI)", section_heading))
    grade_color = '#16A34A' if 'EXCELLENT' in performance_score.performance_grade or 'GOOD' in performance_score.performance_grade else '#DC2626'
    cpi_summary = [
        [
            Paragraph(f"<font size=20><b>{performance_score.composite_cpi}%</b></font><br/><font color='#64748B'>Composite CPI Score</font>", body_style),
            Paragraph(f"<font size=14 color='{grade_color}'><b>{performance_score.get_performance_grade_display()}</b></font><br/><font color='#64748B'>Official Evaluation Grade</font>", body_style),
        ]
    ]
    t_cpi = Table(cpi_summary, colWidths=[3.6*inch, 3.6*inch])
    t_cpi.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#EFF6FF')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#3B82F6')),
    ]))
    story.append(t_cpi)
    story.append(Spacer(1, 14))

    # 8-Dimension Breakdown Table
    story.append(Paragraph("Dimension-wise Performance Analysis", section_heading))
    dimensions_data = [
        ["#", "Evaluation Dimension", "Configured Weight", "Score (0-100)", "Weighted Contribution"],
        ["1", "Beneficiary Attendance Rate", "20%", f"{performance_score.attendance_score}%", f"{float(performance_score.attendance_score)*0.20:.1f}%"],
        ["2", "Nutrition Coverage (SNP Meals)", "20%", f"{performance_score.nutrition_score}%", f"{float(performance_score.nutrition_score)*0.20:.1f}%"],
        ["3", "Growth Monitoring Timeliness", "15%", f"{performance_score.growth_score}%", f"{float(performance_score.growth_score)*0.15:.1f}%"],
        ["4", "Child Immunization Compliance", "15%", f"{performance_score.immunization_score}%", f"{float(performance_score.immunization_score)*0.15:.1f}%"],
        ["5", "Data Quality & Integrity", "10%", f"{performance_score.data_quality_score}%", f"{float(performance_score.data_quality_score)*0.10:.1f}%"],
        ["6", "Stock Health & Inventory", "10%", f"{performance_score.stock_score}%", f"{float(performance_score.stock_score)*0.10:.1f}%"],
        ["7", "High-Risk Follow-up Completion", "5%", f"{performance_score.followup_score}%", f"{float(performance_score.followup_score)*0.05:.1f}%"],
        ["8", "Clinical Outcome Improvement", "5%", f"{performance_score.outcome_score}%", f"{float(performance_score.outcome_score)*0.05:.1f}%"],
        ["", "TOTAL COMPOSITE CPI", "100%", "-", f"<b>{performance_score.composite_cpi}%</b>"],
    ]
    t_dim = Table(dimensions_data, colWidths=[0.4*inch, 2.8*inch, 1.2*inch, 1.3*inch, 1.5*inch])
    t_dim.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#F1F5F9')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_dim)

    # Footer
    story.append(Spacer(1, 30))
    sig_data = [
        [Paragraph("___________________________<br/>Anganwadi Worker (AWW)", body_style),
         Paragraph("___________________________<br/>Sector Supervisor", body_style),
         Paragraph("___________________________<br/>CDPO Verification Stamp", body_style)]
    ]
    t_sig = Table(sig_data, colWidths=[2.4*inch, 2.4*inch, 2.4*inch])
    t_sig.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(t_sig)

    doc.build(story)
    buffer.seek(0)
    return buffer
