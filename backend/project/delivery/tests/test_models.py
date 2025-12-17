from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub
from delivery.models import DeliveryProfile

class DeliveryProfileModelTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass1234')
        self.hub = MerchantHub.objects.create(name="Hub1", location="Somewhere")
        self.delivery_profile = DeliveryProfile.objects.create(
            user=self.user,
            merchant_hub=self.hub,
            vehicle_type='Bike',
            vehicle_plate='ABC123'
        )

    def test_delivery_profile_str(self):
        self.assertEqual(str(self.delivery_profile), f"Delivery: {self.user.username}")

    def test_default_values(self):
        self.assertTrue(self.delivery_profile.is_available)
        self.assertFalse(self.delivery_profile.verified)
        self.assertEqual(self.delivery_profile.avg_rating, 0.0)