from django.test import TestCase
from products.models import Product, ProductImage
from products.serializers import ProductSerializer, ProductImageUploadSerializer
from merchant.models import MerchantHub
from django.core.files.uploadedfile import SimpleUploadedFile

class ProductSerializerTests(TestCase):
    def setUp(self):
        self.merchant = MerchantHub.objects.create(
            company_name="Test Merchant",
            subscription_plan="basic"
        )
        self.product = Product.objects.create(
            merchant_hub=self.merchant,
            title="Test Product",
            description="A sample product",
            price=100.00,
            quantity=10
        )

    def test_product_serializer_read(self):
        serializer = ProductSerializer(self.product)
        data = serializer.data
        self.assertEqual(data['title'], "Test Product")
        self.assertEqual(data['merchant']['company_name'], "Test Merchant")

    def test_image_upload_serializer_valid(self):
        img1 = SimpleUploadedFile("test1.jpg", b"file_content", content_type="image/jpeg")
        img2 = SimpleUploadedFile("test2.png", b"file_content", content_type="image/png")
        serializer = ProductImageUploadSerializer(data={"images": [img1, img2]})
        self.assertTrue(serializer.is_valid())

    def test_image_upload_serializer_invalid_type(self):
        invalid_file = SimpleUploadedFile("test.gif", b"file_content", content_type="image/gif")
        serializer = ProductImageUploadSerializer(data={"images": [invalid_file]})
        self.assertFalse(serializer.is_valid())