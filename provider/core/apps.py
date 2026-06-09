from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # import signals to register handlers
        try:
            from . import signals  # noqa
        except Exception as exc:
            print('core.apps: failed to import signals:', exc)
