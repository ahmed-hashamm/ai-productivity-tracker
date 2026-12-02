import sqlite3
import time

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)
HEADERS = {"x-api-key": "k"}


@pytest.fixture
def db(tmp_path, monkeypatch):
    path = tmp_path / "t.db"
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE activities (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp REAL, app TEXT, title TEXT, category TEXT)"
    )
    conn.execute("CREATE TABLE category_rules (app TEXT PRIMARY KEY, category TEXT NOT NULL)")
    now = time.time()
    rows = [(now - 100 + i * 5, "code.exe", "secret doc name", "Productivity") for i in range(10)]
    rows += [(now - 40 + i * 5, "chrome.exe", "secret tab name", "Social Media") for i in range(4)]
    conn.executemany(
        "INSERT INTO activities(timestamp, app, title, category) VALUES (?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()
    monkeypatch.setenv("TRACKER_DB", str(path))
    monkeypatch.setenv("TRACKER_API_KEY", "k")
    return path


def test_health_needs_no_key():
    assert client.get("/health").status_code == 200


def test_requires_valid_key(db):
    assert client.get("/usage/by-category").status_code == 401
    assert client.get("/usage/by-category", headers={"x-api-key": "wrong"}).status_code == 401
    assert client.get("/usage/by-category", headers=HEADERS).status_code == 200


def test_by_category_totals(db):
    data = client.get("/usage/by-category", headers=HEADERS).json()
    assert round(data["Productivity"], 2) == round(10 * 5 / 60, 2)
    assert round(data["Social Media"], 2) == round(4 * 5 / 60, 2)


def test_titles_are_never_returned(db):
    for path in ["/usage/by-category", "/usage/daily", "/usage/top-apps", "/kpis", "/alerts", "/patterns"]:
        body = client.get(path, headers=HEADERS).text
        assert "secret" not in body and "title" not in body


def test_patterns_returns_clusters(db):
    r = client.get("/patterns", headers=HEADERS)
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 1
    assert {"cluster", "samples", "avg_hour", "top_apps"} <= set(data[0])


def test_rule_changes_category(db):
    r = client.put("/rules", json={"app": "chrome.exe", "category": "Productivity"}, headers=HEADERS)
    assert r.status_code == 200
    data = client.get("/usage/by-category", headers=HEADERS).json()
    assert "Social Media" not in data


def test_rule_rejects_unknown_category(db):
    r = client.put("/rules", json={"app": "chrome.exe", "category": "Nonsense"}, headers=HEADERS)
    assert r.status_code == 400


def test_missing_database_returns_503(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACKER_DB", str(tmp_path / "missing.db"))
    monkeypatch.setenv("TRACKER_API_KEY", "k")
    assert client.get("/kpis", headers=HEADERS).status_code == 503


def test_ensure_local_api_key_creates_and_reuses_file(tmp_path, monkeypatch):
    from api.auth import ensure_local_api_key, get_expected_key

    key_file = tmp_path / ".api_key"
    monkeypatch.delenv("TRACKER_API_KEY", raising=False)
    monkeypatch.setenv("TRACKER_KEY_FILE", str(key_file))

    first = ensure_local_api_key()
    assert first and key_file.exists()
    monkeypatch.delenv("TRACKER_API_KEY", raising=False)
    assert get_expected_key() == first
    assert ensure_local_api_key() == first


def test_alerts_include_active_continuous_rest_reminder(tmp_path, monkeypatch):
    path = tmp_path / "streak.db"
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE activities (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp REAL, app TEXT, title TEXT, category TEXT)"
    )
    conn.execute("CREATE TABLE category_rules (app TEXT PRIMARY KEY, category TEXT NOT NULL)")
    now = time.time()
    start = now - 95 * 60
    rows = [(start + i * 5, "code.exe", "secret.py", "Productivity") for i in range(95 * 12 + 1)]
    conn.executemany(
        "INSERT INTO activities(timestamp, app, title, category) VALUES (?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()
    monkeypatch.setenv("TRACKER_DB", str(path))
    monkeypatch.setenv("TRACKER_API_KEY", "k")

    alerts = client.get("/alerts", headers=HEADERS).json()
    assert any(a["type"] == "rest" and a["category"] == "Productivity" for a in alerts)

