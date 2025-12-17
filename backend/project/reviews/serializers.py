from rest_framework import serializers
from .models import MechanicReview, DeliveryReview
from accounts.serializers import UserSerializer
from mechanics.serializers import MechanicSerializer
from delivery.serializers import DeliverySerializer

class MechanicReviewSerializer(serializers.ModelSerializer):
    mechanic = MechanicSerializer(read_only=True)
    customer = UserSerializer(read_only=True)

    class Meta:
        model = MechanicReview
        fields = ['id', 'mechanic', 'customer', 'rating', 'comment', 'created_at']

class MechanicReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MechanicReview
        fields = ['mechanic', 'customer', 'rating', 'comment']

class DeliveryReviewSerializer(serializers.ModelSerializer):
    delivery = DeliverySerializer(read_only=True)
    customer = UserSerializer(read_only=True)

    class Meta:
        model = DeliveryReview
        fields = ['id', 'delivery', 'customer', 'rating', 'comment', 'created_at']

class DeliveryReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryReview
        fields = ['delivery', 'customer', 'rating', 'comment']