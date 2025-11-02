# AI Content Booster (Desktop)

This is a minimal developer scaffold for a desktop app using:
- Python FastAPI backend (serves API and static files)
- React + Vite frontend
- pywebview to wrap the web UI as a desktop window

Quick start (Windows, PowerShell):

1) Backend deps
   - py -3 -m ensurepip --upgrade
   - py -3 -m pip install --user -r backend/requirements.txt

2) Frontend deps (npm policy issue workaround: use npm.cmd)
   - cd frontend
   - npm.cmd i

3) Build frontend
   - npm.cmd run build

4) Launch desktop app
   - py -3 start_desktop.py

The app includes:
- /api/hashtags/suggest: TF-IDF-like keyword extraction + cosine-ish similarity against a small in-app corpus
- /api/boost/decide: heuristic scoring of early performance to recommend a boost and budget
- /api/posting/validate: validate content per platform (e.g., X length, Shorts/Reels rules)
- /api/posting/submit: stub post via platform adapters (returns a mock postId or queued)
- /api/insights/generate: scaffolded insights with placeholder analytics

Data and scheduling (new):
- SQLite database at data/aicb.sqlite (auto-created) via SQLAlchemy
- Background scheduler runs every 5s to execute queued jobs
- New endpoints:
  - POST /api/schedule/create: create a scheduled post
  - GET /api/schedule/{id}/status: check schedule status
  - GET /api/posts/recent: list recent posts

Optional C# acceleration (recommended):
- A .NET 8 algorithms service is included at dotnet/AiContentBooster.Service that mirrors the Python endpoints for performance and strong typing.
- The Python backend auto-tries the C# service first; if not reachable, it falls back to Python logic.

Run the C# service (requires .NET 8 SDK):
1) Install .NET SDK (if needed): https://aka.ms/dotnet-download
2) In a new terminal:
   - cd dotnet/AiContentBooster.Service
   - dotnet run
   This starts the service at http://127.0.0.1:5055
3) (Optional) Configure env vars
   - AICB_CSHARP_URL=http://127.0.0.1:5055
   - AICB_CSHARP_TIMEOUT=0.35  # seconds

You can later wire real platform adapters (X, Instagram, LinkedIn, TikTok, YouTube) and ad APIs in backend/app/adapters/* following the architecture from your document.
