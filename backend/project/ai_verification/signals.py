# ai_verification/signals.py - Auto-create reputation scores
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import ReputationScore

User = get_user_model()


@receiver(post_save, sender=User)
def create_reputation_score(sender, instance, created, **kwargs):
    """Auto-create reputation score for mechanics and delivery personnel"""
    if created and instance.role in ['mechanic', 'delivery_rider']:
        ReputationScore.objects.get_or_create(user=instance)
