import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
        message = data.get('message') or data.get('content')
        sender = data.get('sender')
        receiver = data.get('receiver', None)
        image_url = data.get('image_url', None)
        document_url = data.get('document_url', None)
        audio_url = data.get('audio_url', None)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'sender': sender,
                'receiver': receiver,
                'image_url': image_url,
                'document_url': document_url,
                'audio_url': audio_url,
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'sender': event['sender'],
            'receiver': event.get('receiver', None),
            'image_url': event.get('image_url', None),
            'document_url': event.get('document_url', None),
            'audio_url': event.get('audio_url', None),
        }))