from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from rest_framework import status
from accounts.models import User
from merchant.models import MerchantHub
from analytics.models import MerchantAnalytics

class MerchantAnalyticsAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='merchant1', password='test1234')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        self.merchant_hub = MerchantHub.objects.create(owner=self.user, company_name='Shop1', address='Addr', city='City', phone='08012345678')
        self.analytics = MerchantAnalytics.objects.create(merchant_hub=self.merchant_hub, total_revenue=1000, total_orders=5)

    def test_get_merchant_analytics_list(self):
        url = reverse('merchantanalytics-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['total_orders'], 5)

    def test_get_merchant_analytics_detail(self):
        url = reverse('merchantanalytics-detail', args=[self.analytics.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_revenue'], '1000.00')