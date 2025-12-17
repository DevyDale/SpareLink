from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import User
from notifications.models import Notification

class NotificationViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass')
        self.client = APIClient()
        self.client.login(username='user1', password='pass')
        self.notification = Notification.objects.create(user=self.user, title="Test", message="Message")

    def test_list_notifications(self):
        response = self.client.get("/notifications/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['title'], "Test")

    def test_create_notification(self):
        data = {"user": self.user.id, "title": "New", "message": "Message", "read": False}
        response = self.client.post("/notifications/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], "New")