from __future__ import annotations
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from ..services.insights import generate_insights

router = APIRouter()


class InsightsRequest(BaseModel):
    userId: str
    start: Optional[datetime] = None
    end: Optional[datetime] = None


class HashtagPerf(BaseModel):
    hashtag: str
    engagement: float  # 0..1


class InsightsResponse(BaseModel):
    summary: List[str]
    topHashtags: List[HashtagPerf]
    bestTimes: List[str]
    averageViews: float


@router.post("/api/insights/generate", response_model=InsightsResponse)
def insights_generate(req: InsightsRequest):
    return generate_insights(user_id=req.userId, start=req.start, end=req.end)
