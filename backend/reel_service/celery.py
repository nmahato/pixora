import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "reel_service.settings")

app = Celery("reel_service")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
