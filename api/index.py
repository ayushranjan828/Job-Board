import sys
from pathlib import Path

# Allow importing the `backend` package when this file runs as a standalone
# Vercel serverless function.
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backend.main import app  # noqa: E402  (Vercel's Python runtime looks for `app`)
