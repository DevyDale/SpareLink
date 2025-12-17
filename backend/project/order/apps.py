from django.apps import AppConfig


# order/apps.py
class OrderConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'order'

    def ready(self):
        import order.signals  # noqa
