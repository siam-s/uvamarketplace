from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_listing, name='listing_create'),
    path('<int:pk>/', views.listing_detail, name='listing_detail'),
]