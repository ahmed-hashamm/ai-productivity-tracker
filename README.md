# AI Productivity Tracker

Windows desktop app that tracks which applications you use, sorts the time into
Productivity, Social Media, Entertainment and Other, and gives feedback on your habits.
Built for a professor who wanted to monitor her computer usage and get alerts.
A FastAPI backend and React dashboard add trends, KPIs and forecast alerts.

![Dashboard](docs/dashboard.png)
![Dashboard Charts](docs/charts.png)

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

## Installation & Usage (Step-by-Step)

### Option 1: Download & Install (Recommended — no Python or Node.js required)

1. **Download**: Go to the [Releases](https://github.com/ahmed-hashamm/ai-productivity-tracker/releases) page on GitHub and download either:
   - **`AIProductivityTracker-Setup.exe`** (Windows installer with Start Menu & Desktop shortcuts), or
   - **`AIProductivityTracker-win64.zip`** (portable version — just unzip anywhere).
2. **Install & Launch**:
   - If using the installer, run `AIProductivityTracker-Setup.exe`, follow the setup wizard, and launch **AI Productivity Tracker** from the Start Menu or Desktop shortcut.
   - If using the portable zip, extract the folder and double-click `AIProductivityTracker.exe`.
3. **Track Automatically**: Leave the desktop window open while you work. It samples your active window every 5 seconds and stores data locally in `%LOCALAPPDATA%\AIProductivityTracker\data\productivity.db`.
4. **Open the Web Dashboard**: Click **Open Dashboard** in the top-right corner of the desktop window. Your browser opens `http://127.0.0.1:8000/` already signed in (an API key is auto-generated for you in `%LOCALAPPDATA%\AIProductivityTracker\data\.api_key`).
5. **Explore & Customize**:
   - Switch between **24 hours**, **7 days**, and **30 days** to inspect KPIs, category distribution, daily trends, and usage patterns.
   - Use the dropdown in **Top Applications** to recategorize any app across all past and future sessions.
   - If you spend **120+ continuous minutes** on Social Media or **90+ continuous minutes** working without a break, an on-screen desktop alert will remind you to pause or take a rest.

### Option 2: Run from Source (Windows)

1. **Clone the repository**:
   ```powershell
   git clone https://github.com/ahmed-hashamm/ai-productivity-tracker.git
   cd ai-productivity-tracker
   ```
2. **Launch with one click**:
   Double-click `start.bat` (or run `.\start.bat` in PowerShell). It automatically creates `.venv`, installs dependencies, builds the React dashboard, starts the background API server, and opens the desktop tracker.
3. **Click Open Dashboard** in the desktop window to view the web UI.

<details>
<summary>Manual developer setup, demo data, Docker, and building releases</summary>

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-tracker.txt
python scripts/migrate.py
python scripts/backfill_categories.py
python main.py                                   # tracker + built-in API on port 8000
```

Run the API and Vite dev server separately for frontend development:

```powershell
$env:TRACKER_API_KEY="changeme"; uvicorn api.main:app --reload
cd dashboard; npm install; npm run dev           # http://localhost:5173
```

- **Demo data**: `python scripts/seed_demo_data.py`, then set `$env:TRACKER_DB="data/demo.db"`.
- **Tests**: `python -m pytest -q`.
- **Build Windows release locally**: `.\scripts\build_release.ps1` (or push a `v*` tag to trigger `.github/workflows/release.yml`).
- **Docker**: `docker compose up --build` (Note: the `win32gui` desktop tracker is Windows-only and runs on the desktop, not in Docker; SQLite WAL on mounted Windows volumes can cause lock errors, so native execution is recommended on Windows).

</details>

## Performance

Indexing `timestamp` (`idx_act_ts`) cut a 7-day summary query from ~156.1 ms (`SCAN activities`) to ~103.1 ms (`SEARCH activities USING INDEX idx_act_ts`) on 1M synthetic rows (`scripts/benchmark.py`).

## Limitations

Windows only. Categories are keyword-based and need tuning per user.
The forecast is a simple linear trend, and today's partial total lowers it slightly.
K-Means clustering surfaces usage patterns by hour and app frequency; it does not assign app categories.
