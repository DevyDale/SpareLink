from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'phone', 'role', 'merchant_hub', 'is_verified', 'is_active']
    list_filter = ['role', 'is_verified', 'date_joined']
    search_fields = ['username', 'phone', 'email', 'sparelink_staff_id']
    readonly_fields = ['sparelink_staff_id', 'staff_pin']  # removed expo_push_token

    fieldsets = UserAdmin.fieldsets + (
        ('SpareLink Info', {
            'fields': (
                'role', 'phone', 'merchant_hub', 'sparelink_staff_id', 'staff_pin',
                'profile_picture', 'is_verified'
            )
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('SpareLink Info', {
            'fields': ('phone', 'role', 'merchant_hub')
        }),
    )