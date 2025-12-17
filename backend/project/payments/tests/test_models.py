from django.test import TestCase
from django.contrib.auth import get_user_model
from order.models import Order
from payments.models import Payment
from products.models import Product
from merchant.models import MerchantHub
from django.contrib.gis.geos import Point

User = get_user_model()

class PaymentModelTests(TestCase):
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

    def test_create_payment(self):
        payment = Payment.objects.create(
            order=self.order,
            provider="Stripe",
            provider_payment_id="pay_12345",
            amount=120.00,
            status="pending"
        )
        self.assertEqual(payment.order, self.order)
        self.assertEqual(payment.provider, "Stripe")
        self.assertEqual(payment.status, "pending")
        self.assertEqual(str(payment), f"Payment {payment.id} for Order {self.order.id} - pending")