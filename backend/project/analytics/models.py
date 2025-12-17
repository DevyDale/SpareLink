from django.db import models

# analytics/models.py  ← FIXED VERSION
from django.db import models
from accounts.models import User

# CORRECT IMPORTS — import from OTHER apps, not from self
from merchant.models import MerchantHub
from order.models import Order
from mechanics.models import MechanicProfile
from delivery.models import DeliveryProfile

class MerchantAnalytics(models.Model):
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    total_orders = models.IntegerField(default=0)
    completed_orders = models.IntegerField(default=0)
    pending_orders = models.IntegerField(default=0)
    flagged_mechanics = models.IntegerField(default=0)
    flagged_delivery = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    merchant_hub = models.OneToOneField(
        MerchantHub,
        on_delete=models.CASCADE,
        related_name='analytics'
    )

    def __str__(self):
        return f"Analytics for {self.merchant.username}"

class MechanicAnalytics(models.Model):
    mechanic = models.OneToOneField(MechanicProfile, on_delete=models.CASCADE, related_name='analytics')
    total_jobs = models.IntegerField(default=0)
    completed_jobs = models.IntegerField(default=0)
    avg_rating = models.FloatField(default=0.0)
    flagged_count = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Analytics for {self.mechanic.user.username}"

class DeliveryAnalytics(models.Model):
    delivery_person = models.OneToOneField(DeliveryProfile, on_delete=models.CASCADE, related_name='analytics')
    total_deliveries = models.IntegerField(default=0)
    completed_deliveries = models.IntegerField(default=0)
    avg_rating = models.FloatField(default=0.0)
    flagged_count = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Analytics for {self.delivery_person.user.username}"