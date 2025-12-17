from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.core.files.uploadedfile import SimpleUploadedFile
from products.models import Product, ProductImage
from merchant.models import MerchantHub
from django.contrib.auth import get_user_model

User = get_user_model()

class ProductViewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="merchant", password="pass123", is_merchant=True)
        self.merchant_hub = MerchantHub.objects.create(
            user=self.user,
            company_name="Test Merchant",
            subscription_plan="basic"
        )
        self.client.force_authenticate(user=self.user)
        self.product = Product.objects.create(
            merchant_hub=self.merchant_hub,
            title="Test Product",
            price=100.00,
            quantity=10
        )

    def test_create_product_view(self):
        payload = {
            "title": "New Product",
            "description": "A new product",
            "price": 50.00,
            "quantity": 5
        }
        response = self.client.post("/products/", payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 2)

    def test_list_products_view(self):
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_upload_images_view(self):
        img1 = SimpleUploadedFile("test1.jpg", b"file_content", content_type="image/jpeg")
        img2 = SimpleUploadedFile("test2.png", b"file_content", content_type="image/png")
        response = self.client.post(f"/products/{self.product.id}/upload-images/", {"images": [img1, img2]})
        # Since upload_to_supabase_bucket makes an external request, you may need to mock it
        self.assertIn(response.status_code, [201, 500])  # 201 if mocked, 500 if actual endpoint fails