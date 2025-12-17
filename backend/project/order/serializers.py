from rest_framework import serializers
from .models import Order
from accounts.serializers import UserSerializer
from products.serializers import ProductSerializer, MerchantSerializer
from mechanics.serializers import MechanicSerializer
from delivery.serializers import DeliverySerializer

class OrderSerializer(serializers.ModelSerializer):
    customer = UserSerializer(read_only=True)
    merchant = MerchantSerializer(read_only=True)
    product = ProductSerializer(read_only=True)
    mechanic = MechanicSerializer(read_only=True)
    delivery_person = DeliverySerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'customer', 'merchant', 'product', 'quantity',
            'total_price', 'status', 'delivery_person', 'mechanic', 'created_at'
        ]

class OrderCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            'customer', 'merchant', 'product', 'quantity',
            'total_price', 'status', 'delivery_person', 'mechanic'
        ]