from django.urls import path
from . import views

urlpatterns = [
    path('', views.centre_list_view, name='centre_list'),
    path('<int:pk>/', views.centre_detail_view, name='centre_detail'),
]
