from django.urls import path
from . import views

urlpatterns = [
    path('', views.nutrition_list_view, name='nutrition_list'),
]
