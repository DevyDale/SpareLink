# products/tasks.py
from celery import shared_task
from products.models import Product
from django.utils import timezone

@shared_task
def cleanup_expired_products():
    now = timezone.now()
    expired_products = Product.objects.filter(expiry_date__lte=now)
    count = expired_products.count()
    expired_products.delete()
    return f"Deleted {count} expired products"