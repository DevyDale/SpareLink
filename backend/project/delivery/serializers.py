from rest_framework import serializers
from .models import DeliveryProfile
from accounts.serializers import UserSerializer

class DeliverySerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = DeliveryProfile
        fields = ['id', 'user', 'vehicle_info', 'profile_picture', 'verified', 'avg_rating', 'created_at']

class DeliveryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryProfile
        fields = ['user', 'vehicle_info', 'profile_picture', 'verified']