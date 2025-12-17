from django.test import TestCase
from accounts.models import User
from accounts.serializers import RegisterSerializer, UserSerializer

class UserSerializerTest(TestCase):

    def test_register_serializer_creates_user(self):
        data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "StrongPass123",
            "password2": "StrongPass123"
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, "newuser")
        self.assertTrue(user.check_password("StrongPass123"))

    def test_register_serializer_password_mismatch(self):
        data = {
            "username": "failuser",
            "email": "fail@example.com",
            "password": "pass1",
            "password2": "pass2"
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)

    def test_user_serializer_fields(self):
        user = User.objects.create(username="testuser", email="test@example.com")
        serializer = UserSerializer(user)
        self.assertEqual(serializer.data['username'], "testuser")