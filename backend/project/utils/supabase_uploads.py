# utils/supabase.py
import uuid
from pathlib import Path
import requests
from django.conf import settings

def upload_to_supabase(file, bucket: str, instance=None, custom_path: str = None):
    """
    Smart upload with automatic path generation based on model instance
    """
    if custom_path:
        file_path = custom_path
    else:
        uid = uuid.uuid4()
        ext = Path(file.name).suffix
        if bucket == "profile-pictures":
            file_path = f"{instance.id}/{uid}{ext}"
        elif bucket == "product-images":
            file_path = f"{instance.product.id}/{uid}{ext}"
        elif bucket in ["chat-images", "chat-audio", "chat-documents"]:
            file_path = f"{instance.room_name}/{instance.id}/{uid}{ext}"
        elif bucket == "documents":
            file_path = f"{instance.user.id}/{uid}{ext}"
        else:
            file_path = f"{uid}{ext}"

    url = f"{settings.SUPABASE_URL}/storage/v1/object/{bucket}/{file_path}"
    headers = {
        "apikey": settings.SUPABASE_KEY,
        "Authorization": f"Bearer {settings.SUPABASE_KEY}",
        "Content-Type": file.content_type,
    }
    file.seek(0)
    response = requests.put(url, headers=headers, data=file)
    file.seek(0)

    if response.status_code not in [200, 201]:
        raise Exception(f"Upload failed: {response.text}")

    return f"{settings.SUPABASE_URL}/storage/v1/object/public/{bucket}/{file_path}"