from django.test import TestCase
from accounts.models import User
from mechanics.models import MechanicProfile, MechanicBooking
from delivery.models import DeliveryProfile
from order.models import Order
from merchant.models import MerchantHub
from reviews.models import MechanicReview, DeliveryReview
from reviews.serializers import MechanicReviewSerializer, MechanicReviewCreateSerializer, DeliveryReviewSerializer, DeliveryReviewCreateSerializer

class ReviewSerializersTestCase(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username="customer", password="pass123")
        self.mechanic_user = User.objects.create_user(username="mechanic", password="pass123", role="mechanic")
        self.mechanic = MechanicProfile.objects.create(user=self.mechanic_user)
        self.booking = MechanicBooking.objects.create(mechanic=self.mechanic, customer=self.customer)

        self.delivery_user = User.objects.create_user(username="delivery", password="pass123", role="delivery_person")
        self.delivery_person = DeliveryProfile.objects.create(user=self.delivery_user)
        self.order = Order.objects.create(customer=self.customer)

    def test_mechanic_review_serializer(self):
        review = MechanicReview.objects.create(
            mechanic=self.mechanic,
            customer=self.customer,
            booking=self.booking,
            punctuality=5,
            skill_level=4,
            behaviour=5,
            value_for_money=4,
            overall_rating=5,
            comment="Great!"
        )
        serializer = MechanicReviewSerializer(review)
        self.assertEqual(serializer.data['overall_rating'], 5)

    def test_mechanic_review_create_serializer(self):
        payload = {
            "mechanic": self.mechanic.id,
            "customer": self.customer.id,
            "booking": self.booking.id,
            "punctuality": 4,
            "skill_level": 5,
            "behaviour": 4,
            "value_for_money": 5,
            "overall_rating": 4,
            "comment": "Good job"
        }
        serializer = MechanicReviewCreateSerializer(data=payload)
        self.assertTrue(serializer.is_valid())

    def test_delivery_review_serializer(self):
        review = DeliveryReview.objects.create(
            delivery_person=self.delivery_person,
            customer=self.customer,
            order=self.order,
            punctuality=4,
            behaviour=4,
            overall_rating=4,
            comment="On time"
        )
        serializer = DeliveryReviewSerializer(review)
        self.assertEqual(serializer.data['overall_rating'], 4)