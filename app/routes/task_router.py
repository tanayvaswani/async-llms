import logging
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from app.worker import redis, task_queue

logger = logging.getLogger(__name__)

task_router = APIRouter()


class PromptList(BaseModel):
    prompts: List[str]


@task_router.post("/tasks")
async def create_tasks(prompts_list: PromptList):
    task_ids = []
    try:
        for prompt in prompts_list.prompts:
            task_id = str(uuid.uuid4())
            redis.hset(
                f"task:{task_id}",
                mapping={
                    "status": "queued",
                    "progress": "0"
                }
            )
            await task_queue.put((task_id, prompt))
            task_ids.append(task_id)
        return {"task_ids": task_ids, "status": "queued"}
    except Exception as error:
        logger.error(f"Error while creating tasks: {error}")
        raise HTTPException(status_code=500, detail="Failed to create tasks.")


@task_router.get("/tasks")
async def create_tasks(task_ids: str):
    task_ids_list = task_ids.split(", ")
    results = {}
    try:
        for task_id in task_ids_list:
            task_data = redis.hgetall(f"task:{task_id}")
            results[task_id] = task_data if task_data else {"status": "Not found"}
        return results
    except Exception as error:
        logger.error(f"Error while retrieving tasks status: {error}")
        raise HTTPException(status_code=500, detail="Failed to retrieve tasks status.")
