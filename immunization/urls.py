from django.urls import path
from . import views

urlpatterns = [
    path('', views.immunization_list_view, name='immunization_list'),
]
