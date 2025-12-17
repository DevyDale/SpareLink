from django.db import models
from accounts.models import User

class VerificationDocument(models.Model):
    DOCUMENT_TYPES = [
        ('nin', 'National ID (NIN)'),
        ('drivers_license', "Driver's License"),
        ('international_passport', 'International Passport'),
        ('voters_card', "Voter's Card"),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending Upload'),
        ('uploaded', 'Uploaded – Waiting for AI'),
        ('processing', 'AI is checking...'),
        ('approved', 'Verified'),
        ('rejected', 'Rejected – Try again'),
        ('manual_review', 'Sent to Admin'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verification_docs')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPES)
    id_card_image = models.URLField()  # Photo of ID card (Supabase)
    selfie_image = models.URLField()   # Live selfie (required for face match)

    extracted_text = models.TextField(blank=True)
    face_match_score = models.FloatField(null=True, blank=True)
    face_detected_in_selfie = models.BooleanField(default=False)
    face_detected_in_id = models.BooleanField(default=False)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    rejection_reason = models.TextField(blank=True)

    ai_processed_at = models.DateTimeField(null=True, blank=True)
    admin_reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'document_type')

    def __str__(self):
        return f"{self.user.username} – {self.get_document_type_display()} – {self.status}"


# Define AICaseFlag so imports work
class AICaseFlag(models.Model):
    FLAG_TYPES = [
        ('face_mismatch', 'Face mismatch'),
        ('ocr_failed', 'OCR failed'),
        ('manual_review', 'Requires manual review')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_flags')
    flag_type = models.CharField(max_length=30, choices=FLAG_TYPES)
    detail = models.TextField()
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} – {self.flag_type} – {'Resolved' if self.resolved else 'Pending'}"


# Utility function stub so serializer validation works
def validate_pdf_file(file):
    if not file.name.endswith('.pdf'):
        raise ValueError("File must be a PDF")