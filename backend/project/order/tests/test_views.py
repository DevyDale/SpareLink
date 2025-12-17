from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from order.models import Order
from products.models import Product
from merchant.models import MerchantHub

User = get_user_model()

class OrderAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer = User.objects.create_user(username="cust", password="test123")
        self.merchant = User.objects.create_user(username="merchant", password="test123", is_merchant=True)
        self.merchant_hub = MerchantHub.objects.create(user=self.merchant, company_name="Test Shop", latitude=10.0, longitude=20.0)
        self.product = Product.objects.create(name="Test Product", merchant=self.merchant, price=100)
        self.client.force_authenticate(user=self.customer)

    def test_create_order_api(self):
        payload = {
            "product": self.product.id,
            "product_price": 100,
            "delivery_name": "John Doe",
            "delivery_phone": "1234567890",
            "delivery_address": "123 Street",
            "delivery_location": {"type": "Point", "coordinates": [20.0, 10.0]},
            "payment_method": "online_transfer"
        }
        response = self.client.post("/orders/", payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.customer, self.customer)
        self.assertEqual(order.total_amount, 100)

    def test_mechanic_response_api(self):
        mechanic = User.objects.create_user(username="mech", password="test123", is_mechanic=True)
        order = Order.objects.create(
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
        order.mechanic = mechanic
        order.save()
        self.client.force_authenticate(user=mechanic)
        response = self.client.post(f"/orders/{order.id}/mechanic-response/", {"response": "accepted"}, format="json")
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, "mechanic_enroute")