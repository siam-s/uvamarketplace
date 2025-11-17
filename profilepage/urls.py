from django.urls import re_path
from profilepage.views import UserProfileView
from django.urls import path
from . import views

urlpatterns = [
    # By computingID
    re_path(r'^(?P<pk>\d+)/$', UserProfileView.as_view(), name='profile_by_id'),
    # By username
    re_path(r'^(?P<slug>[\w.@+-]+)/$', UserProfileView.as_view(), name='profile_by_username'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
]
