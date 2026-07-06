# YouTube Auto Uploader (FastAPI + YouTube Data API v3)

A small FastAPI service that uploads videos to a YouTube channel via the
YouTube Data API v3. Uploads are accepted over HTTP, saved to disk, then
processed in the background so the request returns immediately with a job
id you can poll for status.

## 1. Google Cloud setup (one-time)

1. Go to the [Google Cloud Console](https://console.cloud.google.com/) and create a project (or pick an existing one).
2. Enable the **YouTube Data API v3**: APIs & Services → Library → search "YouTube Data API v3" → Enable.
3. Configure the **OAuth consent screen**: APIs & Services → OAuth consent screen.
   - User type: External.
   - Add the scopes `.../auth/youtube.upload`, `.../auth/youtube`, and `.../auth/youtube.force-ssl` (the last one is required for comments, replies, and ratings).
   - Under **Test users**, add the Google account of the YouTube channel you'll upload to. (Without going through Google's verification process, only test users can authorize the app — that's fine for personal automation.)
4. Create credentials: APIs & Services → Credentials → Create Credentials → OAuth client ID.
   - Application type: **Desktop app**.
   - Download the JSON file, rename it to `client_secret.json`, and place it in this project's root directory.

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

## 3. Authorize once

Run the one-time interactive authorization. This opens a browser window,
you log in and consent, and a `token.json` is saved locally so the API
server never needs a browser again (it refreshes the token automatically).

```bash
python authorize.py
```

## 4. Run the server

```bash
uvicorn app.main:app --reload
```

Docs available at `http://127.0.0.1:8000/docs`.

## 5. Upload a video

```bash
curl -X POST http://127.0.0.1:8000/videos \
  -F "file=@/path/to/video.mp4" \
  -F "title=My automated upload" \
  -F "description=Posted via API" \
  -F "tags=demo,api,automation" \
  -F "category_id=22" \
  -F "privacy_status=private"
```

Response:

```json
{
  "job_id": "b6b0...",
  "status": "queued",
  "title": "My automated upload",
  "video_id": null,
  "video_url": null,
  "error": null,
  "created_at": "...",
  "updated_at": "..."
}
```

Poll the job:

```bash
curl http://127.0.0.1:8000/jobs/b6b0...
```

List all jobs:

```bash
curl http://127.0.0.1:8000/jobs
```

## Scheduled publishing

Pass `publish_at` as an ISO 8601 datetime and set `privacy_status=private`
(required by the API — YouTube keeps the video private until the scheduled
time, then makes it public itself):

```bash
curl -X POST http://127.0.0.1:8000/videos \
  -F "file=@/path/to/video.mp4" \
  -F "title=Scheduled upload" \
  -F "privacy_status=private" \
  -F "publish_at=2026-07-10T15:00:00Z"
```

## Thumbnails

Optionally attach a custom thumbnail:

```bash
curl -X POST http://127.0.0.1:8000/videos \
  -F "file=@/path/to/video.mp4" \
  -F "title=With thumbnail" \
  -F "thumbnail=@/path/to/thumb.jpg"
```

## Other endpoints

|Method|Path|Purpose|
|---|---|---|
|GET|`/channel`|Authenticated channel details/stats|
|GET|`/videos/{video_id}`|Processing status + view/like/comment counts|
|POST|`/videos/{video_id}/rate`|Like/dislike/clear rating — body `{"rating": "like"}`|
|POST|`/videos/{video_id}/comments`|Post a top-level comment — body `{"text": "..."}`|
|GET|`/videos/{video_id}/comments`|List comment threads on a video|
|POST|`/comments/{comment_id}/replies`|Reply to a comment — body `{"text": "..."}`|
|GET|`/activities`|Recent channel activity (uploads, etc.)|

## Notes on quota

The YouTube Data API has a default quota of 10,000 units/day, and a single
video upload (`videos.insert`) costs 1,600 units — so roughly 6 uploads/day
per project by default. Request a quota increase in Google Cloud Console if
you need more.

## Project layout

```text
app/
├── main.py               # FastAPI() instance, lifespan, router registration, /health
├── config.py             # centralized file paths (uploads/, token.json, jobs.json)
├── models.py             # Pydantic models
├── errors.py             # shared HttpError -> HTTPException helper
├── youtube_auth.py       # credential loading/refresh + one-time auth flow
├── youtube_service.py    # builds the authenticated YouTube API client
├── jobs_store.py         # JSON-backed job queue/status tracker
└── routers/
    ├── channel.py        # GET /channel
    ├── videos.py         # POST /videos, GET /videos/{id}, POST /videos/{id}/rate
    ├── comments.py       # comment threads + replies
    ├── activities.py     # GET /activities
    └── jobs.py           # GET /jobs, GET /jobs/{id}
authorize.py              # CLI script to run once for initial OAuth consent
```
