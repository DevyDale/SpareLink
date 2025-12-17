# analytics/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer

class AnalyticsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['user'].id  # only authenticated users
        self.group_name = f'analytics_{self.user_id}'

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def send_analytics(self, event):
        # event contains serialized analytics data
        await self.send(text_data=json.dumps(event['data']))