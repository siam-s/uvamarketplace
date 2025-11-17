from django.urls import re_path
from verification import views

urlpatterns = [
    re_path(r'^get_computing_id/$', views.get_computing_id, name='get_computing_id'),
    re_path(r'^activate_computing_id/(?P<uidb64>[0-9A-Za-z_\-]+)/(?P<token>.+)/$', views.activate_computing_id, name='activate_computing_id'),
]