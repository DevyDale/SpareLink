from django.db import models
from accounts.models import User
from django.core.exceptions import ValidationError

from merchant.models import MerchantHub

# Validators
def validate_file_size(file):
    max_size = 5 * 1024 * 1024  # 5 MB
    if file.size > max_size:
        raise ValidationError("Max file size is 5MB")

def validate_image_mime(file):
    allowed_types = ['image/jpeg', 'image/png']
    if file.content_type not in allowed_types:
        raise ValidationError("Only JPEG and PNG files are allowed")

# Make sure you have a MerchantHub model imported or defined
# from merchants.models import MerchantHub  

class Product(models.Model):
    merchant_hub = models.ForeignKey(
        MerchantHub,
        on_delete=models.CASCADE,
        related_name='products'  # Now you can do: hub.products.all()
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image_url = models.CharField(max_length=1024)
    created_at = models.DateTimeField(auto_now_add=True)