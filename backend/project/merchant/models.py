from django.db import models
from django.utils import timezone
from accounts.models import User

class MerchantHub(models.Model):
    SUBSCRIPTION_PLANS = [
        ('free', 'Free Tier'),
        ('basic', 'Basic – ₦15,000/month'),
        ('pro', 'Pro – ₦45,000/month'),
        ('enterprise', 'Enterprise – ₦120,000/month'),
    ]

    owner = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='owned_hub'  # <--- changed from 'merchant_hub' to 'owned_hub'
    )
    company_name = models.CharField(max_length=255)
    logo = models.URLField(blank=True, null=True)
    address = models.TextField()
    phone = models.CharField(max_length=20)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    country = models.CharField(max_length=2, default='NG')  # 'NG', 'AU', 'KE', etc.
    currency = models.CharField(max_length=3, default='NGN')  # 'NGN', 'AUD', 'USD'
    tax_rate = models.DecimalField(max_digits=5, decimal_places=4, default=0.0000)  # 0.10 = 10% GST
    language = models.CharField(max_length=10, default='en')
    timezone = models.CharField(max_length=50, default='Africa/Lagos')

    # Subscription
    subscription_plan = models.CharField(max_length=20, choices=SUBSCRIPTION_PLANS, default='free')
    stripe_customer_id = models.CharField(max_length=100, blank=True, null=True)
    stripe_subscription_id = models.CharField(max_length=100, blank=True, null=True)
    trial_ends_at = models.DateTimeField(null=True, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)

    # Team Limits
    max_sales_reps = models.IntegerField(default=5)
    max_warehouse_staff = models.IntegerField(default=10)
    max_riders = models.IntegerField(default=8)
    max_mechanics = models.IntegerField(default=5)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name

    def save(self, *args, **kwargs):
        # Auto update limits based on plan
        if self.subscription_plan == 'basic':
            self.max_sales_reps = 15
            self.max_warehouse_staff = 30
            self.max_riders = 20
            self.max_mechanics = 25
        elif self.subscription_plan == 'pro':
            self.max_sales_reps = 50
            self.max_warehouse_staff = 100
            self.max_riders = 60
            self.max_mechanics = 100
        elif self.subscription_plan == 'enterprise':
            self.max_sales_reps = 200
            self.max_warehouse_staff = 500
            self.max_riders = 300
            self.max_mechanics = 500
        super().save(*args, **kwargs)