# THIS HANDLES ALL THE ROUTING FOR CHAT WEBSOCKET CONNECTIONS

from django.urls import path, re_path
from . import views, re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<room_name>[^/]+)/$', consumers.ChatConsumer.as_asgi()),
    path(r'ws/notifications/$', consumers.NotificationConsumer.as_asgi()),
]