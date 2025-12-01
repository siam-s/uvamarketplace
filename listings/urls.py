from django.urls import path
from . import views

urlpatterns = [
<<<<<<< HEAD
    path('create/', views.create_listing, name='listing_create'),
    path('<int:pk>/', views.listing_detail, name='listing_detail'),
=======
    path('create/', views.ListingCreateView.as_view(), name='listing_create'),
    path('<int:pk>/', views.ListingDetailView.as_view(), name='listing_detail'),
    path('<int:pk>/edit/', views.ListingUpdateView.as_view(), name='listing_update'),
    path('<int:pk>/delete/', views.ListingDeleteView.as_view(), name='listing_delete'),


>>>>>>> b141a53a59515b6dd0e654becf85894dab9b4803
]