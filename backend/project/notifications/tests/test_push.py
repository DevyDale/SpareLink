from django.test import TestCase
from accounts.models import User
from notifications.push import send_push_to_user

class PushTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='push_user', password='pass')
        self.user.expo_push_token = "ExponentPushToken[xxxxxxxxxxxx]"
        self.user.save()

    def test_send_push_to_user_no_error(self):
        # We don't assert the actual push delivery (external), just that function runs
        try:
            send_push_to_user(self.user, "Test Title", "Test Body")
        except Exception:
            self.fail("send_push_to_user raised Exception unexpectedly!")