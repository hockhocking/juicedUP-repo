"""Vercel Serverless Python entrypoint delegating to FastAPI backend.app."""

import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
backend_dir = root_dir / "backend"
for path in (str(root_dir), str(backend_dir)):
    if path not in sys.path:
        sys.path.insert(0, path)

from backend.app import app  # noqa: E402, F401
