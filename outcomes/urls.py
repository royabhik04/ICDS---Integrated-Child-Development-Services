from django.urls import path
from . import views

urlpatterns = [
    path('', views.outcome_list_view, name='outcome_list'),
]
