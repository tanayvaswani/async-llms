import asyncio
import functools
import logging
import os

from concurrent.futures import ThreadPoolExecutor
from time import time
from openai import OpenAI
from redis import Redis


logger = logging.getLogger(__name__)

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


async def process_task(task_id: str, prompt: str):
    try:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        redis.hset(
            f"task:{task_id}",
            mapping={
                "status": "processing",
                "progress": "0",
            }
        )

        time.sleep(20)
        redis.hset(
            f"task:{task_id}",
            mapping={
                "progress": "25",
            }
        )

        response = client.completions.create(
            model="gpt-4o-mini",
            prompt=prompt,
            max_tokens=150,
            temperature=0.7,
        )

        time.sleep(30)
        redis.hset(
            f"task:{task_id}",
            mapping={
                "progress": "75",
            }
        )

        redis.hset(
            f"task:{task_id}",
            mapping={
                "status": "completed",
                "progress": "75",
                "result": response.choices[0].text,
            },
        )
    except Exception as error:
        logger.error(f"Error processing task: {error}")
