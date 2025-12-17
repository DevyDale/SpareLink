from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub
from merchant.serializers import MerchantHubSerializer

class MerchantHubSerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='merchant1', password='pass', role='merchant_admin')
        self.hub = MerchantHub.objects.create(
            owner=self.user,
            company_name="Test Hub",
            address="123 Test St",
            phone="08098765432"
        )

    def test_serializer_output(self):
        serializer = MerchantHubSerializer(instance=self.hub)
        self.assertEqual(serializer.data['owner'], self.user.username)
        self.assertIn('total_mechanics', serializer.data)