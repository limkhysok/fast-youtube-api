import json
import os
import threading
from datetime import datetime, timezone
from typing import List, Optional

from app import config
from app.models import VideoJob

_lock = threading.Lock()
_jobs: dict[str, VideoJob] = {}


def load() -> None:
    if not os.path.exists(config.JOBS_FILE):
        return
    with _lock:
        with open(config.JOBS_FILE, "r") as f:
            raw = json.load(f)
        for job_id, data in raw.items():
            _jobs[job_id] = VideoJob(**data)


def _persist() -> None:
    with open(config.JOBS_FILE, "w") as f:
        json.dump(
            {job_id: json.loads(job.model_dump_json()) for job_id, job in _jobs.items()},
            f,
            indent=2,
        )


def save(job: VideoJob) -> None:
    with _lock:
        _jobs[job.job_id] = job
        _persist()


def update(job_id: str, **fields) -> Optional[VideoJob]:
    with _lock:
        job = _jobs.get(job_id)
        if job is None:
            return None
        updated = job.model_copy(update={**fields, "updated_at": datetime.now(timezone.utc)})
        _jobs[job_id] = updated
        _persist()
        return updated


def get(job_id: str) -> Optional[VideoJob]:
    return _jobs.get(job_id)


def all() -> List[VideoJob]:
    return sorted(_jobs.values(), key=lambda j: j.created_at, reverse=True)
