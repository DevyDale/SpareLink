# ai_verification/apps.py
from django.apps import AppConfig


class AiVerificationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ai_verification'
    verbose_name = 'AI Verification & Monitoring'
    
    def ready(self):
        import ai_verification.signals
