import time

from celery import Celery
from fastapi import FastAPI, BackgroundTasks


app = FastAPI()

celery = Celery(
    __name__,
    broker='redis://127.0.0.1:6379/0',
    backend='redis://127.0.0.1:6379/1', # разные базы
    broker_connection_retry_on_startup=True
)


@celery.task(name='first.task')
def call_background_task(message):
    time.sleep(3)
    print('Background task called)')
    print(message)


@app.get('/')
async def hello_world(message: str):
    call_background_task.delay(message)
    return {'message': 'Hello world! From "/"'}

