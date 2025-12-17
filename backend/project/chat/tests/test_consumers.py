from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase
from chat.consumers import ChatConsumer
from channels.layers import get_channel_layer
from channels.routing import URLRouter
from django.urls import re_path
from accounts.models import User
from project.asgi import application

class ChatConsumerTestCase(TransactionTestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass1234')

    async def test_websocket_connect_and_send(self):
        communicator = WebsocketCommunicator(
            application,
            f'/ws/chat/testroom/'
        )
        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Send a message
        await communicator.send_json_to({
            'message': 'Hello',
            'sender': self.user.username
        })

        response = await communicator.receive_json_from()
        self.assertEqual(response['message'], 'Hello')
        self.assertEqual(response['sender'], self.user.username)

        await communicator.disconnect()