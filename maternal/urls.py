from django.urls import path
from . import views

urlpatterns = [
    path('', views.maternal_list_view, name='maternal_list'),
]
