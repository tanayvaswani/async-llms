from fastapi import FastAPI

from app.routes import task_router

app = FastAPI()


@app.get("/health")
def check_health():
    return {"status": "healthy"}


app.include_router(task_router)
