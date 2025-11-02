from __future__ import annotations
from typing import List, Dict, Optional
from collections import Counter, defaultdict
from datetime import datetime
from pydantic import BaseModel

from ..db import get_session
from ..models import Post, Metric


class HashtagPerf(BaseModel):
    hashtag: str
    engagement: float


class InsightsOut(BaseModel):
    summary: List[str]
    topHashtags: List[HashtagPerf]
    bestTimes: List[str]
    averageViews: float


def _extract_hashtags(text: str) -> List[str]:
    out: List[str] = []
    for part in (text or '').split():
        if part.startswith('#') and len(part) > 1:
            out.append(part.rstrip('.,!?:;'))
    return out


def generate_insights(*, user_id: str, start=None, end=None) -> InsightsOut:
    # Aggregate simple insights from local DB; fallback to placeholders when empty
    with get_session() as s:
        posts = s.query(Post).order_by(Post.created_at.desc()).limit(200).all()
        if not posts:
            top_hashtags = [
                HashtagPerf(hashtag="#ai", engagement=0.23),
                HashtagPerf(hashtag="#productivity", engagement=0.18),
                HashtagPerf(hashtag="#contentmarketing", engagement=0.15),
            ]
            best_times = ["Tuesday 11:00","Thursday 14:00","Saturday 10:00"]
            avg_views = 1250.0
            summary = [
                f"Top hashtag: {top_hashtags[0].hashtag} with {int(top_hashtags[0].engagement*100)}% relative engagement",
                f"Best post time: {best_times[0]}",
                f"Cross-platform average views (sample): {int(avg_views)}",
            ]
            return InsightsOut(summary=summary, topHashtags=top_hashtags, bestTimes=best_times, averageViews=avg_views)

        # Join metrics
        metrics_map: Dict[str, Metric] = {m.post_id: m for m in s.query(Metric).all()}
        hashtag_engagement: Counter = Counter()
        views_list: List[int] = []
        times_count: Counter = Counter()

        for p in posts:
            m = metrics_map.get(p.id)
            views = (m.views if m and m.views is not None else 0)
            likes = (m.likes if m and m.likes is not None else 0)
            comments = (m.comments if m and m.comments is not None else 0)
            engagement = 0.0
            if views > 0:
                engagement = 0.6 * (likes/views) + 0.4 * (comments/views)
            tags = _extract_hashtags(p.text)
            for t in tags:
                hashtag_engagement[t] += engagement
            views_list.append(views)
            # Best time by hour-of-week bucket
            dt: datetime = p.created_at
            key = f"{dt.strftime('%A')} {dt.hour:02d}:00"
            times_count[key] += 1

        top_tags = [HashtagPerf(hashtag=t, engagement=round(v, 3)) for t, v in hashtag_engagement.most_common(5)]
        if not top_tags:
            top_tags = [HashtagPerf(hashtag="#content", engagement=0.1)]

        best_times = [k for k, _ in times_count.most_common(3)] or ["Tuesday 11:00"]
        avg_views = float(sum(views_list)/max(1, len(views_list)))

        summary = [
            f"Top hashtag: {top_tags[0].hashtag} with ~{int(top_tags[0].engagement*100)}% engagement proxy" if top_tags else "",
            f"Best post time: {best_times[0]}" if best_times else "",
            f"Avg views across recent posts: {int(avg_views)}",
        ]
        summary = [s for s in summary if s]
        return InsightsOut(summary=summary, topHashtags=top_tags, bestTimes=best_times, averageViews=avg_views)
