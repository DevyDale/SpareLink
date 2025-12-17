from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from order.models import Order
from products.models import Product
from merchant.models import MerchantHub
from payments.models import Payment
from django.contrib.gis.geos import Point

User = get_user_model()

class PaymentViewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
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
        self.client.force_authenticate(user=self.customer)

    def test_create_payment_api(self):
        payload = {
            "order": self.order.id,
            "provider": "Stripe",
            "provider_payment_id": "pay_12345",
            "amount": 120.0,
            "status": "pending"
        }
        response = self.client.post("/payments/", payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        payment = Payment.objects.first()
        self.assertEqual(payment.provider, "Stripe")
        self.assertEqual(payment.amount, 120.0)

    def test_list_payment_api(self):
        Payment.objects.create(order=self.order, provider="Stripe", amount=120.0)
        response = self.client.get("/payments/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)