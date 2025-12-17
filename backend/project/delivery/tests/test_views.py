from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from rest_framework import status
from accounts.models import User
from merchant.models import MerchantHub
from delivery.models import DeliveryProfile

class DeliveryViewSetTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass1234')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        self.hub = MerchantHub.objects.create(name="Hub1", location="Somewhere")

    def test_create_delivery_profile(self):
        url = reverse('delivery-list')
        payload = {
            'user': self.user.id,
            'vehicle_type': 'Bike',
            'vehicle_plate': 'ABC123'
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_list_delivery_profiles(self):
        DeliveryProfile.objects.create(user=self.user, merchant_hub=self.hub, vehicle_type='Bike', vehicle_plate='ABC123')
        url = reverse('delivery-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)