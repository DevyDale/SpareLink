from django.test import TestCase
from accounts.models import User
from chat.models import ChatMessage

class ChatMessageModelTestCase(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='pass1234')
        self.user2 = User.objects.create_user(username='user2', password='pass1234')
        self.chat_message = ChatMessage.objects.create(
            room_name='room1',
            sender=self.user1,
            content='Hello'
        )

    def test_chat_message_str(self):
        self.assertEqual(str(self.chat_message), f"{self.user1} in room1")

    def test_chat_message_fields(self):
        self.assertEqual(self.chat_message.content, 'Hello')
        self.assertEqual(self.chat_message.room_name, 'room1')
        self.assertEqual(self.chat_message.sender, self.user1)