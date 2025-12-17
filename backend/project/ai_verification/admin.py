# ai_verification/admin.py
from django.contrib import admin
from .models import VerificationRecord, ReputationScore, AIFlag


@admin.register(VerificationRecord)
class VerificationRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'verification_type', 'status', 'ai_confidence_score', 'created_at']
    list_filter = ['verification_type', 'status', 'is_fraudulent']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'processed_at']
    
    actions = ['approve_verifications', 'reject_verifications']
    
    def approve_verifications(self, request, queryset):
        for verification in queryset:
            verification.approve(reviewed_by=request.user)
        self.message_user(request, f'{queryset.count()} verifications approved')
    approve_verifications.short_description = 'Approve selected verifications'
    
    def reject_verifications(self, request, queryset):
        for verification in queryset:
            verification.reject(reason='Bulk rejection', reviewed_by=request.user)
        self.message_user(request, f'{queryset.count()} verifications rejected')
    reject_verifications.short_description = 'Reject selected verifications'


@admin.register(ReputationScore)
class ReputationScoreAdmin(admin.ModelAdmin):
    list_display = ['user', 'score', 'average_rating', 'is_flagged', 'auto_suspended', 'last_updated']
    list_filter = ['is_flagged', 'auto_suspended']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['last_updated', 'created_at']


@admin.register(AIFlag)
class AIFlagAdmin(admin.ModelAdmin):
    list_display = ['user', 'flag_type', 'severity', 'is_resolved', 'created_at']
    list_filter = ['flag_type', 'severity', 'is_resolved']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'resolved_at']
    
    actions = ['resolve_flags']
    
    def resolve_flags(self, request, queryset):
        for flag in queryset:
            flag.resolve(action='Bulk resolved', resolved_by=request.user)
        self.message_user(request, f'{queryset.count()} flags resolved')
    resolve_flags.short_description = 'Resolve selected flags'
