import os
import shutil
import uuid
from datetime import datetime, timezone
from typing import Annotated, List, Optional

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

from app import config, jobs_store
from app.errors import raise_for_http_error
from app.models import JobStatus, PrivacyStatus, RateRequest, VideoJob, VideoStatusInfo
from app.youtube_service import get_youtube_client

router = APIRouter(tags=["videos"])


@router.post(
    "/videos",
    response_model=VideoJob,
    status_code=202,
    responses={400: {"description": "publish_at was set without privacy_status='private'"}},
)
def create_video(
    background_tasks: BackgroundTasks,
    file: Annotated[UploadFile, File()],
    title: Annotated[str, Form()],
    description: Annotated[str, Form()] = "",
    tags: Annotated[str, Form()] = "",
    category_id: Annotated[str, Form()] = "22",
    privacy_status: Annotated[PrivacyStatus, Form()] = PrivacyStatus.private,
    publish_at: Annotated[Optional[datetime], Form()] = None,
    thumbnail: Annotated[Optional[UploadFile], File()] = None,
):
    # Defined as a sync `def` (not async) so FastAPI runs it in a worker thread —
    # the blocking file writes below would otherwise stall the event loop.
    if publish_at is not None and privacy_status != PrivacyStatus.private:
        raise HTTPException(
            400,
            "publish_at requires privacy_status='private' — YouTube only schedules "
            "releases for private videos and flips them to public itself.",
        )

    job_id = str(uuid.uuid4())

    video_path = os.path.join(config.UPLOAD_DIR, f"{job_id}_{file.filename}")
    with open(video_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    thumb_path = None
    if thumbnail is not None:
        thumb_path = os.path.join(config.UPLOAD_DIR, f"{job_id}_thumb_{thumbnail.filename}")
        with open(thumb_path, "wb") as f:
            shutil.copyfileobj(thumbnail.file, f)

    now = datetime.now(timezone.utc)
    job = VideoJob(job_id=job_id, status=JobStatus.queued, title=title, created_at=now, updated_at=now)
    jobs_store.save(job)

    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    background_tasks.add_task(
        process_upload,
        job_id,
        video_path,
        thumb_path,
        title,
        description,
        tag_list,
        category_id,
        privacy_status,
        publish_at,
    )

    return job


def process_upload(
    job_id: str,
    video_path: str,
    thumb_path: Optional[str],
    title: str,
    description: str,
    tags: List[str],
    category_id: str,
    privacy_status: PrivacyStatus,
    publish_at: Optional[datetime],
) -> None:
    jobs_store.update(job_id, status=JobStatus.uploading)
    try:
        youtube = get_youtube_client()

        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": category_id,
            },
            "status": {
                "privacyStatus": privacy_status.value,
                "selfDeclaredMadeForKids": False,
            },
        }
        if publish_at is not None:
            body["status"]["publishAt"] = (
                publish_at.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
            )

        media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/*")
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

        response = None
        while response is None:
            _, response = request.next_chunk()
        video_id = response["id"]

        if thumb_path:
            youtube.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(thumb_path)).execute()

        jobs_store.update(
            job_id,
            status=JobStatus.completed,
            video_id=video_id,
            video_url=f"https://youtu.be/{video_id}",
        )
    except HttpError as e:
        jobs_store.update(job_id, status=JobStatus.failed, error=str(e))
    except Exception as e:
        jobs_store.update(job_id, status=JobStatus.failed, error=str(e))
    finally:
        for path in (video_path, thumb_path):
            if path and os.path.exists(path):
                os.remove(path)


@router.get(
    "/videos/{video_id}",
    response_model=VideoStatusInfo,
    responses={404: {"description": "Video not found"}},
)
def get_video_status(video_id: str):
    youtube = get_youtube_client()
    resp = youtube.videos().list(part="snippet,status,statistics", id=video_id).execute()
    items = resp.get("items", [])
    if not items:
        raise HTTPException(404, "Video not found")

    video = items[0]
    snippet = video["snippet"]
    status = video["status"]
    stats = video.get("statistics", {})

    return VideoStatusInfo(
        video_id=video["id"],
        title=snippet["title"],
        privacy_status=status["privacyStatus"],
        upload_status=status["uploadStatus"],
        view_count=int(stats["viewCount"]) if "viewCount" in stats else None,
        like_count=int(stats["likeCount"]) if "likeCount" in stats else None,
        comment_count=int(stats["commentCount"]) if "commentCount" in stats else None,
    )


@router.post("/videos/{video_id}/rate")
def rate_video(video_id: str, body: RateRequest):
    youtube = get_youtube_client()
    try:
        youtube.videos().rate(id=video_id, rating=body.rating.value).execute()
    except HttpError as e:
        raise_for_http_error(e)
    return {"video_id": video_id, "rating": body.rating.value}
