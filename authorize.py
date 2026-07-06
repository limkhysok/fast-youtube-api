"""Run this once to grant the app access to your YouTube channel.

Opens a browser window for Google's OAuth consent screen and stores the
resulting token in token.json so the FastAPI server can use it without
further interaction.
"""

from app.youtube_auth import run_authorization_flow

if __name__ == "__main__":
    run_authorization_flow()
