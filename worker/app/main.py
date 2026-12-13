from celery import Celery
import pkgutil
import tasks

import logging
import os

logger = logging.getLogger(__name__)

app = Celery(
    "worker",
    broker=os.environ.get("CELERY_BROKER_URL", "redis://redis:6379/0"),
    backend=os.environ.get("CELERY_BROKER_URL", "redis://redis:6379/0"),
    include=[f"tasks.{m.name}" for m in pkgutil.iter_modules(tasks.__path__)],
)

app.conf.worker_concurrency = 1