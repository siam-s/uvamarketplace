import json
import re
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message
from channels.db import database_sync_to_async

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        from .models import ChatRoom
        self.unique_id = self.scope['url_route']['kwargs']['room_name']
        
        # SANITIZE the room name - remove spaces and special characters
        sanitized_name = re.sub(r'[^a-zA-Z0-9_.-]', '_', self.unique_id)
        self.unique_id = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{sanitized_name}'
        
        user = self.scope["user"]

        # Verify that the user is a member of the chat room
        try:
            room = await self.get_room_by_unique_id(self.unique_id)
            if not await self.user_in_room(room, user):
                print(f"Connection Rejected: User {user} is not a member of room {self.unique_id}")
                await self.close()
                return
        except Exception as e:
            print(f"Connection Rejected: Error fetching room: {e}")
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
        
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name, self.channel_name
        )
        
    async def receive(self, text_data):
        user = self.scope["user"]
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        room = await self.get_room_by_unique_id(self.unique_id)
        msg = await self.create_message(room, user, message)
        
        # Create notifications for other members in the room
        await self.create_message_notifications(room, user, message)
        
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': msg.content,
                'sender': user.username,
                'timestamp': msg.timestamp.isoformat(),
            }
        )
        
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'sender': event['sender'],
            'timestamp': event['timestamp'],
        }))

    @database_sync_to_async
    def get_room_by_unique_id(self, uid):
        from .models import ChatRoom
        return ChatRoom.objects.get(unique_id=uid)

    @database_sync_to_async
    def create_message_notifications(self, room, sender, message_content):
        from notifications.models import Notification
        
        # Get all members except the sender
        other_members = room.members.exclude(id=sender.id)
        
        # Truncate message for notification
        preview = message_content[:50] + '...' if len(message_content) > 50 else message_content
        
        for member in other_members:
            Notification.objects.create(
                recipient=member,
                sender=sender,
                notification_type='message',
                title=f'New message from {sender.username}',
                message=preview,
                link=f'/chat/{room.unique_id}/'
            )

    @staticmethod
    async def get_room(room_name):
        from .models import ChatRoom
        from channels.db import database_sync_to_async
        @database_sync_to_async
        def _get():
            return ChatRoom.objects.get(name=room_name)
        return await _get()
    
    @staticmethod
    async def user_in_room(room, user):
        from channels.db import database_sync_to_async
        @database_sync_to_async
        def _check():
            return room.members.filter(id=user.id).exists()
        return await _check()
        
    @staticmethod
    async def create_message(room, user, content):
        from channels.db import database_sync_to_async
        @database_sync_to_async
        def _create():
            return Message.objects.create(room=room, sender=user, content=content)
        return await _create()


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if self.user.is_authenticated:
            self.group_name = f"user_notifications_{self.user.id}"
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()
        else:
            await self.close()

    async def disconnect(self, close_code):
        if self.user.is_authenticated:
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def send_notification(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'unread_count': event['unread_count'],
            'notification_id': event['notification_id'],
            'actor_name': event['actor_name']
        }))


@staticmethod
async def get_room(unique_id):
    from .models import ChatRoom
    from channels.db import database_sync_to_async
    @database_sync_to_async
    def _get():
        return ChatRoom.objects.get(unique_id=unique_id)
    return await _get()