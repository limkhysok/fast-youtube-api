from fastapi import APIRouter, HTTPException

from app.models import ChannelInfo
from app.youtube_service import get_youtube_client

router = APIRouter(tags=["channel"])


@router.get(
    "/channel",
    response_model=ChannelInfo,
    responses={404: {"description": "No channel found for the authorized account"}},
)
def get_channel():
    youtube = get_youtube_client()
    resp = youtube.channels().list(part="snippet,statistics", mine=True).execute()
    items = resp.get("items", [])
    if not items:
        raise HTTPException(404, "No channel found for the authorized account")

    channel = items[0]
    snippet = channel["snippet"]
    stats = channel.get("statistics", {})

    return ChannelInfo(
        channel_id=channel["id"],
        title=snippet["title"],
        description=snippet.get("description", ""),
        subscriber_count=int(stats["subscriberCount"]) if "subscriberCount" in stats else None,
        view_count=int(stats["viewCount"]) if "viewCount" in stats else None,
        video_count=int(stats["videoCount"]) if "videoCount" in stats else None,
        thumbnail_url=snippet.get("thumbnails", {}).get("default", {}).get("url"),
    )
