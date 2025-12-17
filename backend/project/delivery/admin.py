from django.contrib import admin
from .models import DeliveryProfile


@admin.register(DeliveryProfile)
class DeliveryProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'merchant_hub', 'vehicle_type', 'is_available', 'avg_rating']
    list_filter = ['is_available', 'merchant_hub']
    search_fields = ['user__username', 'user__phone', 'vehicle_plate']