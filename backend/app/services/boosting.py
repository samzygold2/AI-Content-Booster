from __future__ import annotations
from typing import Optional, Dict

# Optional C# service client
try:  # pragma: no cover - optional import
    from .csharp_client import decide_boost as csharp_decide_boost  # type: ignore
except Exception:  # pragma: no cover
    csharp_decide_boost = None  # type: ignore

# Simple heuristic boost decision approximating the doc's ML-based flow.
# Returns a score in [0,1] and a budget suggestion.

_PLATFORM_WEIGHTS = {
    "X": 1.0,
    "Instagram": 1.1,
    "LinkedIn": 0.95,
    "TikTok": 1.15,
    "YouTube": 1.1,
}


def _score_from_text(text: str, is_short_form: bool) -> float:
    t = text.lower()
    length = len(t)
    score = 0.3 if length < 120 else 0.45 if length < 240 else 0.5
    # Call-to-action boosts
    if any(k in t for k in ["follow", "subscribe", "learn more", "check out", "watch"]):
        score += 0.05
    # Hashtag presence (already optimized)
    if "#" in t:
        score += 0.03
    if is_short_form:
        score += 0.05
    return min(score, 0.8)


def decide_boost(
    *,
    text: str,
    platform: str,
    is_short_form: bool,
    views: Optional[int] = None,
    likes: Optional[int] = None,
    comments: Optional[int] = None,
    avg_watch_sec: Optional[float] = None,
) -> Dict[str, float | bool]:
    # Try C# service first if available
    if csharp_decide_boost:
        try:
            out = csharp_decide_boost(
                text=text,
                platform=platform,
                is_short_form=is_short_form,
                views=views,
                likes=likes,
                comments=comments,
                avg_watch_sec=avg_watch_sec,
            )
            if out:
                # ensure keys match our response model
                return {"recommend": bool(out.get("recommend")), "budget": float(out.get("budget", 0.0)), "score": float(out.get("score", 0.0))}
        except Exception:
            pass  # fallback to Python

    base = _score_from_text(text, is_short_form)

    # Early metrics adjustment: rough engagement proxy
    if views and views > 0:
        like_rate = (likes or 0) / max(views, 1)
        comment_rate = (comments or 0) / max(views, 1)
        engagement = 0.6 * like_rate + 0.4 * comment_rate
        base += min(0.2, 1.5 * engagement)

    # Watch time nudge for short-form
    if is_short_form and avg_watch_sec is not None:
        # Treat 60s as a baseline for shorts; 30s average ~ ok
        base += min(0.1, max(0.0, (avg_watch_sec - 20.0) / 200.0))

    plat_w = _PLATFORM_WEIGHTS.get(platform, 1.0)
    score = max(0.0, min(1.0, base * plat_w))

    recommend = score >= 0.55
    # Budget suggestion: scale with score
    budget = round(5.0 + 45.0 * score, 2)  # $5 - $50

    return {"recommend": recommend, "budget": budget, "score": round(score, 3)}
