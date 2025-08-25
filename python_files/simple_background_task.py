import time

from fastapi import FastAPI, BackgroundTasks


app = FastAPI()


def call_background_task(message):
    time.sleep(3)
    print('Background task called)')
    print(message)


@app.get('/')
async def hello_world(message: str, background_task: BackgroundTasks):
    background_task.add_task(call_background_task, message)
    return {'message': 'Hello world! From "/"'}
