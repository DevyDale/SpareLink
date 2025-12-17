# analytics/signals.py
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from order.models import Order
from analytics.models import MerchantAnalytics
from analytics.utils import broadcast_merchant_analytics


@receiver([post_save, post_delete], sender=Order)
def update_merchant_analytics_on_order_change(sender, instance, **kwargs):
    """
    Automatically update merchant analytics whenever an order is created, updated, or deleted
    """
    merchant = instance.merchant.user  # User instance

    # Recalculate everything fresh
    analytics, _ = MerchantAnalytics.objects.get_or_create(merchant=merchant)

    analytics.total_orders = merchant.orders.count()
    analytics.completed_orders = merchant.orders.filter(status='completed').count()
    analytics.total_revenue = sum(
        order.total_price for order in merchant.orders.filter(status='completed')
    )
    analytics.save()

    # Push live update via WebSocket
    broadcast_merchant_analytics(merchant)