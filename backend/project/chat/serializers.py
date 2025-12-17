from rest_framework import serializers
from .models import ChatMessage

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ['id', 'room_name', 'sender', 'receiver', 'content', 'image_url', 'audio_url', 'document_file', 'document_url', 'created_at']

class ChatImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField()

    def validate_image(self, image):
        max_size = 5 * 1024 * 1024
        allowed_types = ['image/jpeg', 'image/png', 'image/webp']
        if image.size > max_size:
            raise serializers.ValidationError("Max file size is 5MB")
        if image.content_type not in allowed_types:
            raise serializers.ValidationError("Only JPEG, PNG, or WebP images are allowed")
        return image

class ChatAudioUploadSerializer(serializers.Serializer):
    audio = serializers.FileField()

    def validate_audio(self, audio):
        max_size = 10 * 1024 * 1024
        allowed_types = ['audio/mpeg', 'audio/wav', 'audio/ogg']
        if audio.size > max_size:
            raise serializers.ValidationError("Max file size is 10MB")
        if audio.content_type not in allowed_types:
            raise serializers.ValidationError("Only MP3, WAV, or OGG audio files are allowed")
        return audio

class ChatDocumentUploadSerializer(serializers.Serializer):
    document = serializers.FileField()

    def validate_document(self, document):
        max_size = 10 * 1024 * 1024
        allowed_types = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
        if document.size > max_size:
            raise serializers.ValidationError("Max file size is 10MB")
        if document.content_type not in allowed_types:
            raise serializers.ValidationError("Only PDF or DOCX files are allowed")
        return document