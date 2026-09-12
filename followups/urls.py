from django.urls import path
from . import views

urlpatterns = [
    path('', views.followup_list_view, name='followup_list'),
    path('<int:pk>/', views.followup_detail_view, name='followup_detail'),
]
