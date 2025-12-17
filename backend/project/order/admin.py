from django.contrib import admin
from .models import Order, OrderTimeline, ChatRoom


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'merchant_hub', 'total_amount', 'status', 'payment_method', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at', 'merchant_hub']
    search_fields = ['id', 'customer__username', 'delivery_phone']
    readonly_fields = ['total_amount', 'payment_completed']


@admin.register(OrderTimeline)
class OrderTimelineAdmin(admin.ModelAdmin):
    list_display = ['order', 'action', 'done_by', 'created_at']
    list_filter = ['action', 'created_at']


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ['order', 'name']