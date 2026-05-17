import os

import requests

YOUTUBE_API_URL = "https://www.googleapis.com/youtube/v3/channels"


def _fetch_by_handle(api_key: str, username: str):
    handle = username if username.startswith("@") else f"@{username}"
    response = requests.get(
        YOUTUBE_API_URL,
        params={"part": "statistics", "forHandle": handle, "key": api_key},
        timeout=15,
    )
    response.raise_for_status()
    items = response.json().get("items", [])
    return items[0] if items else None


def _fetch_by_channel_id(api_key: str, channel_id: str):
    response = requests.get(
        YOUTUBE_API_URL,
        params={"part": "statistics", "id": channel_id, "key": api_key},
        timeout=15,
    )
    response.raise_for_status()
    items = response.json().get("items", [])
    return items[0] if items else None


def fetch_account_metrics(account):
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise RuntimeError("YOUTUBE_API_KEY is not configured")

    payload = _fetch_by_handle(api_key, account.username)
    if not payload:
        payload = _fetch_by_channel_id(api_key, account.external_id)

    if not payload:
        raise RuntimeError(f"YouTube channel not found for {account.username}")

    stats = payload.get("statistics", {})

    return {
        "followers_count": int(stats.get("subscriberCount", 0)),
        "total_views": int(stats.get("viewCount", 0)),
        "posts_count": int(stats.get("videoCount", 0)),
        # YouTube channel stats do not expose total likes/comments/shares/saves directly.
        "total_likes": None,
        "total_comments": None,
        "total_shares": None,
        "total_saves": 0,
    }