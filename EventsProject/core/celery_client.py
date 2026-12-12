import os

from celery import Celery

REDIS_URL = os.environ.get("CELERY_BROKER_URL", "redis://redis:6379/0")

celery_client = Celery(broker=REDIS_URL, backend=REDIS_URL)