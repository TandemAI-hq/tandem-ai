"""Application settings; read from environment variables."""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BACKEND_DIR.parent

# Automatically genrtaed SQLite db file on first start
DB_PATH = os.environ.get("DB_PATH", str(BACKEND_DIR / "data" / "platform.db"))

# Folder holding the .sql files to mske the SQLite database
SQLITE_SCRIPTS_DIR = PROJECT_DIR / "database" / "sqlite"

# Secret used to sign login tokens
JWT_SECRET = os.environ.get("JWT_SECRET", "dev-only-secret-change-me-please-32chars")

# Optional AI feats (diabled on no ANTHROPIC_API_KEYY)
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# The platform's rate
PLATFORM_FEE_RATE = 0.10
