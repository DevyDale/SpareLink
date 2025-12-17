from django.contrib import admin
from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'room_name', 'created_at']
    list_filter = ['created_at']
    search_fields = ['sender__username', 'content']