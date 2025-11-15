from django.urls import path
from . import views
from .views import ListingCreateView

urlpatterns = [
    path('', views.ListingListView.as_view(), name='listing_list'),
    path('create/', ListingCreateView.as_view(), name='listing_create'),
]