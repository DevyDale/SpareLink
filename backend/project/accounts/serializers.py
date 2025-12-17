from rest_framework import serializers
from .models import User
from django.contrib.auth.password_validation import validate_password


class UserSerializer(serializers.ModelSerializer):
    is_merchant = serializers.SerializerMethodField()
    is_mechanic = serializers.SerializerMethodField()
    is_delivery = serializers.SerializerMethodField()
    verified = serializers.BooleanField(source='is_verified')

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'is_merchant', 'is_mechanic', 'is_delivery', 'phone', 'verified']

    def get_is_merchant(self, obj):
        return obj.role == 'merchant_admin'

    def get_is_mechanic(self, obj):
        return obj.role == 'mechanic'

    def get_is_delivery(self, obj):
        return obj.role == 'delivery_rider'


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    is_merchant = serializers.BooleanField(default=False, write_only=True)
    is_mechanic = serializers.BooleanField(default=False, write_only=True)
    is_delivery = serializers.BooleanField(default=False, write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'is_merchant', 'is_mechanic', 'is_delivery']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn’t match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')

        role = 'customer'
        if validated_data.pop('is_merchant', False):
            role = 'merchant_admin'
        elif validated_data.pop('is_mechanic', False):
            role = 'mechanic'
        elif validated_data.pop('is_delivery', False):
            role = 'delivery_rider'

        user = User.objects.create(
            username=validated_data['username'],
            email=validated_data['email'],
            role=role
        )
        user.set_password(validated_data['password'])
        user.save()
        return user


class GoogleAuthSerializer(serializers.Serializer):
    token = serializers.CharField()