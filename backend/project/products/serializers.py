from rest_framework import serializers
from .models import Product, ProductImage
from merchant.models import MerchantHub  # <-- Correct model

class MerchantSerializer(serializers.ModelSerializer):
    class Meta:
        model = MerchantHub
        fields = ['id', 'company_name', 'subscription_plan']  # match your MerchantHub fields

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image_url', 'created_at']

class ProductSerializer(serializers.ModelSerializer):
    merchant = MerchantSerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'merchant', 'title', 'description', 'price', 'quantity', 'images', 'created_at']

class ProductImageUploadSerializer(serializers.Serializer):
    images = serializers.ListField(
        child=serializers.ImageField(),
        allow_empty=False,
        max_length=4
    )

    def validate_images(self, images):
        if len(images) > 4:
            raise serializers.ValidationError("You can upload a maximum of 4 images per product")
        for image in images:
            if image.size > 5*1024*1024:
                raise serializers.ValidationError("Max file size is 5MB")
            if image.content_type not in ['image/jpeg','image/png']:
                raise serializers.ValidationError("Only JPEG and PNG files are allowed")
        return images