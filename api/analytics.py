import time
from collections import defaultdict
from datetime import date, timedelta

import numpy as np

SAMPLE_SECONDS = 5            # must match the interval in activity_monitor.py
CATEGORIES = ["Productivity", "Social Media", "Entertainment", "Other"]
PRODUCTIVE = {"Productivity"}
DISTRACTING = {"Social Media", "Entertainment"}
CONTINUOUS_SOCIAL_LIMIT = 120   # minutes of uninterrupted Social Media
CONTINUOUS_WORK_LIMIT = 90      # minutes of uninterrupted Productivity before a rest reminder
STREAK_GAP_SECONDS = 30         # max gap between consecutive samples in a continuous run

USAGE_SQL = """
SELECT date(a.timestamp, 'unixepoch', 'localtime') AS day,
       COALESCE(r.category, a.category, 'Other')   AS category,
       a.app                                        AS app,
       COUNT(*) * :sec                              AS seconds
FROM activities a
LEFT JOIN category_rules r ON r.app = a.app
WHERE a.timestamp >= :start
GROUP BY 1, 2, 3
"""

SAMPLES_SQL = """
SELECT a.timestamp AS ts, COALESCE(r.category, a.category, 'Other') AS category
FROM activities a LEFT JOIN category_rules r ON r.app = a.app
WHERE a.timestamp >= ? ORDER BY a.timestamp
"""


def usage_rows(conn, days=7):
    start = time.time() - days * 86400
    return [dict(r) for r in conn.execute(USAGE_SQL, {"start": start, "sec": SAMPLE_SECONDS})]


def focus_samples(conn, days=1):
    start = time.time() - days * 86400
    return [(r["ts"], r["category"]) for r in conn.execute(SAMPLES_SQL, (start,))]


def by_category(rows):
    out = defaultdict(float)
    for r in rows:
        out[r["category"]] += r["seconds"] / 60
    return dict(out)                                    # minutes


def daily_by_category(rows):
    out = defaultdict(lambda: defaultdict(float))
    for r in rows:
        out[r["day"]][r["category"]] += r["seconds"] / 60
    return {d: dict(c) for d, c in sorted(out.items())}


def fill_days(daily, days):
    """Return exactly the last `days` calendar days (oldest first); days without data are {}."""
    out = {}
    for i in range(days - 1, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        out[d] = daily.get(d, {})
    return out


def top_apps(rows, n=10):
    minutes = defaultdict(float)
    per_cat = defaultdict(lambda: defaultdict(float))
    for r in rows:
        m = r["seconds"] / 60
        minutes[r["app"]] += m
        per_cat[r["app"]][r["category"]] += m
    ranked = sorted(minutes.items(), key=lambda x: -x[1])[:n]
    return [
        {
            "app": a,
            "minutes": round(m, 1),
            "category": max(per_cat[a], key=per_cat[a].get),
        }
        for a, m in ranked
    ]


def productivity_ratio(cat_minutes):
    p = sum(v for k, v in cat_minutes.items() if k in PRODUCTIVE)
    d = sum(v for k, v in cat_minutes.items() if k in DISTRACTING)
    return round(p / (p + d), 2) if (p + d) else None


def longest_focus_minutes(samples, gap=15):
    """samples: [(timestamp, category)] sorted by time. A focus session is a run of
    Productivity samples with no other category and no gap longer than `gap` seconds
    (a gap means the tracker was off)."""
    best, cur_start, prev_ts = 0.0, None, None
    for ts, cat in samples:
        if cat not in PRODUCTIVE:
            cur_start = None
        elif cur_start is None or (prev_ts is not None and ts - prev_ts > gap):
            cur_start = ts
        if cur_start is not None:
            best = max(best, (ts - cur_start) / 60)
        prev_ts = ts
    return round(best, 1)


def forecast_next(daily_minutes, days_ahead=3):
    """Linear trend over daily totals (oldest first). Returns projected minutes per day."""
    if len(daily_minutes) < 3:
        return []
    x = np.arange(len(daily_minutes))
    slope, intercept = np.polyfit(x, daily_minutes, 1)
    return [max(0.0, slope * (len(x) + i) + intercept) for i in range(days_ahead)]


def build_alerts(daily, limits):
    """daily: {day: {category: minutes}} (oldest first), limits: {category: max minutes per day}.
    Days before the first recorded activity are ignored so a newly started tracker
    does not look like a sudden rise."""
    days = list(daily.keys())
    first = next((i for i, d in enumerate(days) if daily[d]), len(days))
    days = days[first:]
    alerts = []
    for cat, limit in limits.items():
        series = [daily[d].get(cat, 0) for d in days]
        if not series:
            continue
        if series[-1] > limit:
            alerts.append(
                {
                    "type": "exceeded",
                    "category": cat,
                    "message": f"You passed {limit} min of {cat} today.",
                }
            )
        proj = forecast_next(series)
        if proj and series[-1] <= limit and max(proj) > limit:
            alerts.append(
                {
                    "type": "forecast",
                    "category": cat,
                    "message": f"At this pace you will pass {limit} min of {cat} within 3 days.",
                }
            )
    return alerts


def current_streak(samples, gap=STREAK_GAP_SECONDS):
    """Return (category, continuous_minutes) for the trailing run in `samples` [(ts, cat)]."""
    if not samples:
        return None, 0.0
    last_ts, cur_cat = samples[-1]
    streak_start = prev_ts = last_ts
    for ts, cat in reversed(samples[:-1]):
        if cat != cur_cat or (prev_ts - ts) > gap:
            break
        streak_start = ts
        prev_ts = ts
    return cur_cat, round((last_ts - streak_start) / 60, 1)


def build_continuous_alerts(
    samples,
    social_limit=CONTINUOUS_SOCIAL_LIMIT,
    work_limit=CONTINUOUS_WORK_LIMIT,
    gap=STREAK_GAP_SECONDS,
):
    """Return alerts when the current continuous streak exceeds social or work limits."""
    cat, minutes = current_streak(samples, gap=gap)
    if cat == "Social Media" and minutes >= social_limit:
        return [
            {
                "type": "exceeded",
                "category": "Social Media",
                "title": "Social Media Limit Reached",
                "message": (
                    f"You have been on Social Media continuously for {int(minutes)} min "
                    f"(over {social_limit // 60}h). Take a break or switch back to work!"
                ),
            }
        ]
    if cat == "Productivity" and minutes >= work_limit:
        return [
            {
                "type": "rest",
                "category": "Productivity",
                "title": "Time for a Short Rest",
                "message": (
                    f"You have been working continuously for {int(minutes)} min. "
                    "Take a 5-10 minute rest to recharge!"
                ),
            }
        ]
    return []

