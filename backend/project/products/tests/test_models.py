from django.test import TestCase
from merchant.models import MerchantHub
from products.models import Product, ProductImage

class ProductModelTests(TestCase):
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

    def test_product_creation(self):
        self.assertEqual(self.product.title, "Test Product")
        self.assertEqual(self.product.merchant_hub, self.merchant)
        self.assertEqual(str(self.product), "Test Product")

    def test_product_image_creation(self):
        image = ProductImage.objects.create(
            product=self.product,
            image_url="http://example.com/image.jpg"
        )
        self.assertEqual(image.product, self.product)
        self.assertEqual(str(image.image_url), "http://example.com/image.jpg")