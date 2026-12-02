import time

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from modules.paths import resource_root

from . import analytics as an
from .auth import require_key
from .db import get_db, write_conn

app = FastAPI(title="AI Productivity Tracker API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_methods=["GET", "PUT"],
    allow_headers=["*"],
)

LIMITS = {"Social Media": 120}        # minutes per day; same threshold as feedback_system.py


class Rule(BaseModel):
    app: str
    category: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/usage/by-category", dependencies=[Depends(require_key)])
def usage_by_category(days: int = Query(7, ge=1, le=90), conn=Depends(get_db)):
    return an.by_category(an.usage_rows(conn, days))


@app.get("/usage/daily", dependencies=[Depends(require_key)])
def usage_daily(days: int = Query(7, ge=1, le=90), conn=Depends(get_db)):
    return an.fill_days(an.daily_by_category(an.usage_rows(conn, days)), days)


@app.get("/usage/top-apps", dependencies=[Depends(require_key)])
def usage_top_apps(days: int = Query(7, ge=1, le=90), conn=Depends(get_db)):
    return an.top_apps(an.usage_rows(conn, days))


@app.get("/kpis", dependencies=[Depends(require_key)])
def kpis(days: int = Query(7, ge=1, le=90), conn=Depends(get_db)):
    cats = an.by_category(an.usage_rows(conn, days))
    return {
        "productivity_ratio": an.productivity_ratio(cats),
        "minutes_by_category": cats,
        "longest_focus_minutes_today": an.longest_focus_minutes(an.focus_samples(conn, 1)),
    }


@app.get("/alerts", dependencies=[Depends(require_key)])
def alerts(conn=Depends(get_db)):
    daily = an.fill_days(an.daily_by_category(an.usage_rows(conn, 7)), 7)
    result = an.build_alerts(daily, LIMITS)
    samples = an.focus_samples(conn, 1)
    if samples and (time.time() - samples[-1][0]) <= 60:
        result.extend(an.build_continuous_alerts(samples))
    return result


@app.put("/rules", dependencies=[Depends(require_key)])
def set_rule(rule: Rule):
    if not rule.app.strip() or rule.category not in an.CATEGORIES:
        raise HTTPException(status_code=400, detail=f"category must be one of {an.CATEGORIES}")
    conn = write_conn()
    try:
        conn.execute(
            "INSERT INTO category_rules(app, category) VALUES(?, ?) "
            "ON CONFLICT(app) DO UPDATE SET category = excluded.category",
            (rule.app, rule.category),
        )
        conn.commit()
    finally:
        conn.close()
    return {"ok": True}


@app.get("/patterns", dependencies=[Depends(require_key)])
def patterns(days: int = Query(7, ge=1, le=90)):
    from modules.cluster_activities import cluster_activities
    df = cluster_activities(days)
    return [
        {
            "cluster": int(c),
            "samples": len(g),
            "avg_hour": round(float(g["hour"].mean()), 1) if "hour" in g else 0.0,
            "top_apps": g["app"].value_counts().head(3).index.tolist(),
        }
        for c, g in df.groupby("cluster")
    ]


DASHBOARD_DIST = resource_root() / "dashboard" / "dist"
if DASHBOARD_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(DASHBOARD_DIST), html=True), name="dashboard")

