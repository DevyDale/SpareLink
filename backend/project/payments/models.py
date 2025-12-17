from django.db import models
from accounts.models import User
from order.models import Order  # ✅ Correct import

class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    provider = models.CharField(max_length=100)  # e.g., 'Stripe', 'PayPal', 'Flutterwave'
    provider_payment_id = models.CharField(max_length=255, blank=True, null=True)  # Payment gateway ID
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=50, default='pending')  # pending, completed, failed
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.id} for Order {self.order.id} - {self.status}"