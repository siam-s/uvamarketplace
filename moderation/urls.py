from django.urls import path, include
from . import views


urlpatterns = [
    path('dashboard', views.mod_dashboard, name='mod_dashboard'),
    path('dashboard/unban/<str:username>', views.unban_user, name='unban_user'),
    path('dashboard/unmute/<str:username>', views.unmute_user, name='unmute_user'),
    path('modmenu/<str:username>', views.mod_menu, name='mod_menu'),
    path('user/<str:username>', views.mod_menu, name='mod_menu'),
    path('report/view/<int:pk>', views.ReportDetailView.as_view(), name='report'),
    path('report/resolve/<int:pk>', views.resolve_report, name='resolve_report'),
    path('report/create/<str:username>', views.ReportCreateView.as_view(), name='create_report'),
    path('action_user/<str:username>', views.action_user, name='action_user'),
    path('banned', views.banned, name='user_banned'),
    path('home', include('homepage.urls')),
]