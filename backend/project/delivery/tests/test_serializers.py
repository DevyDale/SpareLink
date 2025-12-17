from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub
from delivery.models import DeliveryProfile
from delivery.serializers import DeliverySerializer, DeliveryCreateSerializer

class DeliverySerializerTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass1234')
        self.hub = MerchantHub.objects.create(name="Hub1", location="Somewhere")
        self.delivery_profile = DeliveryProfile.objects.create(
            user=self.user,
            merchant_hub=self.hub,
            vehicle_type='Bike',
            vehicle_plate='ABC123'
        )

    def test_delivery_serializer(self):
        serializer = DeliverySerializer(self.delivery_profile)
        data = serializer.data
        self.assertEqual(data['user']['username'], 'user1')
        self.assertIn('vehicle_info', data)

    def test_delivery_create_serializer(self):
        payload = {
            'user': self.user.id,
            'vehicle_type': 'Car',
            'vehicle_plate': 'XYZ789',
            'verified': True
        }
        serializer = DeliveryCreateSerializer(data=payload)
        self.assertTrue(serializer.is_valid())