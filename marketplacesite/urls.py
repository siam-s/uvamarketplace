"""
URL configuration for marketplacesite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from django.contrib.auth.views import LogoutView
from profilepage import views

urlpatterns = [
    path('', include('homepage.urls')), # homepage
    path('admin/', admin.site.urls), # admin
    path('auth/',include('auth_app.urls')), # app_auth
    path('profile/', include('profilepage.urls')), # profile page
    path('accounts/', include('allauth.urls')), # OAuth operations
    path('logout/', LogoutView.as_view()), # default Django logout
    path('chat/', include("chat.urls")), # chat app
    path('mod/', include("moderation.urls")), # moderation app
    path('verify/', include("verification.urls")), # verification app
    path('listings/', include("listings.urls")), # listings app
    path('profile/<str:username>/', views.UserProfileView.as_view(), name='profile'),
    path('notifications/', include('notifications.urls')), # notifications app
]
