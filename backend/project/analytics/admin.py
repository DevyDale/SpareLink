from django.contrib import admin
from .models import MerchantAnalytics, MechanicAnalytics, DeliveryAnalytics


@admin.register(MerchantAnalytics)
class MerchantAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['merchant_hub', 'total_revenue', 'total_orders', 'updated_at']


@admin.register(MechanicAnalytics)
class MechanicAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['mechanic', 'total_jobs', 'avg_rating']


@admin.register(DeliveryAnalytics)
class DeliveryAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['delivery_person', 'total_deliveries', 'avg_rating']