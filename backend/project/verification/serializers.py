from rest_framework import serializers
from .models import VerificationDocument, AICaseFlag, validate_pdf_file
from accounts.serializers import UserSerializer

class VerificationDocumentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = VerificationDocument
        fields = [
            'id', 'user', 'document_type', 'id_card_image', 'selfie_image',
            'extracted_text', 'face_match_score', 'face_detected_in_selfie',
            'face_detected_in_id', 'status', 'rejection_reason', 'ai_processed_at',
            'admin_reviewed_at', 'created_at'
        ]

class VerificationDocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, file):
        validate_pdf_file(file)
        return file

class AICaseFlagSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = AICaseFlag
        fields = ['id', 'user', 'flag_type', 'detail', 'resolved', 'created_at']