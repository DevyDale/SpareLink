# utils/notifications.py   ← CREATE THIS FILE
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import json


def notify_merchant_mechanic_response(order):
    """
    Call this whenever a mechanic accepts/declines/holds a job
    """
    if not order.mechanic or not order.merchant:
        return

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"merchant_{order.merchant.id}_mechanics",  # e.g. merchant_5_mechanics
        {
            "type": "mechanic_status_update",
            "mechanic_id": order.mechanic.id,
            "status": order.mechanic_response,        # "accepted", "declined", "on_hold"
            "order_id": order.id,
            "customer_name": order.customer.username,
            "product_title": order.product.title if order.product else "Service Job",
            "timestamp": order.updated_at.isoformat()
        }
    )


def notify_customer_mechanic_response(order):
    """
    Notify the customer who placed the order
    """
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"notifications_{order.customer.id}",
        {
            "type": "send_notification",
            "notification_type": "mechanic_response",
            "title": "Mechanic Update",
            "message": f"Your mechanic has {order.mechanic_response} your job request.",
            "order_id": order.id,
        }
    )