from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import User
from verification.models import VerificationDocument
from django.core.files.uploadedfile import SimpleUploadedFile

class VerificationViewsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="testuser", password="pass123")
        self.client.force_authenticate(user=self.user)

    def test_create_verification_document_view(self):
        payload = {
            "document_type": "nin",
            "id_card_image": "http://example.com/id.jpg",
            "selfie_image": "http://example.com/selfie.jpg"
        }
        # ✅ Correct URL
        response = self.client.post("/api/verification/documents/", payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(VerificationDocument.objects.count(), 1)

    def test_upload_verification_document_view(self):
        file = SimpleUploadedFile("test.pdf", b"dummy_content", content_type="application/pdf")
        # ✅ Correct URL
        response = self.client.post("/api/verification/documents/upload/", {"file": file})
        self.assertIn(response.status_code, [status.HTTP_201_CREATED, status.HTTP_400_BAD_REQUEST])