import sqlite3
import time
from datetime import date

from api import analytics as an
from modules.categorizer import categorize


def make_db():
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.execute(
        "CREATE TABLE activities (id INTEGER PRIMARY KEY, timestamp REAL, app TEXT, title TEXT, category TEXT)"
    )
    c.execute("CREATE TABLE category_rules (app TEXT PRIMARY KEY, category TEXT)")
    return c


def add(c, ts, app, category):
    c.execute(
        "INSERT INTO activities(timestamp, app, title, category) VALUES (?, ?, NULL, ?)",
        (ts, app, category),
    )


# ---- categorizer ----
def test_browser_uses_title():
    assert categorize("chrome.exe", "Instagram - Google Chrome") == "Social Media"
    assert categorize("chrome.exe", "GitHub - my-repo - Google Chrome") == "Productivity"
    assert categorize("msedge.exe", "Lofi stream - YouTube") == "Entertainment"


def test_apps_and_defaults():
    assert categorize("code.exe", "main.py") == "Productivity"
    assert categorize("chrome.exe", "Some random page") == "Other"
    assert categorize("unknown.exe", None) == "Other"


# ---- analytics ----
def test_each_sample_counts_five_seconds():
    c = make_db()
    now = time.time()
    for i in range(3):
        add(c, now - 60 + i * 5, "code.exe", "Productivity")
    assert sum(r["seconds"] for r in an.usage_rows(c, 1)) == 3 * an.SAMPLE_SECONDS


def test_rule_overrides_stored_category():
    c = make_db()
    now = time.time()
    add(c, now - 10, "chrome.exe", "Social Media")
    c.execute("INSERT INTO category_rules VALUES ('chrome.exe', 'Productivity')")
    cats = an.by_category(an.usage_rows(c, 1))
    assert "Productivity" in cats and "Social Media" not in cats


def test_missing_category_becomes_other():
    c = make_db()
    add(c, time.time() - 10, "x.exe", None)
    assert "Other" in an.by_category(an.usage_rows(c, 1))


def test_top_apps_reports_dominant_category():
    c = make_db()
    now = time.time()
    for i in range(4):
        add(c, now - 100 + i * 5, "chrome.exe", "Productivity")
    add(c, now - 50, "chrome.exe", "Social Media")
    top = an.top_apps(an.usage_rows(c, 1))
    assert top[0]["app"] == "chrome.exe" and top[0]["category"] == "Productivity"


def test_fill_days_returns_requested_window():
    filled = an.fill_days({}, 3)
    assert len(filled) == 3 and list(filled)[-1] == date.today().isoformat()


def test_forecast_triggers_alert():
    daily = {f"d{i}": {"Social Media": 40 + i * 10} for i in range(5)}    # 40..80, rising
    assert any(a["type"] == "forecast" for a in an.build_alerts(daily, {"Social Media": 90}))


def test_exceeded_alert():
    daily = {"d1": {"Social Media": 50}, "d2": {"Social Media": 150}}
    assert any(a["type"] == "exceeded" for a in an.build_alerts(daily, {"Social Media": 120}))


def test_new_tracker_does_not_fake_a_trend():
    daily = {
        "d1": {},
        "d2": {},
        "d3": {},
        "d4": {},
        "d5": {},
        "d6": {},
        "d7": {"Social Media": 10},
    }
    assert an.build_alerts(daily, {"Social Media": 120}) == []


def test_productivity_ratio():
    assert an.productivity_ratio({"Productivity": 60, "Entertainment": 60}) == 0.5
    assert an.productivity_ratio({}) is None


def test_longest_focus():
    samples = [
        (0, "Productivity"),
        (60, "Productivity"),
        (120, "Productivity"),
        (1000, "Productivity"),
    ]
    assert an.longest_focus_minutes(samples, gap=300) == 2.0


def test_continuous_social_media_alert_only_when_uninterrupted():
    # Split across a break -> current streak is 60 min (< 120 min), so no alert
    split = [(i * 5, "Social Media") for i in range(721)]  # 60 min
    split += [(4000 + i * 5, "Productivity") for i in range(12)]
    split += [(5000 + i * 5, "Social Media") for i in range(721)]  # 60 min
    assert an.build_continuous_alerts(split) == []

    # Uninterrupted 121 min -> triggers Social Media exceeded alert
    continuous = [(i * 5, "Social Media") for i in range(121 * 12 + 1)]
    alerts = an.build_continuous_alerts(continuous)
    assert len(alerts) == 1 and alerts[0]["type"] == "exceeded" and alerts[0]["category"] == "Social Media"


def test_continuous_work_rest_alert():
    short_work = [(i * 5, "Productivity") for i in range(60 * 12 + 1)]
    assert an.build_continuous_alerts(short_work) == []

    long_work = [(i * 5, "Productivity") for i in range(95 * 12 + 1)]
    alerts = an.build_continuous_alerts(long_work)
    assert len(alerts) == 1 and alerts[0]["type"] == "rest" and alerts[0]["category"] == "Productivity"

