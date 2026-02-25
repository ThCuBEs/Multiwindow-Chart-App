import asyncio

from celery import shared_task

from .celery.celery_chartDataView import celery_chartDataView

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

@shared_task(bind=True) #, max_retries=0, default_retry_delay=10)
def celery_chartDataView_task(self, params):
    print('celery starts')
    task_id = self.request.id
    print(f'task_id: {task_id}')
    try:
        loop.run_until_complete(celery_chartDataView(params, task_id))
    except Exception as e:
        print(f'Celery chartDataView failed: {e}')
        # raise self.retry(e=e)