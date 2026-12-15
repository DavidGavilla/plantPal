from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Shared code used by every other app (mixins, permissions...). Has no models."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
