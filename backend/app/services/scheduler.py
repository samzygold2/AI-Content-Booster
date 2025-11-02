from __future__ import annotations
import threading
import time
from datetime import datetime
from typing import Callable

from sqlalchemy.orm import Session, sessionmaker

from ..models import Schedule, Post, Metric
from ..services.posting import post_content


class Scheduler:
    def __init__(self, session_factory: sessionmaker, interval_sec: float = 5.0):
        self._sf = session_factory
        self._interval = interval_sec
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._run, name="aicb-scheduler", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=1.0)

    def _run(self):
        while not self._stop.is_set():
            try:
                self._tick()
            except Exception:
                # Swallow to keep thread alive; add logging if desired
                pass
            self._stop.wait(self._interval)

    def _tick(self):
        now = datetime.utcnow()
        with self._sf() as s:
            # Fetch due schedules
            due = (
                s.query(Schedule)
                .filter(Schedule.status == "queued")
                .filter(Schedule.run_at <= now)
                .order_by(Schedule.run_at.asc())
                .limit(5)
                .all()
            )
            for job in due:
                job.status = "posting"
                s.commit()
                try:
                    post_id = post_content(
                        text=job.text,
                        platform=job.platform,
                        is_short_form=job.is_short_form,
                        media_url=job.media_url,
                    )
                    # Create Post record
                    p = Post(
                        id=post_id,
                        platform=job.platform,
                        text=job.text,
                        is_short_form=job.is_short_form,
                        media_url=job.media_url,
                        status="posted",
                    )
                    s.add(p)
                    # Minimal metric placeholder
                    m = Metric(post_id=p.id, views=100, likes=10, comments=2, avg_watch_sec=28.0)
                    s.add(m)
                    job.status = "posted"
                except Exception:
                    job.status = "failed"
                finally:
                    s.commit()
