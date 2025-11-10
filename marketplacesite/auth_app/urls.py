from django.urls import path
from . import views

urlpatterns = [
    path('logout/', views.logout_view, name='logout'),
    # path('', views.google_direct_login, name='google_direct_login'),
    path('', views.login_view, name='login'),
    path('google/', views.google_direct_login, name='google_direct_login'),
]