import json
import re
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message
from urllib.parse import unquote

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        from .models import ChatRoom
        
        # Get and decode the URL-encoded room name
        encoded_room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_name = unquote(encoded_room_name)
        
        # Create a sanitized group name for Channels (alphanumeric only)
        sanitized_name = re.sub(r'[^a-zA-Z0-9_.-]', '_', self.room_name)
        self.room_group_name = f'chat_{sanitized_name}'  # <-- THIS WAS MISSING
        
        user = self.scope["user"]

        # Verify that the user is a member of the chat room
        try:
            room = await self.get_room(self.room_name)
            if not await self.user_in_room(room, user):
                await self.close()
                return
        except ChatRoom.DoesNotExist:
            await self.close()
            return
            
        # Join room group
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

        room = await self.get_room(self.room_name)
        msg = await self.create_message(room, user, message) 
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