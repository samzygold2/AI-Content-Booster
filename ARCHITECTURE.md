# Architecture Overview

This desktop scaffold maps your "ContentBoost AI" architecture into a local, modular app that can be extended to full adapters and cloud services later.

- Frontend (React + Vite): UI for content composition, platform selection, hashtag suggestions, and boost decision.
- Backend (FastAPI, Python):
  - /api/hashtags/suggest: TF-IDF-like keyword extraction + platform-trend boosts.
  - /api/boost/decide: Heuristic scoring approximating ML-based promotion decisions.
  - StaticFiles serves built frontend for same-origin UX.
- Desktop Wrapper (pywebview): Runs a native window that loads http://127.0.0.1:8000 (served by FastAPI).

Future adapters and services per your document
- Posting Service: Add endpoints and adapters for X, Instagram (Reels), LinkedIn, TikTok, YouTube.
- Hashtag Service (AI): Swap lightweight ranking with TF-IDF + cosine over a real corpus, or fine-tuned ML.
- Boosting Service: Replace heuristics with ML (Random Forest or Logistic Regression) using early metrics.
- Insights Service: Aggregate metrics, cluster patterns (K-Means), and expose dashboards.
- Message Queue: For scheduling, polling, and uploads; integrate (e.g., RabbitMQ) if moving to cloud.

Files and directories
- backend/app/main.py: FastAPI app, API routes, static serving.
- backend/app/services/hashtags.py: Suggestion logic.
- backend/app/services/boosting.py: Boost decision logic.
- frontend/src/App.tsx: Main UI and flows.
- start_desktop.py: Starts server and desktop window.

Run flow
1) Install Python requirements
2) Install frontend deps, build
3) Run start_desktop.py to launch the desktop app
