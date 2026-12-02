# AI Productivity Tracker

Windows desktop app that tracks which applications you use, sorts the time into
Productivity, Social Media, Entertainment and Other, and gives feedback on your habits.
Built for a professor who wanted to monitor her computer usage and get alerts.
A FastAPI backend and React dashboard add trends, KPIs and forecast alerts.

![Dashboard](docs/dashboard.png)

## How it works

tkinter tracker -> SQLite (WAL) -> FastAPI -> React dashboard

- The tracker samples the foreground window every 5 seconds (Windows only).
- Categories come from the app name; for browsers, from the window title.
  Any app can be recategorized from the dashboard, and the change applies to past data too.
- K-Means (`scikit-learn`) groups activity by hour of day and app frequency (standardized with `StandardScaler`) to surface daily usage patterns.

## KPIs and alerts

- Productivity ratio = productive time / (productive + distracting time)
- Longest focus = longest run of Productivity samples with no other category
- Forecast alert = linear trend over daily totals; warns when a limit is projected
  to be crossed within 3 days. Limit: 120 min/day of Social Media.
- Desktop popup alerts = non-blocking topmost notification in the desktop tracker when continuous Social Media exceeds 120 minutes, or continuous Productivity exceeds 90 minutes (rest reminder).

## Privacy

Window titles stay in the local SQLite database (used for categorizing) and are never
returned by the API. The API requires a key (`x-api-key`). The dashboard is intended for local, single-user use.

## Run it

### Download Windows Release (no Python or Node required)

Download `AIProductivityTracker-Setup.exe` (installer) or `AIProductivityTracker-win64.zip` (portable) from the **Releases** page on GitHub. Your local database and API key are stored in `%LOCALAPPDATA%\AIProductivityTracker\data`.

To publish a new release from GitHub Actions (`.github/workflows/release.yml`):

```powershell
git tag v1.0.0
git push origin v1.0.0
```

### One-click Windows app (from source)

Double-click `start.bat` (or run `.\start.bat` in PowerShell). It sets up `.venv`, builds the React dashboard if needed, auto-generates a local API key in `data/.api_key`, starts the background API server on `http://127.0.0.1:8000`, and opens the desktop tracker. Click **Open Dashboard** in the window to launch the web dashboard pre-authenticated.

### Manual developer setup

```powershell
pip install -r requirements-tracker.txt
python scripts/migrate.py
python scripts/backfill_categories.py
python main.py                                   # tracker + built-in API on port 8000
```

To run the API and Vite dev server separately (for frontend development):

```powershell
$env:TRACKER_API_KEY="changeme"; uvicorn api.main:app --reload
cd dashboard; npm install; npm run dev           # http://localhost:5173
```

Demo data: `python scripts/seed_demo_data.py`, then set `$env:TRACKER_DB="data/demo.db"`.
Tests: `python -m pytest -q`. Docker: `docker compose up --build`.

### Docker notes

- The tracker uses `win32gui`, so it is **Windows-only and runs on the desktop, not in Docker**. Only the API and dashboard are containerized.
- SQLite in WAL mode on a Docker Desktop volume from Windows can cause lock errors. If that happens, run the API natively and keep Docker as the reproducible setup (the demo database works fine either way).

## Performance

Indexing `timestamp` (`idx_act_ts`) cut a 7-day summary query from ~156.1 ms (`SCAN activities`) to ~103.1 ms (`SEARCH activities USING INDEX idx_act_ts`) on 1M synthetic rows (`scripts/benchmark.py`).

## Limitations

Windows only. Categories are keyword-based and need tuning per user.
The forecast is a simple linear trend, and today's partial total lowers it slightly.
K-Means clustering surfaces usage patterns by hour and app frequency; it does not assign app categories.
