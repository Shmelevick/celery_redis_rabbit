import time
from celery import shared_task


@shared_task()
def call_background_task(message):
    time.sleep(1)
    print(f"Background Task called!")
    print(message)
