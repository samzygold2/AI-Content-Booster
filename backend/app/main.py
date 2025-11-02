from __future__ import annotations
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from .services.hashtags import suggest_hashtags
from .services.boosting import decide_boost
from .routers.posting import router as posting_router
from .routers.insights import router as insights_router
from .routers.schedule_posts import router as schedule_posts_router
from .db import init_db, SessionLocal
from .services.scheduler import Scheduler

APP_ROOT = Path(__file__).resolve().parents[2]  # .../AI-Content-Booster
FRONTEND_DIST = APP_ROOT / "frontend" / "dist"

app = FastAPI(title="AI Content Booster API")

# Mount routers
app.include_router(posting_router)
app.include_router(insights_router)
app.include_router(schedule_posts_router)

# If you choose to run dev servers separately you can enable CORS, but
# by default we serve static and API from the same origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class HashtagRequest(BaseModel):
    text: str
    platform: str  # "X" | "Instagram" | "LinkedIn" | "TikTok" | "YouTube"
    isShortForm: bool = False


class HashtagResponse(BaseModel):
    hashtags: List[str]


class BoostRequest(BaseModel):
    text: str
    platform: str
    isShortForm: bool = False
    # Optional early metrics for smarter estimation
    views: Optional[int] = None
    likes: Optional[int] = None
    comments: Optional[int] = None
    avgWatchSec: Optional[float] = None


class BoostResponse(BaseModel):
    recommend: bool
    budget: float
    score: float


@app.post("/api/hashtags/suggest", response_model=HashtagResponse)
def api_suggest_hashtags(req: HashtagRequest):
    tags = suggest_hashtags(req.text, req.platform, req.isShortForm)
    return HashtagResponse(hashtags=tags)


@app.post("/api/boost/decide", response_model=BoostResponse)
def api_decide_boost(req: BoostRequest):
    out = decide_boost(
        text=req.text,
        platform=req.platform,
        is_short_form=req.isShortForm,
        views=req.views,
        likes=req.likes,
        comments=req.comments,
        avg_watch_sec=req.avgWatchSec,
    )
    return BoostResponse(**out)


# Startup: init DB and start scheduler
scheduler = Scheduler(SessionLocal)

@app.on_event("startup")
def _on_startup():
    init_db()
    scheduler.start()

# Serve the built React app if available
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="static")
