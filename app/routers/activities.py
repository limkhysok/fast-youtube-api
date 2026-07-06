from typing import List

from fastapi import APIRouter

from app.models import ActivityInfo
from app.youtube_service import get_youtube_client

router = APIRouter(tags=["activities"])


@router.get("/activities", response_model=List[ActivityInfo])
def list_activities(max_results: int = 20):
    youtube = get_youtube_client()
    resp = youtube.activities().list(part="snippet", mine=True, maxResults=max_results).execute()
    return [
        ActivityInfo(
            activity_id=item["id"],
            type=item["snippet"]["type"],
            title=item["snippet"]["title"],
            published_at=item["snippet"]["publishedAt"],
        )
        for item in resp.get("items", [])
    ]
