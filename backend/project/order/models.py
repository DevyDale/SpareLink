# order/models.py — FINAL GLOBAL MULTI-PRODUCT ORDER SYSTEM (2025 NIGERIA READY)
from django.db import models
from django.contrib.gis.db import models as gis_models
from accounts.models import User
from merchant.models import MerchantHub
from products.models import Product


class OrderItem(models.Model):
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price_at_purchase = models.DecimalField(max_digits=12, decimal_places=2)  # Locked price

    def subtotal(self):
        return self.price_at_purchase * self.quantity

    def __str__(self):
        return f"{self.quantity} × {self.product.name}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'New Order'),
        ('preparing', 'Being Prepared'),
        ('ready_for_delivery', 'Ready – With Rider'),
        ('ready_for_pickup', 'Ready for Customer Pickup'),
        ('out_for_delivery', 'On The Way'),
        ('delivered', 'Delivered'),
        ('collected', 'Collected by Customer'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('online_transfer', 'Paid Online or Transfer to Shop'),
        ('cod', 'Cash on Delivery'),
        ('pickup', 'I Will Pick Up Myself'),
    ]

    # Relations
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='my_orders')
    merchant_hub = models.ForeignKey(MerchantHub, on_delete=models.CASCADE, related_name='orders')

    prepared_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='prepared_orders'
    )
    delivery_rider = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='delivery_orders'
    )

    # Delivery Info
    delivery_name = models.CharField(max_length=100)
    delivery_phone = models.CharField(max_length=20)
    delivery_address = models.TextField()
    delivery_location = gis_models.PointField(srid=4326)
    delivery_notes = models.TextField(blank=True, null=True)

    # Money
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)

    payment_method = models.CharField(max_length=30, choices=PAYMENT_METHOD_CHOICES)
    payment_confirmed = models.BooleanField(default=False)
    payment_confirmed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='confirmed_payments')
    payment_confirmed_at = models.DateTimeField(null=True, blank=True)

    # Cash on Delivery
    rider_cash_collected = models.BooleanField(default=False)
    rider_cash_proof_photo = models.URLField(blank=True, null=True)
    amount_collected_by_rider = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)

    # Rider Payout
    delivery_fee_paid_to_rider = models.BooleanField(default=False)
    delivery_fee_paid_at = models.DateTimeField(null=True, blank=True)
    delivery_fee_paid_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='paid_delivery_fees')

    # Status
    payment_completed = models.BooleanField(default=False)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        permissions = [
            ("can_confirm_payment", "Can confirm customer has paid"),
            ("can_mark_rider_paid", "Can mark delivery fee paid to rider"),
        ]

    def __str__(self):
        return f"Order #{self.id} • ₦{self.total_amount:,} • {self.get_payment_method_display()}"

    def save(self, *args, **kwargs):
        # Recalculate subtotal
        subtotal = sum(item.subtotal() for item in self.items.all()) if self.items.exists() else 0.0

        # Apply delivery fee logic
        if self.payment_method == 'pickup':
            self.delivery_fee = 0.00
            self.delivery_rider = None
            self.total_amount = subtotal
        else:
            self.total_amount = subtotal + self.delivery_fee

        # Auto payment completion
        if self.payment_method == 'cod':
            self.payment_completed = self.rider_cash_collected and self.amount_collected_by_rider >= self.total_amount
        else:
            self.payment_completed = bool(self.payment_confirmed)

        # Auto status update
        if self.payment_method == 'pickup' and self.payment_confirmed:
            self.status = 'ready_for_pickup'

        super().save(*args, **kwargs)

    def get_progress_percentage(self):
        steps = {
            'pickup': ['pending', 'preparing', 'ready_for_pickup', 'collected', 'completed'],
            'cod': ['pending', 'preparing', 'ready_for_delivery', 'out_for_delivery', 'delivered', 'completed'],
            'online_transfer': ['pending', 'preparing', 'ready_for_delivery', 'out_for_delivery', 'delivered', 'completed'],
        }.get(self.payment_method, ['pending', 'completed'])
        try:
            return (steps.index(self.status) + 1) * (100 // len(steps))
        except ValueError:
            return 0


class OrderTimeline(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='timeline')
    action = models.CharField(max_length=150)
    done_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    photo_proof = models.URLField(blank=True, null=True)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.action} — {self.created_at.strftime('%b %d, %H:%M')}"


class ChatRoom(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='chat_room')
    name = models.CharField(max_length=100, default="Order Support Chat")
    participants = models.ManyToManyField(User, related_name='active_order_chats')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat for Order #{self.order.id}"