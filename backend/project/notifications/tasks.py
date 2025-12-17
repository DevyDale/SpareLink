# notifications/tasks.py
from celery import shared_task
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Notification
from .push import send_push_to_user  # make sure this is imported


@shared_task
def send_notification(user_id, message, type="info"):
    """
    Sends a notification to a user:
    1. Saves it in the database
    2. Sends it over WebSocket (real-time)
    3. Optionally pushes to mobile via Expo
    """
    from accounts.models import User

    try:
        # 1️⃣ Get the user
        user = User.objects.get(id=user_id)

        # 2️⃣ Save notification in DB
        notification = Notification.objects.create(user=user, message=message, type=type)

        # 3️⃣ WebSocket notification
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'notifications_{user.id}',
            {
                'type': 'send_notification',   # calls send_notification() in consumer
                'notification_type': type,
                'title': "New Notification",
                'message': message
            }
        )

        # 4️⃣ Optional push notification via Expo
        send_push_to_user(user, "New Notification", message)

        return f"Notification sent to user {user_id}"

    except User.DoesNotExist:
        return f"User {user_id} not found"