from django.urls import path
from . import views

urlpatterns = [
    path('', views.reports_hub_view, name='reports_hub'),
    path('export/beneficiaries/excel/', views.export_beneficiaries_excel_view, name='export_beneficiaries_excel'),
    path('export/centre/<int:centre_id>/cpi/pdf/', views.export_centre_cpi_pdf_view, name='export_centre_cpi_pdf'),
]
