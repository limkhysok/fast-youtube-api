import os

# Project root (one level up from the app/ package), so these paths resolve
# the same regardless of the working directory uvicorn is launched from.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CLIENT_SECRET_FILE = os.getenv("YT_CLIENT_SECRET_FILE", os.path.join(BASE_DIR, "client_secret.json"))
TOKEN_FILE = os.getenv("YT_TOKEN_FILE", os.path.join(BASE_DIR, "token.json"))
JOBS_FILE = os.getenv("YT_JOBS_FILE", os.path.join(BASE_DIR, "jobs.json"))
UPLOAD_DIR = os.getenv("YT_UPLOAD_DIR", os.path.join(BASE_DIR, "uploads"))
