import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from app import config

# youtube.upload alone is not enough to set thumbnails/read channel data reliably,
# and comments/ratings (commentThreads, comments, videos.rate) need force-ssl specifically
# even though "youtube" covers most other write operations.
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]

CLIENT_SECRET_FILE = config.CLIENT_SECRET_FILE
TOKEN_FILE = config.TOKEN_FILE


def get_credentials() -> Credentials:
    """Load stored credentials and refresh them if expired.

    Requires token.json to already exist (created by running authorize.py once).
    """
    if not os.path.exists(TOKEN_FILE):
        raise RuntimeError(
            f"No {TOKEN_FILE} found. Run `python authorize.py` once to authenticate."
        )

    creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(TOKEN_FILE, "w") as f:
                f.write(creds.to_json())
        else:
            raise RuntimeError(
                f"Stored credentials in {TOKEN_FILE} are invalid and cannot be refreshed. "
                "Run `python authorize.py` again to re-authenticate."
            )

    return creds


def run_authorization_flow() -> None:
    """One-time interactive OAuth consent flow. Saves the resulting token to TOKEN_FILE."""
    if not os.path.exists(CLIENT_SECRET_FILE):
        raise RuntimeError(
            f"Missing {CLIENT_SECRET_FILE}. Download your OAuth client secret from "
            "Google Cloud Console and place it in the project root."
        )

    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
    creds = flow.run_local_server(port=0)

    with open(TOKEN_FILE, "w") as f:
        f.write(creds.to_json())

    print(f"Authorization successful. Credentials saved to {TOKEN_FILE}.")
