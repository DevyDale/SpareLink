# mechanics/apps.py
from django.apps import AppConfig

class MechanicsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mechanics'

    def ready(self):
        import mechanics.tasks  # noqa: F401 — This registers Celery tasks