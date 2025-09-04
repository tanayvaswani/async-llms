import asyncio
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
