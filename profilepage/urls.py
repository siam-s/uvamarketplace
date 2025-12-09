from django.urls import re_path, path
from profilepage.views import UserProfileView
from . import views

urlpatterns = [
    # Edit profile (put this BEFORE the slug patterns so it doesn't get caught)
    path('edit/', views.edit_profile, name='edit_profile'),
    
    # Review URLs (no 'profile/' prefix since we're already under /profile/)
    path('<str:username>/review/', views.add_review, name='add_review'),
    path('<str:username>/review/delete/', views.delete_review, name='delete_review'),
    
    # By computingID
    re_path(r'^(?P<pk>\d+)/$', UserProfileView.as_view(), name='profile_by_id'),
    # By username
    re_path(r'^(?P<slug>[\w.@+-]+)/$', UserProfileView.as_view(), name='profile_by_username'),
]