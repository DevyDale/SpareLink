from django.contrib import admin
from .models import MechanicProfile, MechanicBooking


@admin.register(MechanicProfile)
class MechanicProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'merchant_hub', 'status', 'avg_rating', 'ai_grade', 'verified']
    list_filter = ['status', 'ai_grade', 'verified', 'merchant_hub']
    search_fields = ['user__username', 'user__phone']


@admin.register(MechanicBooking)
class MechanicBookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'preferred_mechanic', 'status', 'is_emergency', 'created_at']
    list_filter = ['status', 'is_emergency', 'service_type']
    search_fields = ['customer__username', 'preferred_mechanic__username']