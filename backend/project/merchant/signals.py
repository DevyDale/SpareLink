# merchant/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from accounts.models import User
from .models import MerchantHub


@receiver(post_save, sender=User)
def create_merchant_hub(sender, instance, created, **kwargs):
    if not created:
        return

    if instance.role == 'merchant_admin':
        # Fixed: use .owned_hub instead of old .merchant_hub
        if not hasattr(instance, 'owned_hub'):
            MerchantHub.objects.create(
                owner=instance,
                company_name=f"{instance.get_full_name() or instance.username}'s Spare Parts Shop",
                address="Update your shop address",
                phone=instance.phone or "08012345678"
            )