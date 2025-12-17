from rest_framework import serializers
from .models import Payment
from .serializers import OrderSerializer

class PaymentSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'order', 'provider', 'provider_payment_id', 'amount', 'status', 'created_at']

class PaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['order', 'provider', 'provider_payment_id', 'amount', 'status']