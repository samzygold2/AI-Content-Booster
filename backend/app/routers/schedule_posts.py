from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..db import get_session
from ..models import Schedule, Post

router = APIRouter()


class ScheduleCreateRequest(BaseModel):
    userId: str = "demo"
    text: str
    platform: str
    isShortForm: bool = False
    mediaUrl: Optional[str] = None
    runAt: datetime


class ScheduleCreateResponse(BaseModel):
    scheduleId: str
    status: str


class ScheduleStatusResponse(BaseModel):
    scheduleId: str
    status: str


@router.post("/api/schedule/create", response_model=ScheduleCreateResponse)
def schedule_create(req: ScheduleCreateRequest):
    from uuid import uuid4
    # Normalize runAt to naive UTC
    try:
        run_at_dt = req.runAt
        if run_at_dt.tzinfo is not None:
            run_at_dt = run_at_dt.astimezone(timezone.utc).replace(tzinfo=None)
    except Exception:
        run_at_dt = req.runAt  # fallback

    sch = Schedule(
        id=uuid4().hex[:12],
        user_id=req.userId,
        text=req.text,
        platform=req.platform,
        is_short_form=req.isShortForm,
        media_url=req.mediaUrl,
        run_at=run_at_dt,
        status="queued",
    )
    try:
        with get_session() as s:
            s.add(sch)
            s.commit()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"schedule_create failed: {e}")
    return ScheduleCreateResponse(scheduleId=sch.id, status=sch.status)


@router.get("/api/schedule/{schedule_id}/status", response_model=ScheduleStatusResponse)
def schedule_status(schedule_id: str):
    with get_session() as s:
        sch = s.query(Schedule).get(schedule_id)
        if not sch:
            return ScheduleStatusResponse(scheduleId=schedule_id, status="not_found")
        return ScheduleStatusResponse(scheduleId=schedule_id, status=sch.status)


class PostSummary(BaseModel):
    id: str
    platform: str
    createdAt: datetime
    status: str
    text: str


class RecentPostsResponse(BaseModel):
    posts: List[PostSummary]


@router.get("/api/posts/recent", response_model=RecentPostsResponse)
def posts_recent(limit: int = 20):
    limit = max(1, min(100, limit))
    with get_session() as s:
        rows = (
            s.query(Post)
            .order_by(Post.created_at.desc())
            .limit(limit)
            .all()
        )
        out = [
            PostSummary(
                id=r.id,
                platform=r.platform,
                createdAt=r.created_at,
                status=r.status,
                text=r.text[:200],
            )
            for r in rows
        ]
        return RecentPostsResponse(posts=out)
