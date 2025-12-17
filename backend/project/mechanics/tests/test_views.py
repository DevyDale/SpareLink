from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.gis.geos import Point
from mechanics.models import MechanicProfile, MechanicBooking
from merchant.models import MerchantHub

User = get_user_model()

class MechanicViewTests(TestCase):
    def setUp(self):
        self.merchant_user = User.objects.create_user(username='merchant1', password='pass', role='merchant_admin')
        self.merchant_hub = MerchantHub.objects.create(name='Hub', latitude=0, longitude=0)
        self.merchant_user.merchant_hub = self.merchant_hub
        self.merchant_user.save()

        self.mechanic_user = User.objects.create_user(username='mech', password='pass', role='mechanic')
        self.profile = MechanicProfile.objects.create(user=self.mechanic_user, merchant_hub=self.merchant_hub)

        self.client = APIClient()
        self.client.login(username='merchant1', password='pass')

    def test_mechanic_list(self):
        response = self.client.get("/mechanics/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_create_mechanic(self):
        data = {"user": self.mechanic_user.id, "random_identification_number": "MECH123", "verified": True, "status": "on_duty"}
        response = self.client.post("/mechanics/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_nearby_mechanics(self):
        data = {"latitude": 0, "longitude": 0, "radius": 15}
        response = self.client.post("/mechanics/nearby/", data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)