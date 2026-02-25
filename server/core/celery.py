import os
import asyncio
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('core')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

asyncio.set_event_loop_policy(asyncio.DefaultEventLoopPolicy())

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request}')