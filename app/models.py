from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class PrivacyStatus(str, Enum):
    public = "public"
    unlisted = "unlisted"
    private = "private"


class JobStatus(str, Enum):
    queued = "queued"
    uploading = "uploading"
    completed = "completed"
    failed = "failed"


class ChannelInfo(BaseModel):
    channel_id: str
    title: str
    description: str
    subscriber_count: Optional[int] = None
    view_count: Optional[int] = None
    video_count: Optional[int] = None
    thumbnail_url: Optional[str] = None


class VideoJob(BaseModel):
    job_id: str
    status: JobStatus
    title: str
    video_id: Optional[str] = None
    video_url: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class VideoRating(str, Enum):
    like = "like"
    dislike = "dislike"
    none = "none"


class RateRequest(BaseModel):
    rating: VideoRating


class CommentRequest(BaseModel):
    text: str


class VideoStatusInfo(BaseModel):
    video_id: str
    title: str
    privacy_status: str
    upload_status: str
    view_count: Optional[int] = None
    like_count: Optional[int] = None
    comment_count: Optional[int] = None


class CommentInfo(BaseModel):
    comment_id: str
    author: str
    text: str
    like_count: int
    published_at: datetime


class ActivityInfo(BaseModel):
    activity_id: str
    type: str
    title: str
    published_at: datetime
