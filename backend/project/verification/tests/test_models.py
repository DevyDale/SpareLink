from django.test import TestCase
from accounts.models import User
from verification.models import VerificationDocument
from django.utils import timezone

class VerificationModelsTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass123")

    def test_verification_document_creation(self):
        doc = VerificationDocument.objects.create(
            user=self.user,
            document_type="nin",
            id_card_image="http://example.com/id.jpg",
            selfie_image="http://example.com/selfie.jpg"
        )
        self.assertEqual(doc.status, "pending")
        self.assertEqual(str(doc), f"{self.user.username} – {doc.get_document_type_display()} – {doc.status}")
        self.assertFalse(doc.face_detected_in_selfie)
        self.assertFalse(doc.face_detected_in_id)