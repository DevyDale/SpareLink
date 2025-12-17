from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub

class MerchantHubSignalsTest(TestCase):
    def test_create_hub_on_user_creation(self):
        user = User.objects.create_user(username='merchant2', password='pass', role='merchant_admin', phone='08011112222')
        hub = MerchantHub.objects.get(owner=user)
        self.assertIsNotNone(hub)
        self.assertIn("merchant2", hub.company_name)