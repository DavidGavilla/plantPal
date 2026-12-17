from django.apps import AppConfig


class WorkspaceConfig(AppConfig):
    """Workspaces and their members: who can access which plants, fields and devices."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'workspace'
