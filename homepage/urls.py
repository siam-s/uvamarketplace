from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='homepage'),
    path('dashboard/', views.marketplace_dashboard, name='marketplace_dashboard'),
]