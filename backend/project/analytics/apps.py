# analytics/apps.py
from django.apps import AppConfig


class AnalyticsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'analytics'

    def ready(self):
        # This runs once when Django starts
        import analytics.signals  # noqa: F401
        # ← This safely imports the signals below without crashing