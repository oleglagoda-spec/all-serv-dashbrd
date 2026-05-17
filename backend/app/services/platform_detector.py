import re
from urllib.parse import urlparse


class PlatformDetectorError(ValueError):
    pass


YOUTUBE_DOMAINS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
TIKTOK_DOMAINS = {"tiktok.com", "www.tiktok.com", "m.tiktok.com"}
INSTAGRAM_DOMAINS = {"instagram.com", "www.instagram.com", "m.instagram.com"}


def _normalize_url(url: str):
    raw = (url or "").strip()
    if not raw:
        raise PlatformDetectorError("Empty URL")

    if not re.match(r"^https?://", raw, re.IGNORECASE):
        raw = f"https://{raw}"

    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise PlatformDetectorError("Invalid URL")

    return raw, parsed


def _detect_youtube(path_parts: list[str], clean_url: str, host: str):
    if not path_parts:
        raise PlatformDetectorError("Unsupported YouTube URL format")

    if host == "youtu.be":
        short_id = path_parts[0]
        return {
            "platform": "youtube",
            "username": short_id,
            "external_id": short_id,
            "profile_url": clean_url,
            "display_name": f"@{short_id}",
        }

    first = path_parts[0]
    if first.startswith("@") and len(first) > 1:
        username = first[1:]
        return {
            "platform": "youtube",
            "username": username,
            "external_id": username,
            "profile_url": clean_url,
            "display_name": first,
        }

    if first == "channel" and len(path_parts) > 1:
        channel_id = path_parts[1]
        return {
            "platform": "youtube",
            "username": channel_id,
            "external_id": channel_id,
            "profile_url": clean_url,
            "display_name": f"channel/{channel_id}",
        }

    if first in {"c", "user"} and len(path_parts) > 1:
        username = path_parts[1]
        return {
            "platform": "youtube",
            "username": username,
            "external_id": username,
            "profile_url": clean_url,
            "display_name": f"@{username}",
        }

    raise PlatformDetectorError("Unsupported YouTube URL format")


def _detect_tiktok(path_parts: list[str], clean_url: str):
    if path_parts and path_parts[0].startswith("@") and len(path_parts[0]) > 1:
        username = path_parts[0][1:]
        return {
            "platform": "tiktok",
            "username": username,
            "external_id": username,
            "profile_url": clean_url,
            "display_name": f"@{username}",
        }
    raise PlatformDetectorError("Unsupported TikTok URL format")


def _detect_instagram(path_parts: list[str], clean_url: str):
    if path_parts and path_parts[0] and not path_parts[0].startswith("@"):
        username = path_parts[0]
        return {
            "platform": "instagram",
            "username": username,
            "external_id": username,
            "profile_url": clean_url,
            "display_name": f"@{username}",
        }
    raise PlatformDetectorError("Unsupported Instagram URL format")


def detect_platform_data(url: str):
    clean_url, parsed = _normalize_url(url)
    host = parsed.netloc.lower().split(":")[0]
    path_parts = [segment for segment in parsed.path.split("/") if segment]

    if host in YOUTUBE_DOMAINS:
        return _detect_youtube(path_parts, clean_url, host)
    if host in TIKTOK_DOMAINS:
        return _detect_tiktok(path_parts, clean_url)
    if host in INSTAGRAM_DOMAINS:
        return _detect_instagram(path_parts, clean_url)

    raise PlatformDetectorError("Unsupported platform")
