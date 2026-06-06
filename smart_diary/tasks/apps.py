from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_fields='django.db.models.BigAutoField'
    name = 'tasks'

    def ready(self):
        from scheduler_config import setup_scheduler
        setup_scheduler()
