from typing import List

from fastapi import APIRouter
from googleapiclient.errors import HttpError

from app.errors import raise_for_http_error
from app.models import CommentInfo, CommentRequest
from app.youtube_service import get_youtube_client

router = APIRouter(tags=["comments"])


def _comment_info_from_thread(thread: dict) -> CommentInfo:
    snippet = thread["snippet"]["topLevelComment"]["snippet"]
    return CommentInfo(
        comment_id=thread["snippet"]["topLevelComment"]["id"],
        author=snippet.get("authorDisplayName", ""),
        text=snippet.get("textDisplay", ""),
        like_count=snippet.get("likeCount", 0),
        published_at=snippet["publishedAt"],
    )


@router.post("/videos/{video_id}/comments", response_model=CommentInfo, status_code=201)
def post_comment(video_id: str, body: CommentRequest):
    youtube = get_youtube_client()
    request_body = {
        "snippet": {
            "videoId": video_id,
            "topLevelComment": {"snippet": {"textOriginal": body.text}},
        }
    }
    try:
        resp = youtube.commentThreads().insert(part="snippet", body=request_body).execute()
    except HttpError as e:
        raise_for_http_error(e)
    return _comment_info_from_thread(resp)


@router.get("/videos/{video_id}/comments", response_model=List[CommentInfo])
def list_comments(video_id: str, max_results: int = 20):
    youtube = get_youtube_client()
    try:
        resp = (
            youtube.commentThreads()
            .list(part="snippet", videoId=video_id, maxResults=max_results, textFormat="plainText")
            .execute()
        )
    except HttpError as e:
        raise_for_http_error(e)
    return [_comment_info_from_thread(item) for item in resp.get("items", [])]


@router.post("/comments/{comment_id}/replies", response_model=CommentInfo, status_code=201)
def reply_to_comment(comment_id: str, body: CommentRequest):
    youtube = get_youtube_client()
    request_body = {"snippet": {"parentId": comment_id, "textOriginal": body.text}}
    try:
        resp = youtube.comments().insert(part="snippet", body=request_body).execute()
    except HttpError as e:
        raise_for_http_error(e)
    snippet = resp["snippet"]
    return CommentInfo(
        comment_id=resp["id"],
        author=snippet.get("authorDisplayName", ""),
        text=snippet.get("textDisplay", ""),
        like_count=snippet.get("likeCount", 0),
        published_at=snippet["publishedAt"],
    )
