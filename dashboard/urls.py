from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('cpi-scores/', views.cpi_scores_view, name='cpi_scores'),
    path('data-quality/', views.data_quality_view, name='data_quality_view'),
]
