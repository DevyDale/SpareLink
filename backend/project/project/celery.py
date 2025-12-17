import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')

app = Celery('carsphere')

# Load settings from Django settings.py with "CELERY_" prefix
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks in all installed apps
app.autodiscover_tasks()

# ===========================
# Scheduled Tasks (Celery Beat) - CARSPHERE
# ===========================
app.conf.beat_schedule = {
    # Monitor reputation daily at 2 AM
    'monitor-all-reputations-daily': {
        'task': 'ai_verification.tasks.batch_reputation_monitoring',
        'schedule': crontab(hour=2, minute=0),
    },
    
    # Send weekly analytics to merchants every Monday at 9 AM
    'send-weekly-analytics': {
        'task': 'analytics.tasks.send_weekly_reports',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),
    },
}

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')