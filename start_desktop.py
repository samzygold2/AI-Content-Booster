import threading
import time
import webbrowser
from pathlib import Path

import uvicorn
import webview

from backend.app.main import app, FRONTEND_DIST


# Start FastAPI in a background thread

def start_server():
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")


def main():
    # Ensure frontend is built
    if not FRONTEND_DIST.exists():
        print("frontend/dist not found. Please build the frontend first: cd frontend && npm.cmd run build")

    t = threading.Thread(target=start_server, daemon=True)
    t.start()

    # Give server a moment to start
    time.sleep(1.5)

    # Launch desktop window via pywebview
    webview.create_window("AI Content Booster", url="http://127.0.0.1:8000/")
    webview.start()


if __name__ == "__main__":
    main()
