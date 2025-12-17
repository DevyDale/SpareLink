# analytics/tasks.py
from celery import shared_task
from analytics.models import MerchantAnalytics
from .models import Order

@shared_task
def update_merchant_analytics(merchant_id):
    from products.models import Merchant
    try:
        merchant = Merchant.objects.get(id=merchant_id)
        orders = Order.objects.filter(merchant=merchant, status='completed')
        total_revenue = sum([o.total_price for o in orders])
        completed_jobs = orders.count()

        analytics, _ = MerchantAnalytics.objects.get_or_create(merchant=merchant)
        analytics.total_revenue = total_revenue
        analytics.completed_jobs = completed_jobs
        analytics.save()
        return f"Analytics updated for merchant {merchant_id}"
    except Merchant.DoesNotExist:
        return f"Merchant {merchant_id} not found"