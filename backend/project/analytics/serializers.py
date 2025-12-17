from rest_framework import serializers
from .models import MerchantAnalytics, MechanicAnalytics, DeliveryAnalytics

class MerchantAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = MerchantAnalytics
        fields = '__all__'

class MechanicAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = MechanicAnalytics
        fields = '__all__'

class DeliveryAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryAnalytics
        fields = '__all__'