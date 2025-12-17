from django.contrib import admin
from .models import Product, ProductImage


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'merchant_hub', 'price', 'quantity', 'created_at']
    list_filter = ['created_at', 'merchant_hub']
    search_fields = ['title', 'merchant_hub__company_name']


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'image_url']
    search_fields = ['product__title']