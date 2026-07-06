from typing import List

from fastapi import APIRouter, HTTPException

from app import jobs_store
from app.models import VideoJob

router = APIRouter(tags=["jobs"])


@router.get(
    "/jobs/{job_id}",
    response_model=VideoJob,
    responses={404: {"description": "Job not found"}},
)
def get_job(job_id: str):
    job = jobs_store.get(job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    return job


@router.get("/jobs", response_model=List[VideoJob])
def list_jobs():
    return jobs_store.all()
