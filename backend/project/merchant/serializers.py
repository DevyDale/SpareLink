# merchant/serializers.py
from rest_framework import serializers
from .models import MerchantHub

class MerchantHubSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username')
    total_mechanics = serializers.IntegerField(source='mechanics.count', read_only=True)
    total_delivery = serializers.IntegerField(source='delivery_team.count', read_only=True)
    active_orders = serializers.SerializerMethodField()

    class Meta:
        model = MerchantHub
        fields = [
            'id', 'company_name', 'slogan', 'logo', 'cover_photo', 'description',
            'address', 'city', 'phone', 'website', 'whatsapp',
            'subscription_tier', 'is_verified', 'date_joined', 'is_active',
            'mechanics_limit', 'delivery_limit', 'can_export_data', 'can_use_ai_monitoring',
            'owner', 'total_mechanics', 'total_delivery', 'active_orders'
        ]
        read_only_fields = ['is_verified', 'date_joined']

    def get_active_orders(self, obj):
        return obj.orders.filter(status__in=['pending', 'assigned_mechanic', 'in_transit']).count()