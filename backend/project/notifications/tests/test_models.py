from django.test import TestCase
from accounts.models import User
from notifications.models import Notification

class NotificationModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass')
        self.notification = Notification.objects.create(
            user=self.user,
            title="Test Notification",
            message="This is a test notification."
        )

    def test_str_method(self):
        self.assertEqual(str(self.notification), f"Notification {self.notification.id} for {self.user.username}")

    def test_default_read_false(self):
        self.assertFalse(self.notification.read)