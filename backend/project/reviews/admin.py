from django.contrib import admin
from .models import MerchantReview, MechanicReview


@admin.register(MerchantReview)
class MerchantReviewAdmin(admin.ModelAdmin):
    list_display = ['merchant_hub', 'customer', 'overall_rating', 'created_at']


@admin.register(MechanicReview)
class MechanicReviewAdmin(admin.ModelAdmin):
    list_display = ['mechanic', 'customer', 'overall_rating', 'created_at']