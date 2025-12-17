from django.contrib import admin
from .models import VerificationDocument


@admin.register(VerificationDocument)
class VerificationDocumentAdmin(admin.ModelAdmin):
    list_display = ['user', 'document_type', 'status', 'created_at']
    list_filter = ['status', 'document_type']
    search_fields = ['user__username']