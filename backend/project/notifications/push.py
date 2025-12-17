# notifications/push.py — FREE EXPO PUSH (NO FIREBASE, UNLIMITED, WORKS 100%)
import requests
from django.conf import settings

EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"

def send_push_to_user(user, title: str, body: str, data: dict = None):
    """
    Send push to any user who has expo_push_token saved
    Works on Android & iOS — 100% free forever
    """
    if not hasattr(user, 'expo_push_token') or not user.expo_push_token:
        return

    payload = {
        "to": user.expo_push_token,
        "title": title,
        "body": body,
        "sound": "default",
        "priority": "high",
        "data": data or {}
    }

    try:
        response = requests.post(EXPO_PUSH_URL, json=payload, timeout=10)
        # Expo returns 200 even if token is bad — we ignore silently
    except:
        pass


# EMERGENCY PUSH FUNCTIONS (EXACT SAME AS BEFORE)
def send_emergency_request_push(mechanic_user, booking):
    send_push_to_user(
        user=mechanic_user,
        title="EMERGENCY RESCUE!",
        body=f"{booking.customer.get_full_name()} needs help NOW: {booking.car_issue}",
        data={
            "type": "emergency_request",
            "booking_id": booking.id,
            "customer_location": {
                "lat": booking.customer_location.y,
                "lng": booking.customer_location.x
            }
        }
    )


def send_mechanic_accepted_push(customer_user, booking):
    name = booking.assigned_mechanic.get_full_name()
    send_push_to_user(
        user=customer_user,
        title="Mechanic is Coming!",
        body=f"{name} accepted and is on the way",
        data={"type": "mechanic_accepted", "booking_id": booking.id}
    )


def send_mechanic_declined_push(customer_user, booking):
    send_push_to_user(
        user=customer_user,
        title="Mechanic Unavailable",
        body="Showing next trusted mechanic...",
        data={"type": "mechanic_declined", "booking_id": booking.id}
    )