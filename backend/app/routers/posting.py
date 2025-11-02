from __future__ import annotations
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timezone

from ..services.posting import post_content
from ..db import get_session
from ..models import Schedule

router = APIRouter()


class MediaInfo(BaseModel):
    mediaUrl: Optional[str] = None
    durationSec: Optional[float] = None
    aspectRatio: Optional[str] = None  # e.g., "9:16", "1:1"


class PostRequest(BaseModel):
    text: str
    platform: str  # "X" | "Instagram" | "LinkedIn" | "TikTok" | "YouTube"
    isShortForm: bool = False
    scheduleTime: Optional[datetime] = None
    media: Optional[MediaInfo] = None


class ValidationIssue(BaseModel):
    field: str
    type: str  # "error" | "warning"
    message: str


class PostValidationResponse(BaseModel):
    valid: bool
    issues: List[ValidationIssue]


class PostSubmitResponse(BaseModel):
    queued: bool
    postId: Optional[str] = None
    scheduleId: Optional[str] = None
    validation: PostValidationResponse


@router.post("/api/posting/validate", response_model=PostValidationResponse)
def validate_post(req: PostRequest):
    return _validate(req)


@router.post("/api/posting/submit", response_model=PostSubmitResponse)
def submit_post(req: PostRequest):
    validation = _validate(req)
    if not validation.valid:
        return PostSubmitResponse(queued=False, postId=None, validation=validation)

    # Schedule handling (scaffold)
    if req.scheduleTime:
        now = datetime.utcnow()
        run_at = req.scheduleTime
        try:
            if run_at.tzinfo is not None:
                run_at = run_at.astimezone(timezone.utc).replace(tzinfo=None)
        except Exception:
            pass
        if run_at > now:
            # Create a schedule immediately for convenience
            from uuid import uuid4
            sch_id = uuid4().hex[:12]
            with get_session() as s:
                s.add(Schedule(
                    id=sch_id,
                    user_id="demo",
                    text=req.text,
                    platform=req.platform,
                    is_short_form=req.isShortForm,
                    media_url=req.media.mediaUrl if req.media else None,
                    run_at=run_at,
                    status="queued",
                ))
                s.commit()
            return PostSubmitResponse(queued=True, postId=None, scheduleId=sch_id, validation=validation)
        # Defer actual job creation to /api/schedule/create to keep responsibilities clear.
        return PostSubmitResponse(queued=True, postId=None, validation=validation)

    # Immediate post via adapter
    post_id = post_content(
        text=req.text,
        platform=req.platform,
        is_short_form=req.isShortForm,
        media_url=req.media.mediaUrl if req.media else None,
    )
    return PostSubmitResponse(queued=False, postId=post_id, validation=validation)


# Basic validation aligned to your document's posting algorithm

def _validate(req: PostRequest) -> PostValidationResponse:
    issues: List[ValidationIssue] = []
    text_len = len(req.text or "")
    plat = (req.platform or "").strip()

    # X: 280 chars limit
    if plat == "X" and text_len > 280:
        issues.append(ValidationIssue(field="text", type="error", message="X: text must be <= 280 characters"))

    # Short-form rules
    if req.isShortForm:
        dur = req.media.durationSec if req.media else None
        ar = (req.media.aspectRatio or "").strip() if req.media and req.media.aspectRatio else None
        if plat in ("Instagram",):
            if dur is not None and dur > 60:
                issues.append(ValidationIssue(field="media.durationSec", type="error", message="Instagram Reels: duration must be <= 60s"))
            if ar and ar != "9:16":
                issues.append(ValidationIssue(field="media.aspectRatio", type="warning", message="Instagram Reels: recommended aspect ratio is 9:16"))
        if plat in ("TikTok",):
            if dur is not None and dur > 60:
                issues.append(ValidationIssue(field="media.durationSec", type="error", message="TikTok: duration must be <= 60s for short-form"))
            if ar and ar != "9:16":
                issues.append(ValidationIssue(field="media.aspectRatio", type="warning", message="TikTok: recommended aspect ratio is 9:16"))
        if plat in ("YouTube",):
            if dur is not None and dur > 60:
                issues.append(ValidationIssue(field="media.durationSec", type="error", message="YouTube Shorts: duration must be <= 60s"))
            if ar and ar != "9:16":
                issues.append(ValidationIssue(field="media.aspectRatio", type="warning", message="YouTube Shorts: recommended aspect ratio is 9:16"))

    valid = not any(i.type == "error" for i in issues)
    return PostValidationResponse(valid=valid, issues=issues)
