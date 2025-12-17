from django.urls import path
from .views import ChatMessageView, ChatImageUploadView, ChatAudioUploadView, ChatDocumentUploadView

urlpatterns = [
    path('send/', ChatMessageView.as_view(), name='send-message'),
    path('<str:room_name>/upload-image/', ChatImageUploadView.as_view(), name='chat-image-upload'),
    path('<str:room_name>/upload-audio/', ChatAudioUploadView.as_view(), name='chat-audio-upload'),
    path('<str:room_name>/upload-document/', ChatDocumentUploadView.as_view(), name='chat-document-upload'),
]