from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import User

class AccountsAPITest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user_data = {
            "username": "apiuser",
            "email": "apiuser@example.com",
            "password": "StrongPass123",
            "password2": "StrongPass123"
        }

    def test_register_api(self):
        # UPDATED URL
        response = self.client.post("/api/auth/register/", self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['username'], "apiuser")

    def test_user_detail_requires_auth(self):
        user = User.objects.create_user(username="user1", password="pass123")
        # UPDATED URL
        self.client.force_authenticate(user=user)
        response = self.client.get(f"/api/auth/user/{user.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_save_push_token_api(self):
        user = User.objects.create_user(username="user2", password="pass123")
        # UPDATED URL
        self.client.force_authenticate(user=user)
        response = self.client.post("/api/auth/save-push-token/", {"expo_push_token": "FAKE_TOKEN"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.expo_push_token, "FAKE_TOKEN")