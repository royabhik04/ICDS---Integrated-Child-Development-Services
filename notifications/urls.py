from django.urls import path
from . import views

urlpatterns = [
    path('', views.alerts_list_view, name='alerts_list'),
    path('<int:pk>/resolve/', views.resolve_alert_view, name='resolve_alert'),
]
