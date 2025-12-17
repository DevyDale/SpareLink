# chat/models.py
from django.db import models
from accounts.models import User
from django.core.exceptions import ValidationError

MAX_DOCUMENT_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_DOCUMENT_TYPES = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']

def validate_document_file(file):
    if file.size > MAX_DOCUMENT_SIZE:
        raise ValidationError("File too big (max 10MB)")
    if file.content_type not in ALLOWED_DOCUMENT_TYPES:
        raise ValidationError("Only PDF or DOCX")

def chat_file_upload_path(instance, filename):
    return f'chat_files/{instance.room_name}/{filename}'

class ChatMessage(models.Model):
    room_name = models.CharField(max_length=255, db_index=True)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField(blank=True)
    image_url = models.URLField(blank=True, null=True)
    audio_url = models.URLField(blank=True, null=True)
    document_file = models.FileField(upload_to=chat_file_upload_path, blank=True, null=True, validators=[validate_document_file])
    document_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender} in {self.room_name}"