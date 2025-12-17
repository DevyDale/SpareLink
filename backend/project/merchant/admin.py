from django.contrib import admin
from .models import MerchantHub


@admin.register(MerchantHub)
class MerchantHubAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'owner', 'phone', 'subscription_plan', 'created_at']
    list_filter = ['subscription_plan', 'created_at']
    search_fields = ['company_name', 'owner__username', 'phone']
    readonly_fields = ['stripe_customer_id', 'stripe_subscription_id']