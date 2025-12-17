from django.db import models
from accounts.models import User
from merchant.models import MerchantHub
from mechanics.models import MechanicProfile, MechanicBooking
from delivery.models import DeliveryProfile
from order.models import Order

RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]

# -------------------------------
# 1. Merchant (Shop) Review
# -------------------------------
class MerchantReview(models.Model):
    merchant_hub = models.ForeignKey(
        MerchantHub,
        on_delete=models.CASCADE,
        related_name='merchant_reviews'
    )
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)

    product_quality = models.IntegerField(choices=RATING_CHOICES)
    customer_service = models.IntegerField(choices=RATING_CHOICES)
    delivery_speed = models.IntegerField(choices=RATING_CHOICES, null=True, blank=True)
    overall_rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'merchant_hub')

    def __str__(self):
        return f"{self.customer} → {self.merchant_hub} ({self.overall_rating}★)"


# -------------------------------
# 2. Mechanic Review
# -------------------------------
class MechanicReview(models.Model):
    mechanic = models.ForeignKey(MechanicProfile, on_delete=models.CASCADE, related_name='reviews')
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    booking = models.OneToOneField(MechanicBooking, on_delete=models.CASCADE, related_name='review')

    punctuality = models.IntegerField(choices=RATING_CHOICES)
    skill_level = models.IntegerField(choices=RATING_CHOICES)
    behaviour = models.IntegerField(choices=RATING_CHOICES)
    value_for_money = models.IntegerField(choices=RATING_CHOICES)
    overall_rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    is_positive = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Determine positivity
        self.is_positive = self.overall_rating > 2
        super().save(*args, **kwargs)

        # Update mechanic stats
        mechanic = self.mechanic
        mechanic.total_jobs_completed += 1
        if self.is_positive:
            mechanic.total_positive_reviews += 1
        else:
            mechanic.total_negative_reviews += 1

        mechanic.avg_rating = (
            MechanicReview.objects
            .filter(mechanic=mechanic)
            .aggregate(models.Avg('overall_rating'))['overall_rating__avg'] or 0.0
        )
        mechanic.save()
        mechanic.update_ai_grade()


# -------------------------------
# 3. Delivery Review
# -------------------------------
class DeliveryReview(models.Model):
    delivery_person = models.ForeignKey(
        DeliveryProfile,
        on_delete=models.CASCADE,
        related_name='delivery_reviews'
    )
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)

    punctuality = models.IntegerField(choices=RATING_CHOICES)
    behaviour = models.IntegerField(choices=RATING_CHOICES)
    overall_rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    is_positive = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.is_positive = self.overall_rating > 2
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.customer} → {self.delivery_person} ({self.overall_rating}★)"