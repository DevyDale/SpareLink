from django.test import TestCase
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from order.models import Order
from products.models import Product
from merchant.models import MerchantHub
from notifications.push import send_push_to_user

User = get_user_model()

class OrderSignalsTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username="cust", password="test123")
        self.merchant = User.objects.create_user(username="merchant", password="test123", is_merchant=True)
        self.merchant_hub = MerchantHub.objects.create(user=self.merchant, company_name="Test Shop", latitude=10.0, longitude=20.0)
        self.product = Product.objects.create(name="Test Product", merchant=self.merchant, price=100)

    @patch('notifications.push.send_push_to_user')
    def test_rider_notification_on_ready_order(self, mock_send_push):
        order = Order.objects.create(
            customer=self.customer,
            merchant_hub=self.merchant_hub,
            product=self.product,
            product_price=100,
            delivery_name="John Doe",
            delivery_phone="1234567890",
            delivery_address="123 Street",
            delivery_location=Point(10.0, 20.0),
            payment_method="online_transfer",
            status="ready_for_delivery"
        )
        rider = User.objects.create_user(username="rider", password="test123", is_delivery=True)
        order.delivery_rider = rider
        order.save()
        mock_send_push.assert_called_once()