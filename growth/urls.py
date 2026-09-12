from django.urls import path
from . import views

urlpatterns = [
    path('', views.growth_list_view, name='growth_list'),
    path('record/', views.growth_create_view, name='growth_create'),
]
