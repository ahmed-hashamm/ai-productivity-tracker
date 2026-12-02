import os
import sys
from pathlib import Path

APP_NAME = "AIProductivityTracker"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def resource_root() -> Path:
    """Base directory for read-only bundled assets (dashboard/dist, favicon.ico)."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def data_dir() -> Path:
    """Writable directory for productivity.db and .api_key."""
    if is_frozen():
        base = Path(os.getenv("LOCALAPPDATA") or Path.home()) / APP_NAME / "data"
    else:
        base = Path(__file__).resolve().parent.parent / "data"
    base.mkdir(parents=True, exist_ok=True)
    return base


def default_db_path() -> str:
    return os.getenv("TRACKER_DB") or str(data_dir() / "productivity.db")


def default_key_file() -> Path:
    override = os.getenv("TRACKER_KEY_FILE")
    if override:
        return Path(override)
    return data_dir() / ".api_key"
