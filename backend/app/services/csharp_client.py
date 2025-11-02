from __future__ import annotations
import os
from typing import List, Optional, Dict

# Optional dependency; we keep fallbacks in callers
try:
    import requests  # type: ignore
except Exception:  # pragma: no cover
    requests = None  # type: ignore

_BASE_URL = os.environ.get("AICB_CSHARP_URL", "http://127.0.0.1:5055")
_DEFAULT_TIMEOUT = float(os.environ.get("AICB_CSHARP_TIMEOUT", "0.35"))


def suggest_hashtags(text: str, platform: str, is_short_form: bool) -> Optional[List[str]]:
    if requests is None:
        return None
    try:
        res = requests.post(
            f"{_BASE_URL}/api/hashtags/suggest",
            json={"text": text, "platform": platform, "isShortForm": is_short_form},
            timeout=_DEFAULT_TIMEOUT,
        )
        if res.ok:
            data = res.json()
            return list(data.get("hashtags") or [])
    except Exception:
        return None
    return None


def decide_boost(
    *,
    text: str,
    platform: str,
    is_short_form: bool,
    views: Optional[int] = None,
    likes: Optional[int] = None,
    comments: Optional[int] = None,
    avg_watch_sec: Optional[float] = None,
) -> Optional[Dict[str, float | bool]]:
    if requests is None:
        return None
    try:
        res = requests.post(
            f"{_BASE_URL}/api/boost/decide",
            json={
                "text": text,
                "platform": platform,
                "isShortForm": is_short_form,
                "views": views,
                "likes": likes,
                "comments": comments,
                "avgWatchSec": avg_watch_sec,
            },
            timeout=_DEFAULT_TIMEOUT,
        )
        if res.ok:
            return res.json()
    except Exception:
        return None
    return None
