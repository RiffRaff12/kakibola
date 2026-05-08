from pathlib import Path

import requests
from dotenv import set_key


def refresh(token: str, app_id: str, app_secret: str, env_path: Path) -> str:
    response = requests.get(
        "https://graph.facebook.com/oauth/access_token",
        params={
            "grant_type": "fb_exchange_token",
            "client_id": app_id,
            "client_secret": app_secret,
            "fb_exchange_token": token,
        },
    )
    response.raise_for_status()
    new_token = response.json()["access_token"]
    set_key(str(env_path), "META_ACCESS_TOKEN", new_token)
    return new_token
