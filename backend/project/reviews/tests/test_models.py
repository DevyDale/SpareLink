from django.test import TestCase
from accounts.models import User
from mechanics.models import MechanicProfile, MechanicBooking
from merchant.models import MerchantHub
from delivery.models import DeliveryProfile
from order.models import Order
from reviews.models import MechanicReview, DeliveryReview, MerchantReview

class ReviewModelsTestCase(TestCase):
    def setUp(self):
        # Users
        self.customer = User.objects.create_user(username="customer", password="pass123")
        self.mechanic_user = User.objects.create_user(username="mechanic", password="pass123", role="mechanic")
        self.delivery_user = User.objects.create_user(username="delivery", password="pass123", role="delivery_person")

        # Merchant and Order
        self.merchant = MerchantHub.objects.create(company_name="Shop", subscription_plan="basic")
        self.order = Order.objects.create(customer=self.customer)

        # Mechanic Profile and Booking
        self.mechanic = MechanicProfile.objects.create(user=self.mechanic_user)
        self.booking = MechanicBooking.objects.create(mechanic=self.mechanic, customer=self.customer)

        # Delivery Profile
        self.delivery_person = DeliveryProfile.objects.create(user=self.delivery_user)

    def test_mechanic_review_creation(self):
        review = MechanicReview.objects.create(
            mechanic=self.mechanic,
            customer=self.customer,
            booking=self.booking,
            punctuality=5,
            skill_level=5,
            behaviour=4,
            value_for_money=5,
            overall_rating=5,
            comment="Excellent!"
        )
        self.assertTrue(review.is_positive)
        self.assertEqual(str(review), f"{self.customer} → {self.mechanic} (5★)")

    def test_delivery_review_creation(self):
        review = DeliveryReview.objects.create(
            delivery_person=self.delivery_person,
            customer=self.customer,
            order=self.order,
            punctuality=4,
            behaviour=4,
            overall_rating=4,
            comment="Good service"
        )
        self.assertTrue(review.is_positive)
        self.assertEqual(str(review), f"{self.customer} → {self.delivery_person} (4★)")

    def test_merchant_review_creation(self):
        review = MerchantReview.objects.create(
            merchant_hub=self.merchant,
            customer=self.customer,
            order=self.order,
            product_quality=5,
            customer_service=4,
            delivery_speed=3,
            overall_rating=4,
            comment="Nice shop"
        )
        self.assertEqual(str(review), f"{self.customer} → {self.merchant} (4★)")