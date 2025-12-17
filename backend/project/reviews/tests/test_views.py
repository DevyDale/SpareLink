from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import User
from mechanics.models import MechanicProfile, MechanicBooking
from delivery.models import DeliveryProfile
from order.models import Order
from reviews.models import MechanicReview, DeliveryReview

class ReviewViewsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer = User.objects.create_user(username="customer", password="pass123", role="customer")
        self.mechanic_user = User.objects.create_user(username="mechanic", password="pass123", role="mechanic")
        self.mechanic = MechanicProfile.objects.create(user=self.mechanic_user)
        self.booking = MechanicBooking.objects.create(mechanic=self.mechanic, customer=self.customer)

        self.delivery_user = User.objects.create_user(username="delivery", password="pass123", role="delivery_person")
        self.delivery_person = DeliveryProfile.objects.create(user=self.delivery_user)
        self.order = Order.objects.create(customer=self.customer)

        self.client.force_authenticate(user=self.customer)

    def test_create_mechanic_review_view(self):
        payload = {
            "mechanic": self.mechanic.id,
            "customer": self.customer.id,
            "booking": self.booking.id,
            "punctuality": 5,
            "skill_level": 5,
            "behaviour": 5,
            "value_for_money": 5,
            "overall_rating": 5,
            "comment": "Excellent"
        }
        response = self.client.post("/mechanic-reviews/", payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MechanicReview.objects.count(), 1)

    def test_create_delivery_review_view(self):
        payload = {
            "delivery_person": self.delivery_person.id,
            "customer": self.customer.id,
            "order": self.order.id,
            "punctuality": 4,
            "behaviour": 4,
            "overall_rating": 4,
            "comment": "Good service"
        }
        response = self.client.post("/delivery-reviews/", payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DeliveryReview.objects.count(), 1)