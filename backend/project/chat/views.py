# chat/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.conf import settings
from .models import ChatMessage
from .serializers import (
    ChatMessageSerializer,
    ChatImageUploadSerializer,
    ChatAudioUploadSerializer,
    ChatDocumentUploadSerializer
)
import requests

def upload_to_supabase(file, bucket_name, identifier):
    """
    Upload a file to Supabase Storage.
    """
    file_name = f"{identifier}/{file.name}"
    url = f"{settings.SUPABASE_URL}/storage/v1/object/{bucket_name}/{file_name}"
    headers = {
        "apikey": settings.SUPABASE_KEY,
        "Authorization": f"Bearer {settings.SUPABASE_KEY}"
    }
    response = requests.put(url, headers=headers, data=file.read())
    if response.status_code not in [200, 201]:
        raise Exception(f"Upload failed: {response.text}")
    return f"{settings.SUPABASE_URL}/storage/v1/object/public/{bucket_name}/{file_name}"

class ChatMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChatMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = serializer.save(sender=request.user)
        return Response(ChatMessageSerializer(message).data, status=status.HTTP_201_CREATED)

class ChatImageUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, room_name):
        serializer = ChatImageUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        image = serializer.validated_data['image']
        path = f"{room_name}/{request.user.id}/{image.name}"
        file_url = upload_to_supabase(image, "chat-images", path)
        message = ChatMessage.objects.create(
            room_name=room_name,
            sender=request.user,
            content="[Image]",
            image_url=file_url
        )
        return Response({"image_url": file_url, "message_id": message.id}, status=status.HTTP_201_CREATED)

class ChatAudioUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, room_name):
        serializer = ChatAudioUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        audio = serializer.validated_data['audio']
        path = f"{room_name}/{request.user.id}/{audio.name}"
        file_url = upload_to_supabase(audio, "chat-audio", path)
        message = ChatMessage.objects.create(
            room_name=room_name,
            sender=request.user,
            content="[Audio]",
            audio_url=file_url
        )
        return Response({"audio_url": file_url, "message_id": message.id}, status=status.HTTP_201_CREATED)

class ChatDocumentUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, room_name):
        serializer = ChatDocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        doc = serializer.validated_data['document']
        path = f"{room_name}/{request.user.id}/{doc.name}"
        file_url = upload_to_supabase(doc, "chat-documents", path)
        message = ChatMessage.objects.create(
            room_name=room_name,
            sender=request.user,
            content="[Document]",
            document_url=file_url
        )
        return Response({"document_url": file_url, "message_id": message.id}, status=status.HTTP_201_CREATED)