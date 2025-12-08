from django.urls import path, include
from . import views
from django.contrib.auth.views import LoginView, LogoutView


urlpatterns = [
    path('lobby/', views.lobby, name="lobby"),
    path('room/<slug:unique_id>/', views.room, name='room'), 
    path('create-group/', views.create_group_chat, name='create_group_chat'),
    path('private/<str:username>/', views.start_private_chat, name='private_chat'),
    path('notifications/read/<int:notification_id>/', views.mark_and_redirect, name='mark_notification_read'),
    path('room/<str:room_name>/leave/', views.leave_chat, name='leave_chat'),
]