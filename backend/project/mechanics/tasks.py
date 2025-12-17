# mechanics/tasks.py — AI GRADING + CLEANUP
from celery import shared_task
from django.contrib.gis.db import models
from django.db.models import Avg, Count
from .models import MechanicProfile


@shared_task
def update_all_mechanic_grades():
    """Runs every night — updates AI recommendation grade for all mechanics"""
    print("Starting nightly AI mechanic grading...")

    for profile in MechanicProfile.objects.select_related('user').all():
        # Recalculate stats from reviews
        reviews = profile.reviews.aggregate(
            avg_rating=Avg('overall_rating'),
            positive=Count('id', filter=models.Q(overall_rating__gte=4)),
            negative=Count('id', filter=models.Q(overall_rating__lte=2)),
        )

        avg_rating = reviews['avg_rating'] or 0.0
        positive = reviews['positive'] or 0
        negative = reviews['negative'] or 0
        total_reviews = positive + negative if (positive + negative) > 0 else 1
        positive_ratio = (positive / total_reviews) * 100

        # Update stats
        profile.avg_rating = round(avg_rating, 2)
        profile.total_jobs_completed = profile.reviews.count()
        profile.total_positive_reviews = positive
        profile.total_negative_reviews = negative

        # AI GRADING LOGIC (This is your "brain")
        if (avg_rating >= 4.7 and 
            positive_ratio >= 92 and 
            profile.total_jobs_completed >= 50):
            profile.ai_grade = 'highly_recommended'
        elif (avg_rating >= 4.3 and positive_ratio >= 75):
            profile.ai_grade = 'recommended'
        elif positive_ratio <= 40:
            profile.ai_grade = 'not_recommended'
        else:
            profile.ai_grade = 'neutral'

        profile.save()

    print("AI grading completed.")


@shared_task
def cleanup_old_locations():
    """Remove mechanics stuck with old GPS (inactive > 30 mins)"""
    from datetime import timedelta
    from django.utils import timezone

    threshold = timezone.now() - timedelta(minutes=30)
    MechanicProfile.objects.filter(
        last_location_update__lt=threshold,
        status='on_duty'
    ).update(status='off_duty')