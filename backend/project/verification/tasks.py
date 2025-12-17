# verification/tasks.py
from celery import shared_task
import pytesseract
from PIL import Image
import requests
from io import BytesIO
import face_recognition
import numpy as np
from django.utils import timezone

@shared_task
def process_verification_document(doc_id):
    from .models import VerificationDocument
    doc = VerificationDocument.objects.get(id=doc_id)
    doc.status = 'processing'
    doc.save()

    try:
        # Step 1: Download images
        id_image = Image.open(BytesIO(requests.get(doc.id_card_image).content))
        selfie_image = Image.open(BytesIO(requests.get(doc.selfie_image).content))

        # Step 2: Check if face exists in selfie
        selfie_array = np.array(selfie_image)
        selfie_faces = face_recognition.face_encodings(selfie_array)
        if len(selfie_faces) == 0:
            doc.status = 'rejected'
            doc.rejection_reason = "No face detected in selfie. Please take a clear selfie."
            doc.save()
            return

        doc.face_detected_in_selfie = True

        # Step 3: Check if face in ID card photo
        id_array = np.array(id_image)
        id_faces = face_recognition.face_encodings(id_array)
        if len(id_faces) == 0:
            doc.status = 'rejected'
            doc.rejection_reason = "No face found on ID card photo."
            doc.save()
            return

        doc.face_detected_in_id = True

        # Step 4: Compare the two faces
        match = face_recognition.compare_faces([id_faces[0]], selfie_faces[0], tolerance=0.6)
        score = face_recognition.face_distance([id_faces[0]], selfie_faces[0])[0]
        doc.face_match_score = 1 - score  # higher = better

        # Step 5: Extract text from ID
        text = pytesseract.image_to_string(id_image)
        doc.extracted_text = text

        # Step 6: Final decision
        if doc.face_match_score >= 0.85 and len(text) > 20:
            doc.status = 'approved'
            doc.user.is_verified = True
            doc.user.save()
        else:
            doc.status = 'rejected'
            doc.rejection_reason = f"Face match too low ({doc.face_match_score:.2f}) or text unclear."

        doc.ai_processed_at = timezone.now()
        doc.save()

    except Exception as e:
        doc.status = 'manual_review'
        doc.rejection_reason = f"AI Error: {str(e)}"
        doc.save()


# -------------------------------
# Alias for mechanics/views.py import
verify_user_face = process_verification_document