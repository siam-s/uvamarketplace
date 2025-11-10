from django.urls import path, include
from . import views


urlpatterns = [
    path('modmenu/<str:username>', views.mod_menu, name='mod_menu'),
    path('action_user/<str:username>', views.action_user, name='action_user'),
    path('banned', views.banned, name='user_banned'),
    path('home', include('homepage.urls')),
]