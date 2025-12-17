# mechanics/serializers.py
from rest_framework import serializers
from .models import MechanicProfile, MechanicBooking
from accounts.serializers import UserSerializer

# -----------------------------------------
# 1. MECHANIC SERIALIZER — FOR CRUD AND LISTING
# -----------------------------------------
class MechanicSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = MechanicProfile
        fields = [
            'id',
            'user',
            'random_identification_number',
            'verified',
            'avg_rating',
            'profile_picture',
            'status',
            'created_at'
        ]


# -----------------------------------------
# 2. MECHANIC CREATE / UPDATE SERIALIZER
# -----------------------------------------
class MechanicCreateSerializer(serializers.ModelSerializer):
    random_identification_number = serializers.CharField(max_length=15)

    class Meta:
        model = MechanicProfile
        fields = ['user', 'random_identification_number', 'verified', 'profile_picture', 'status']


# -----------------------------------------
# 3. MECHANIC BOOKING SERIALIZER — FOR BOOKINGS
# -----------------------------------------
class MechanicBookingSerializer(serializers.ModelSerializer):
    customer = UserSerializer(read_only=True)
    preferred_mechanic = UserSerializer(read_only=True)

    class Meta:
        model = MechanicBooking
        fields = [
            'id',
            'customer',
            'merchant_hub',
            'preferred_mechanic',
            'assigned_mechanic',
            'service_type',
            'car_issue',
            'car_make_model',
            'customer_location',
            'customer_address',
            'is_emergency',
            'status',
            'created_at'
        ]


# -----------------------------------------
# 4. NEARBY MECHANICS SERIALIZER — FOR MAP / Emergency
# -----------------------------------------
class NearbyMechanicsSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = MechanicProfile
        fields = [
            'id',
            'user',
            'profile_picture',
            'status',
            'avg_rating',
            'current_location'
        ]