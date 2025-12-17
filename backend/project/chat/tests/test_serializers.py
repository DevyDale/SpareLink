from django.test import TestCase
from accounts.models import User
from chat.models import ChatMessage
from chat.serializers import ChatMessageSerializer

class ChatMessageSerializerTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass1234')
        self.chat_message = ChatMessage.objects.create(
            room_name='room1',
            sender=self.user,
            content='Test Message'
        )

    def test_chat_message_serialization(self):
        serializer = ChatMessageSerializer(self.chat_message)
        data = serializer.data
        self.assertEqual(data['content'], 'Test Message')
        self.assertEqual(data['room_name'], 'room1')
        self.assertEqual(data['sender'], self.user.id)