import asyncio
import functools
import os

from concurrent.futures import ThreadPoolExecutor
from redis import Redis


redis = Redis(
    host=os.getenv("REDIS_HOSTNAME"),
    port=os.getenv("REDIS_PORT"),
    db=os.getenv("REDIS_DB"),
    decode_responses=True,
    password=os.getenv("REDIS_PASSWORD"),
)

task_queue = asyncio.Queue()
thread_pool = ThreadPoolExecutor(max_workers=3)
NUM_WORKERS = 3


async def background_worker():
    while True:
        task_id, prompt = await task_queue.get()
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            thread_pool,
            functools.partial(process_task, task_id, prompt)
        )
        task_queue.task_done()


async def process_task():
    ...