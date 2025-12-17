# merchant/subscription_models.py - Merchant Subscription System
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class SubscriptionPlan(models.Model):
    """Subscription plans for merchants"""
    
    PLAN_TYPE_CHOICES = [
        ('free', 'Free Plan'),
        ('basic', 'Basic Plan'),
        ('professional', 'Professional Plan'),
        ('enterprise', 'Enterprise Plan'),
    ]
    
    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPE_CHOICES, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(
        max_length=20,
        choices=[('monthly', 'Monthly'), ('yearly', 'Yearly')],
        default='monthly'
    )
    
    # Limits & Features
    max_products = models.IntegerField(default=10, help_text="Maximum products allowed")
    max_staff = models.IntegerField(default=2, help_text="Maximum staff members")
    max_mechanics = models.IntegerField(default=1, help_text="Maximum mechanics")
    max_delivery_personnel = models.IntegerField(default=1, help_text="Maximum delivery personnel")
    
    # Features
    has_analytics = models.BooleanField(default=False)
    has_priority_support = models.BooleanField(default=False)
    has_advanced_ai = models.BooleanField(default=False)
    has_api_access = models.BooleanField(default=False)
    has_custom_branding = models.BooleanField(default=False)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['price']
    
    def __str__(self):
        return f"{self.name} - ${self.price}/{self.billing_cycle}"


class MerchantSubscription(models.Model):
    """Track merchant subscriptions"""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
        ('suspended', 'Suspended'),
        ('trial', 'Trial'),
    ]
    
    merchant = models.OneToOneField(
        'merchant.MerchantHub',
        on_delete=models.CASCADE,
        related_name='subscription'
    )
    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        related_name='subscriptions'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Billing
    started_at = models.DateTimeField(auto_now_add=True)
    current_period_start = models.DateTimeField(auto_now_add=True)
    current_period_end = models.DateTimeField()
    next_billing_date = models.DateTimeField(null=True, blank=True)
    
    # Payment
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True)
    last_payment_date = models.DateTimeField(null=True, blank=True)
    last_payment_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Trial
    is_trial = models.BooleanField(default=False)
    trial_end_date = models.DateTimeField(null=True, blank=True)
    
    # Auto-renewal
    auto_renew = models.BooleanField(default=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.merchant.business_name} - {self.plan.name} ({self.status})"
    
    def save(self, *args, **kwargs):
        # Set current period end if not set
        if not self.current_period_end:
            if self.plan.billing_cycle == 'monthly':
                self.current_period_end = timezone.now() + timedelta(days=30)
            else:
                self.current_period_end = timezone.now() + timedelta(days=365)
            
            self.next_billing_date = self.current_period_end
        
        super().save(*args, **kwargs)
    
    def is_expired(self) -> bool:
        """Check if subscription is expired"""
        return timezone.now() > self.current_period_end
    
    def days_until_expiry(self) -> int:
        """Calculate days until expiry"""
        delta = self.current_period_end - timezone.now()
        return max(0, delta.days)
    
    def cancel(self, reason: str = None):
        """Cancel subscription"""
        self.status = 'cancelled'
        self.cancelled_at = timezone.now()
        self.cancellation_reason = reason
        self.auto_renew = False
        self.save()
    
    def renew(self):
        """Renew subscription"""
        if self.plan.billing_cycle == 'monthly':
            self.current_period_end = timezone.now() + timedelta(days=30)
        else:
            self.current_period_end = timezone.now() + timedelta(days=365)
        
        self.next_billing_date = self.current_period_end
        self.status = 'active'
        self.last_payment_date = timezone.now()
        self.last_payment_amount = self.plan.price
        self.save()
    
    def check_limits(self) -> dict:
        """Check if merchant is within subscription limits"""
        from products.models import Product
        
        product_count = Product.objects.filter(merchant=self.merchant).count()
        staff_count = self.merchant.team_members.filter(
            role__in=['sales_rep', 'mechanic', 'delivery_rider']
        ).count()
        mechanic_count = self.merchant.team_members.filter(role='mechanic').count()
        delivery_count = self.merchant.team_members.filter(role='delivery_rider').count()
        
        return {
            'products': {
                'current': product_count,
                'limit': self.plan.max_products,
                'exceeded': product_count >= self.plan.max_products
            },
            'staff': {
                'current': staff_count,
                'limit': self.plan.max_staff,
                'exceeded': staff_count >= self.plan.max_staff
            },
            'mechanics': {
                'current': mechanic_count,
                'limit': self.plan.max_mechanics,
                'exceeded': mechanic_count >= self.plan.max_mechanics
            },
            'delivery': {
                'current': delivery_count,
                'limit': self.plan.max_delivery_personnel,
                'exceeded': delivery_count >= self.plan.max_delivery_personnel
            }
        }


class SubscriptionHistory(models.Model):
    """Track subscription changes"""
    
    subscription = models.ForeignKey(
        MerchantSubscription,
        on_delete=models.CASCADE,
        related_name='history'
    )
    action = models.CharField(max_length=50)  # 'created', 'upgraded', 'downgraded', 'cancelled', 'renewed'
    old_plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='old_subscriptions'
    )
    new_plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='new_subscriptions'
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Subscription histories'
    
    def __str__(self):
        return f"{self.subscription.merchant.business_name} - {self.action} - {self.created_at}"
