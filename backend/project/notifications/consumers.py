import json
from channels.generic.websocket import AsyncWebsocketConsumer

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.group_name = f'notifications_{self.user_id}'

        # Join user's notification group
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        # Leave group
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        """
        Receives message from WebSocket client (optional)
        Payload example:
        {
            "type": "chat" or "offer",
            "title": "New Message",
            "message": "Hey there!",
            "image_url": "https://...",
            "document_url": "https://...",
            "audio_url": "https://..."
        }
        """
        data = json.loads(text_data)
        notification_type = data.get('type', 'general')
        title = data.get('title')
        message = data.get('message')
        image_url = data.get('image_url')
        document_url = data.get('document_url')
        audio_url = data.get('audio_url')

        # Broadcast to the group
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'send_notification',
                'notification_type': notification_type,
                'title': title,
                'message': message,
                'image_url': image_url,
                'document_url': document_url,
                'audio_url': audio_url,
            }
        )

    async def send_notification(self, event):
        """
        Send notification to WebSocket client
        """
        await self.send(text_data=json.dumps({
            'type': event['notification_type'],
            'title': event['title'],
            'message': event['message'],
            'image_url': event.get('image_url'),
            'document_url': event.get('document_url'),
            'audio_url': event.get('audio_url'),
        }))