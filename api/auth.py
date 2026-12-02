import os
import secrets
from fastapi import Header, HTTPException
from modules.paths import default_key_file


def get_expected_key():
    env_key = os.getenv("TRACKER_API_KEY", "").strip()
    if env_key:
        return env_key
    key_file = default_key_file()
    if key_file.exists():
        return key_file.read_text(encoding="utf-8").strip()
    return ""


def ensure_local_api_key():
    """Return TRACKER_API_KEY, or load/create data/.api_key and export it to env."""
    existing = get_expected_key()
    if existing:
        os.environ.setdefault("TRACKER_API_KEY", existing)
        return existing
    key_file = default_key_file()
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key = secrets.token_urlsafe(24)
    key_file.write_text(key, encoding="utf-8")
    os.environ["TRACKER_API_KEY"] = key
    return key


def require_key(x_api_key: str = Header(None)):
    expected = get_expected_key()
    if not expected or not x_api_key or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="Invalid API key")

