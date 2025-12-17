# ai_verification/models.py - AI Verification & Monitoring Models
from django.db import models
from django.conf import settings
from django.utils import timezone


class VerificationRecord(models.Model):
    """Track all AI verification attempts"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('flagged', 'Flagged for Review'),
    ]
    
    TYPE_CHOICES = [
        ('document', 'Document Verification'),
        ('facial', 'Facial Recognition'),
        ('background', 'Background Check'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='verification_records'
    )
    verification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Document data
    document_url = models.URLField(max_length=500, blank=True, null=True)
    document_type = models.CharField(max_length=50, blank=True, null=True)  # ID, License, etc.
    
    # AI Analysis Results
    ai_confidence_score = models.FloatField(default=0.0, help_text="0-100 confidence score")
    extracted_data = models.JSONField(default=dict, blank=True)
    fraud_indicators = models.JSONField(default=list, blank=True)
    
    # Review & Decision
    is_fraudulent = models.BooleanField(default=False)
    rejection_reason = models.TextField(blank=True, null=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_users'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'verification_type']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_verification_type_display()} - {self.status}"
    
    def approve(self, reviewed_by=None):
        """Approve verification and update user"""
        self.status = 'approved'
        self.processed_at = timezone.now()
        self.reviewed_by = reviewed_by
        self.save()
        
        # Update user verification status
        self.user.is_verified = True
        self.user.save(update_fields=['is_verified'])
    
    def reject(self, reason: str, reviewed_by=None):
        """Reject verification with reason"""
        self.status = 'rejected'
        self.rejection_reason = reason
        self.processed_at = timezone.now()
        self.reviewed_by = reviewed_by
        self.save()


class ReputationScore(models.Model):
    """Track user reputation for AI monitoring"""
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reputation'
    )
    
    # Overall Score (0-100)
    score = models.FloatField(default=100.0)
    
    # Component Scores
    delivery_score = models.FloatField(default=100.0)
    quality_score = models.FloatField(default=100.0)
    communication_score = models.FloatField(default=100.0)
    reliability_score = models.FloatField(default=100.0)
    
    # Statistics
    total_jobs = models.IntegerField(default=0)
    completed_jobs = models.IntegerField(default=0)
    cancelled_jobs = models.IntegerField(default=0)
    average_rating = models.FloatField(default=0.0)
    
    # Flags & Warnings
    warning_count = models.IntegerField(default=0)
    is_flagged = models.BooleanField(default=False)
    flag_reason = models.TextField(blank=True, null=True)
    flagged_at = models.DateTimeField(null=True, blank=True)
    
    # Auto-enforcement
    auto_suspended = models.BooleanField(default=False)
    suspension_reason = models.TextField(blank=True, null=True)
    suspended_until = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-score']
    
    def __str__(self):
        return f"{self.user.username} - Score: {self.score:.1f}"
    
    def update_score(self):
        """Recalculate overall score from components"""
        self.score = (
            self.delivery_score * 0.3 +
            self.quality_score * 0.3 +
            self.communication_score * 0.2 +
            self.reliability_score * 0.2
        )
        self.save()
    
    def flag_user(self, reason: str):
        """Flag user for low performance"""
        self.is_flagged = True
        self.flag_reason = reason
        self.flagged_at = timezone.now()
        self.warning_count += 1
        self.save()
        
        # Auto-suspend after 3 warnings
        if self.warning_count >= 3:
            self.auto_suspend("Multiple warnings - Auto-suspended by AI")
    
    def auto_suspend(self, reason: str, days: int = 7):
        """Automatically suspend user"""
        self.auto_suspended = True
        self.suspension_reason = reason
        self.suspended_until = timezone.now() + timezone.timedelta(days=days)
        self.user.is_active = False
        self.user.save(update_fields=['is_active'])
        self.save()


class AIFlag(models.Model):
    """Track AI-generated flags for automated enforcement"""
    
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    FLAG_TYPE_CHOICES = [
        ('low_rating', 'Low Rating'),
        ('high_cancellation', 'High Cancellation Rate'),
        ('poor_delivery', 'Poor Delivery Performance'),
        ('customer_complaints', 'Multiple Customer Complaints'),
        ('fraud_suspicion', 'Fraud Suspicion'),
        ('inactive', 'Inactivity'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ai_flags'
    )
    flag_type = models.CharField(max_length=30, choices=FLAG_TYPE_CHOICES)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    
    description = models.TextField()
    ai_reasoning = models.JSONField(default=dict, blank=True)
    
    # Action taken
    action_taken = models.CharField(max_length=100, blank=True, null=True)
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_flags'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_resolved']),
            models.Index(fields=['severity']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_flag_type_display()} ({self.severity})"
    
    def resolve(self, action: str, resolved_by=None):
        """Mark flag as resolved"""
        self.is_resolved = True
        self.action_taken = action
        self.resolved_at = timezone.now()
        self.resolved_by = resolved_by
        self.save()
