from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order, ChatRoom, OrderTimeline
from utils.notifications import (
    notify_merchant_mechanic_response,
    notify_customer_mechanic_response
)
from notifications.push import send_push_to_user


# --------------------------------------------------
# 1. When an order is created → create default chat rooms
# --------------------------------------------------
@receiver(post_save, sender=Order)
def create_order_chat_rooms(sender, instance, created, **kwargs):
    if not created:
        return

    customer = instance.customer

    # Assign existing sales rep or fallback to any merchant's sales rep
    sales_rep = instance.sales_rep or instance.merchant_hub.team_members.filter(role='sales_rep').first()

    if sales_rep:
        ChatRoom.objects.create(
            order=instance,
            name="Customer Support",
            participants=[customer, sales_rep]
        )

    # Delivery rider chat will be created later when assigned


# --------------------------------------------------
# 2. When mechanic_response is updated → send push notifications
# --------------------------------------------------
@receiver(post_save, sender=Order)
def order_updated_notifications(sender, instance, created, **kwargs):
    if created:
        return

    if instance.mechanic_response:
        notify_merchant_mechanic_response(instance)
        notify_customer_mechanic_response(instance)


# --------------------------------------------------
# 3. When rider gets assigned & order becomes ready → notify rider
# --------------------------------------------------
@receiver(post_save, sender=Order)
def notify_rider_when_assigned(sender, instance, created, **kwargs):
    if created:
        return

    # Condition: Rider assigned + order ready
    if instance.delivery_rider and instance.status == "ready_for_delivery":

        # Prevent duplicate notifications
        if not hasattr(instance, "_rider_notified"):
            send_push_to_user(
                user=instance.delivery_rider,
                title="NEW DELIVERY JOB!",
                body=f"Go to {instance.merchant_hub.company_name} to collect package",
                data={
                    "type": "new_delivery",
                    "order_id": instance.id,
                    "action": "come_to_shop",
                    "shop_location": {
                        "lat": instance.merchant_hub.latitude,
                        "lng": instance.merchant_hub.longitude
                    }
                }
            )

            # Temp attribute to avoid multiple sends
            instance._rider_notified = True