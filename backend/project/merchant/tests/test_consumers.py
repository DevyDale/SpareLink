from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase
from channels.layers import get_channel_layer
from merchant.consumers import MerchantDashboardConsumer
from accounts.models import User
from merchant.models import MerchantHub
import json
from project.asgi import application

class MerchantDashboardConsumerTest(TransactionTestCase):
    async def test_dashboard_connect_and_receive(self):
        user = User.objects.create_user(username='merchant_ws', password='pass', role='merchant_admin')
        hub = MerchantHub.objects.create(owner=user, company_name="WS Hub", address="123 Street", phone="08012345678")

        communicator = WebsocketCommunicator(application, "/ws/merchant/dashboard/")
        communicator.scope['user'] = user
        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Send a dashboard_update event
        channel_layer = get_channel_layer()
        await channel_layer.group_send(
            f"merchant_hub_{hub.id}",
            {
                "type": "dashboard_update",
                "data": {"message": "Hello Hub"}
            }
        )

        response = await communicator.receive_from()
        data = json.loads(response)
        self.assertEqual(data['message'], "Hello Hub")

        await communicator.disconnect()