from googleapiclient.discovery import build

from app.youtube_auth import get_credentials


def get_youtube_client():
    creds = get_credentials()
    return build("youtube", "v3", credentials=creds, cache_discovery=False)
