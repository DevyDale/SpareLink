from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase
from delivery.consumers import DeliveryTrackingConsumer
from accounts.models import User
from order.models import Order
from delivery.models import DeliveryProfile
from channels.layers import get_channel_layer
from project.asgi import application
class DeliveryConsumerTestCase(TransactionTestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass1234')
        self.customer = User.objects.create_user(username='customer', password='pass1234')
        self.order = Order.objects.create(customer_id=self.customer.id)  # Add required fields
        self.delivery_profile = DeliveryProfile.objects.create(user=self.user, merchant_hub_id=1, vehicle_type='Bike', vehicle_plate='ABC123')
        self.order.delivery_person = self.delivery_profile
        self.order.save()

    async def test_websocket_connect_and_receive(self):
        communicator = WebsocketCommunicator(
            application,
            f'/ws/delivery/{self.order.id}/'
        )
        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # Send location update
        await communicator.send_json_to({'lat': 10.0, 'lng': 20.0})
        response = await communicator.receive_json_from()
        self.assertEqual(response['type'], 'location_update')
        self.assertEqual(response['lat'], 10.0)
        self.assertEqual(response['lng'], 20.0)

        await communicator.disconnect()