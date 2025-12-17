from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase
from accounts.models import User
from notifications.consumers import NotificationConsumer
import json
from project.asgi import application

class NotificationConsumerTest(TransactionTestCase):
    async def test_connect_and_receive(self):
        user = User.objects.create_user(username='ws_user', password='pass')
        communicator = WebsocketCommunicator(application, f"/ws/notifications/{user.id}/")
        communicator.scope['user'] = user

        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Send a message to the WebSocket
        message_data = {"type": "chat", "title": "Hello", "message": "Test message"}
        await communicator.send_json_to(message_data)

        response = await communicator.receive_json_from()
        self.assertEqual(response['title'], "Hello")
        self.assertEqual(response['message'], "Test message")

        await communicator.disconnect()