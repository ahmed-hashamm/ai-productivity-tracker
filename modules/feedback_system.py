import time
from api.analytics import (
    CONTINUOUS_SOCIAL_LIMIT,
    CONTINUOUS_WORK_LIMIT,
    SAMPLES_SQL,
    build_continuous_alerts,
    current_streak,
)


def generate_feedback(time_analysis):
    feedback = []

    if time_analysis.get("Social Media", 0) > 120:  # >2 hours
        feedback.append("⚠️ Reduce social media usage!")

    if time_analysis.get("Productivity", 0) < 60:  # <1 hour
        feedback.append("🚀 Try focusing for longer periods!")

    return feedback if feedback else ["✅ Great productivity!"]


def get_recent_samples(conn, lookback_hours=12):
    start = time.time() - lookback_hours * 3600
    return [(row[0], row[1]) for row in conn.execute(SAMPLES_SQL, (start,))]


def check_continuous_alerts(
    conn,
    social_limit=CONTINUOUS_SOCIAL_LIMIT,
    work_limit=CONTINUOUS_WORK_LIMIT,
    lookback_hours=12,
):
    samples = get_recent_samples(conn, lookback_hours=lookback_hours)
    cat, minutes = current_streak(samples)
    alerts = build_continuous_alerts(samples, social_limit=social_limit, work_limit=work_limit)
    return cat, minutes, alerts
