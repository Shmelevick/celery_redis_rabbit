import uvicorn

from fastapi import FastAPI
from celery import Celery
from one_separated_tasks import call_background_task


app = FastAPI()

celery = Celery(
    __name__,
    broker='redis://127.0.0.1:6379/0',
    backend='redis://127.0.0.1:6379/1',
    broker_connection_retry_on_startup=True
)


@app.get('/')
async def hello_world(message: str):
    call_background_task.delay(message)
    return {'message': "Yo!"}


if __name__ == '__main__':
    uvicorn.run('one_separated_main:app', reload=1)