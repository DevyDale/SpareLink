from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import User
from merchant.models import MerchantHub

class MerchantHubViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='merchant1', password='pass', role='merchant_admin')
        self.client = APIClient()
        self.client.login(username='merchant1', password='pass')
        self.hub = MerchantHub.objects.create(
            owner=self.user,
            company_name="Test Hub",
            address="123 Test St",
            phone="08098765432"
        )

    def test_get_my_hub(self):
        response = self.client.get("/hub/my_hub/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['company_name'], "Test Hub")

    def test_dashboard_endpoint(self):
        response = self.client.get(f"/hub/{self.hub.id}/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_orders', response.data)
        self.assertIn('total_mechanics', response.data)