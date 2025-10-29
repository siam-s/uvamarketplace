from django.urls import path, include
from . import views
from django.contrib.auth.views import LoginView, LogoutView


urlpatterns = [
    path('lobby/', views.lobby, name="lobby"),
    path('room/<str:room_name>/', views.room, name='room')
]