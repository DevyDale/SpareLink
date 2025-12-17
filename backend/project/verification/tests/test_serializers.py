from django.test import TestCase
from accounts.models import User
from verification.models import VerificationDocument
from verification.serializers import VerificationDocumentSerializer, VerificationDocumentUploadSerializer

class VerificationSerializersTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass123")
        self.doc = VerificationDocument.objects.create(
            user=self.user,
            document_type="nin",
            id_card_image="http://example.com/id.jpg",
            selfie_image="http://example.com/selfie.jpg"
        )

    def test_verification_document_serializer(self):
        serializer = VerificationDocumentSerializer(self.doc)
        self.assertEqual(serializer.data['id'], self.doc.id)
        self.assertEqual(serializer.data['user']['username'], self.user.username)

    def test_verification_document_upload_serializer_valid(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        file = SimpleUploadedFile("test.pdf", b"file_content", content_type="application/pdf")
        serializer = VerificationDocumentUploadSerializer(data={"file": file})
        self.assertTrue(serializer.is_valid())