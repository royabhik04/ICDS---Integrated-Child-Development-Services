from django.urls import path
from . import views

urlpatterns = [
    path('', views.beneficiary_list_view, name='beneficiary_list'),
    path('register/', views.beneficiary_create_view, name='beneficiary_create'),
    path('<int:pk>/', views.beneficiary_detail_view, name='beneficiary_detail'),
]
