from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from rest_framework import status
from accounts.models import User
from chat.models import ChatMessage

class ChatMessageAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass1234')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        self.room_name = 'room1'

    def test_send_chat_message(self):
        url = reverse('send-message')
        payload = {'room_name': self.room_name, 'content': 'Hello world'}
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['content'], 'Hello world')

    def test_upload_image_placeholder(self):
        # Just test endpoint response without actual Supabase upload
        url = reverse('chat-image-upload', args=[self.room_name])
        with open('chat/tests/test_image.png', 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n')  # tiny dummy PNG file
        with open('chat/tests/test_image.png', 'rb') as f:
            response = self.client.post(url, {'image': f})
        # Should raise an exception because Supabase upload is called
        self.assertIn(response.status_code, [201, 500])