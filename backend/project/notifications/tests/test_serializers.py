from django.test import TestCase
from accounts.models import User
from notifications.models import Notification
from notifications.serializers import NotificationSerializer, NotificationCreateSerializer

class NotificationSerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass')
        self.notification = Notification.objects.create(
            user=self.user,
            title="Test Notification",
            message="This is a test notification."
        )

    def test_notification_serializer_fields(self):
        serializer = NotificationSerializer(instance=self.notification)
        self.assertEqual(serializer.data['user']['username'], self.user.username)
        self.assertEqual(serializer.data['title'], "Test Notification")

    def test_create_serializer_valid(self):
        data = {"user": self.user.id, "title": "New Title", "message": "New message", "read": False}
        serializer = NotificationCreateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        notification = serializer.save()
        self.assertEqual(notification.title, "New Title")