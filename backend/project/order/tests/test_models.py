from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from order.models import Order, ChatRoom, OrderTimeline
from products.models import Product
from merchant.models import MerchantHub

User = get_user_model()

class OrderModelTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username="cust", password="test123")
        self.merchant = User.objects.create_user(username="merchant", password="test123", is_merchant=True)
        self.merchant_hub = MerchantHub.objects.create(user=self.merchant, company_name="Test Shop", latitude=10.0, longitude=20.0)
        self.product = Product.objects.create(name="Test Product", merchant=self.merchant, price=100)

    def test_order_creation_and_total_amount(self):
        order = Order.objects.create(
            customer=self.customer,
            merchant_hub=self.merchant_hub,
            product=self.product,
            product_price=100,
            delivery_fee=20,
            delivery_name="John Doe",
            delivery_phone="1234567890",
            delivery_address="123 Street",
            delivery_location=Point(10.0, 20.0),
            payment_method="online_transfer"
        )
        self.assertEqual(order.total_amount, 120)
        self.assertFalse(order.payment_completed)

    def test_order_save_auto_status_pickup(self):
        order = Order.objects.create(
            customer=self.customer,
            merchant_hub=self.merchant_hub,
            product=self.product,
            product_price=100,
            delivery_name="John Doe",
            delivery_phone="1234567890",
            delivery_address="123 Street",
            delivery_location=Point(10.0, 20.0),
            payment_method="pickup",
            payment_confirmed=True
        )
        self.assertEqual(order.status, 'ready_for_pickup')
        self.assertTrue(order.payment_completed)

class ChatRoomModelTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username="cust", password="test123")
        self.merchant = User.objects.create_user(username="merchant", password="test123", is_merchant=True)
        self.merchant_hub = MerchantHub.objects.create(user=self.merchant, company_name="Test Shop", latitude=10.0, longitude=20.0)
        self.product = Product.objects.create(name="Test Product", merchant=self.merchant, price=100)
        self.order = Order.objects.create(
            customer=self.customer,
            merchant_hub=self.merchant_hub,
            product=self.product,
            product_price=100,
            delivery_name="John Doe",
            delivery_phone="1234567890",
            delivery_address="123 Street",
            delivery_location=Point(10.0, 20.0),
            payment_method="online_transfer"
        )

    def test_chatroom_creation(self):
        chat = ChatRoom.objects.create(order=self.order, name="Customer Support")
        chat.participants.add(self.customer)
        self.assertEqual(chat.order, self.order)
        self.assertIn(self.customer, chat.participants.all())