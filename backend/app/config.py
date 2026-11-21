"""Application settings; read from environment variables."""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BACKEND_DIR.parent

# Automatically genrtaed SQLite db file on first start
DB_PATH = os.environ.get("DB_PATH", str(BACKEND_DIR / "data" / "platform.db"))
