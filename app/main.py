import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import config, jobs_store
from app.routers import activities, channel, comments, jobs, videos


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(config.UPLOAD_DIR, exist_ok=True)
    jobs_store.load()
    yield


app = FastAPI(title="YouTube Auto Uploader", lifespan=lifespan)

app.include_router(channel.router)
app.include_router(videos.router)
app.include_router(comments.router)
app.include_router(activities.router)
app.include_router(jobs.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
