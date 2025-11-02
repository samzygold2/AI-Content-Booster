from __future__ import annotations
from typing import Optional
from uuid import uuid4

from ..adapters.base import get_adapter
from ..db import get_session
from ..models import Post, Metric


def post_content(*, text: str, platform: str, is_short_form: bool, media_url: Optional[str] = None) -> str:
    """
    Scaffolded posting: routes to a platform adapter which returns a mock ID.
    Replace with real API calls (OAuth, containers/resumable uploads, polling) when wiring integrations.
    Also persists a Post + placeholder Metric.
    """
    adapter = get_adapter(platform)
    if media_url:
        post_id = adapter.post_media(text=text, media_url=media_url, is_short_form=is_short_form)
    else:
        post_id = adapter.post_text(text=text, is_short_form=is_short_form)

    # Persist
    with get_session() as s:
        p = Post(id=post_id, platform=platform, text=text, is_short_form=is_short_form, media_url=media_url, status="posted")
        s.add(p)
        m = Metric(post_id=post_id, views=50, likes=5, comments=1, avg_watch_sec=25.0)
        s.add(m)
        s.commit()
    return post_id
