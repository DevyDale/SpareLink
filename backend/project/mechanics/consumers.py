# mechanics/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

class MechanicStatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.merchant_id = self.scope['url_route']['kwargs']['merchant_id']
        self.group_name = f"merchant_{self.merchant_id}_mechanics"

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def mechanic_status_update(self, event):
        await self.send(text_data=json.dumps({
            'mechanic_id': event['mechanic_id'],
            'status': event['status'],
            'location': event.get('location'),
            'on_hold_for_order': event.get('on_hold_for_order')
        }))