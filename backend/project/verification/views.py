from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.conf import settings
import requests

from .models import VerificationDocument, AICaseFlag
from .serializers import (
    VerificationDocumentSerializer,
    VerificationDocumentUploadSerializer,
    AICaseFlagSerializer
)
from verification.tasks import process_verification_document

# CRUD for Verification Documents
class VerificationDocumentViewSet(viewsets.ModelViewSet):
    queryset = VerificationDocument.objects.all().order_by('-created_at')
    serializer_class = VerificationDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        doc = serializer.save(user=self.request.user)
        process_verification_document.delay(doc.id)

# CRUD for AI Flags
class AICaseFlagViewSet(viewsets.ModelViewSet):
    queryset = AICaseFlag.objects.all().order_by('-created_at')
    serializer_class = AICaseFlagSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

# Upload PDF to Supabase Storage
class VerificationDocumentUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = VerificationDocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        file = serializer.validated_data['file']

        # Upload to Supabase Storage
        file_name = f"{request.user.id}/{file.name}"
        url = f"{settings.SUPABASE_URL}/storage/v1/object/documents/{file_name}"
        headers = {
            "apikey": settings.SUPABASE_KEY,
            "Authorization": f"Bearer {settings.SUPABASE_KEY}"
        }
        response = requests.put(url, headers=headers, data=file.read())
        if response.status_code not in [200, 201]:
            return Response({"error": response.text}, status=status.HTTP_400_BAD_REQUEST)

        file_url = f"{settings.SUPABASE_URL}/storage/v1/object/public/documents/{file_name}"
        doc = VerificationDocument.objects.create(user=request.user, doc_type=file.name, file_url=file_url)

        # Trigger OCR task asynchronously
        process_verification_document.delay(doc.id)

        return Response({"file_url": file_url}, status=status.HTTP_201_CREATED)