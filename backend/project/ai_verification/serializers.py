# ai_verification/serializers.py
from rest_framework import serializers
from .models import VerificationRecord, ReputationScore, AIFlag
from accounts.serializers import UserSerializer


class VerificationRecordSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    reviewed_by = UserSerializer(read_only=True)
    
    class Meta:
        model = VerificationRecord
        fields = '__all__'
        read_only_fields = ['created_at', 'processed_at']


class ReputationScoreSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = ReputationScore
        fields = '__all__'
        read_only_fields = ['last_updated', 'created_at']


class AIFlagSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    resolved_by = UserSerializer(read_only=True)
    
    class Meta:
        model = AIFlag
        fields = '__all__'
        read_only_fields = ['created_at', 'resolved_at']


class DocumentVerificationRequestSerializer(serializers.Serializer):
    document_url = serializers.URLField()
    document_type = serializers.ChoiceField(
        choices=['id_card', 'drivers_license', 'passport', 'business_license'],
        default='id_card'
    )
