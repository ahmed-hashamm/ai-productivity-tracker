# AI Productivity Tracker — In-Depth Project Overview

## 1. What the Project Is

**AI Productivity Tracker** is a privacy-first **Windows desktop activity monitor and personal analytics dashboard**.

It runs quietly on a user's Windows PC, records which application and window are currently in focus every 5 seconds, classifies that time into **Productivity**, **Social Media**, **Entertainment**, or **Other**, and turns raw usage into:
- **Live desktop feedback & on-screen alerts** (including a **2-hour continuous Social Media limit** alert and a **90-minute continuous work rest reminder**).
- **A local web dashboard** with KPIs, category breakdowns, 7/30-day trends, editable app rules, trend-based forecast alerts, and **K-Means usage pattern clusters**.

**Key privacy design:** Raw window titles (such as document names or browser tabs) are stored only in the user's local SQLite database so browser time can be categorized accurately—they are **never returned by the REST API or exposed to the web UI**.

---

## 2. Technology Stack — What, Purpose & Why

| Layer | Technology | Purpose | Why It Was Chosen |
|---|---|---|---|
| **Window Capture** | `pywin32` (`win32gui`, `win32process`) + `psutil` | Reads the active Windows foreground window title and resolves its `.exe` process name (`modules/activity_monitor.py`). | Direct access to the Win32 foreground window API with minimal CPU overhead every 5 seconds. |
| **Desktop GUI & Alerts** | Python `tkinter` + `winsound` | Renders the live monitor window, embeds the API server, and shows non-blocking always-on-top desktop alert popups (`main.py`). | Built into Python (zero extra GUI runtime), lightweight, and works natively on Windows. |
| **Categorization** | Rule-based classifier (`modules/categorizer.py`) | Maps desktop `.exe` apps by name and browser tabs (`chrome.exe`, `msedge.exe`, `firefox.exe`, `opera.exe`, `brave.exe`) by window-title keywords. | Deterministic, instant, and transparent—fixing the original bug where all browsers were mislabeled as Social Media. |
| **Storage** | SQLite with **WAL mode** + indexes | Stores 5-second activity samples (`activities`) and dashboard category overrides (`category_rules`) (`modules/data_handler.py`). | Zero-config single-file local DB; **WAL** lets the tracker write while FastAPI reads concurrently; indexing `timestamp` cut a 7-day 1M-row query from ~156.1 ms (`SCAN`) to ~103.1 ms (`SEARCH USING INDEX`). |
| **Backend API** | **FastAPI** + **Uvicorn** + **NumPy** | Serves analytics endpoints (`/kpis`, `/usage/*`, `/alerts`, `/patterns`, `PUT /rules`) and static dashboard files, protected by `x-api-key` (`api/main.py`, `api/analytics.py`). | Fast, typed Python API with automatic Swagger docs (`/docs`), `secrets.compare_digest` key auth, and `np.polyfit` for 3-day linear trend forecasting. |
| **AI / ML Patterns** | `pandas` + `scikit-learn` (`StandardScaler`, `KMeans`) | Groups activity by **hour of day** and **app frequency** into usage clusters (`modules/cluster_activities.py`). | Standardizing features gives hour and frequency equal weight, and `random_state=42` makes cluster labels reproducible. |
| **Web Dashboard** | **React 19** + **Vite 6** + **Recharts** | Interactive dark/light telemetry dashboard with KPIs, donut/stacked-bar charts, editable app rules, and pattern cards (`dashboard/src/`). | Fast build into static files (`dashboard/dist/`) that FastAPI serves directly—so end users don't need Node.js. |
| **Testing & CI** | `pytest` + `httpx` + GitHub Actions | 24 automated unit & API tests (`tests/`) and Linux CI checks (`.github/workflows/ci.yml`). | Verifies categorization, 5s sampling math, rule overrides, alerts, auth, and that window titles never leak. |
| **Packaging & Distribution** | **PyInstaller** + **Inno Setup** + GitHub Releases | Bundles Python, FastAPI, ML libs, and `dashboard/dist` into `AIProductivityTracker.exe`, a portable `.zip`, and `AIProductivityTracker-Setup.exe` (`AIProductivityTracker.spec`, `installer.iss`, `.github/workflows/release.yml`). | End users can install and run everything with zero Python or Node.js setup. |
| **Containerization** | Docker + Docker Compose | Optional reproducible setup for the API + Nginx dashboard (`Dockerfile`, `dashboard/Dockerfile`, `docker-compose.yml`). | Useful for portable API/dashboard testing (the Win32 tracker itself runs natively on Windows). |

---

## 3. How It Was Built (Step-by-Step)

1. **Tracker hardening & DB migration**: Wrapped `get_active_window()` in `try/except`, added `modules/categorizer.py`, enabled SQLite WAL mode + indexes (`idx_act_ts`, `idx_act_app`), and migrated/backfilled existing rows (`scripts/migrate.py`, `scripts/backfill_categories.py`).
2. **Analytics & FastAPI backend**: Built `api/db.py` (read-only query connections + write connection for rules), `api/auth.py` (constant-time `x-api-key` + auto-generated `.api_key`), `api/analytics.py` (KPIs, focus streaks, trend forecasts), and `api/main.py` (serving both JSON endpoints and `dashboard/dist/`).
3. **Demo data & benchmark**: Added `scripts/seed_demo_data.py` (14-day synthetic DB for testing) and `scripts/benchmark.py` (1M-row index benchmark).
4. **React dashboard & unified UI**: Built the Recharts dashboard, generated a custom SVG/ICO favicon set (`dashboard/public/`), and styled both the React dashboard and the tkinter desktop app in a unified obsidian-slate telemetry theme.
5. **Desktop alerts & one-click UX**: Embedded Uvicorn inside `main.py`, added **Open Dashboard** (passing the key securely via `#key=` URL fragment), **Copy API Key**, and bottom-right desktop popup alerts for 120-minute continuous Social Media and 90-minute continuous Productivity.
6. **Testing & Windows Release pipeline**: Wrote 24 pytest tests, configured PyInstaller + Inno Setup (`modules/paths.py` separating bundled `_MEIPASS` assets from `%LOCALAPPDATA%\AIProductivityTracker\data`), and pushed `main` + `v1.0.0` to GitHub.

---

## 4. The Working Process / Runtime Cycle

Every time the app runs, the full cycle works like this:

```text
[Every 5s] main.py -> get_active_window() (Win32 process + title)
                          │
                          ▼
               categorize(app, title)
         (browser -> title keywords; else -> app name)
                          │
                          ▼
         INSERT INTO activities (SQLite WAL)
                          │
        ┌─────────────────┴─────────────────┐
        ▼                                   ▼
[Live Desktop Guardrails]          [Embedded FastAPI :8000]
current_streak(last 12h)           JOIN category_rules (overrides)
- Social >= 120m -> Red Popup      - /kpis, /usage/*, /alerts
- Work   >=  90m -> Rest Popup     - /patterns (K-Means on hour & freq)
                                   - PUT /rules (updates past & future)
                                            │
                                            ▼
                                   [React Dashboard]
                              (served from / at 127.0.0.1:8000)
```

1. **Startup**: `main.py` initializes/migrates SQLite, loads or creates `.api_key`, starts the background FastAPI server on `127.0.0.1:8000`, and starts the 5-second monitor thread.
2. **Sampling**: Each 5-second sample equals 5 seconds of usage. Browser windows are split by title keywords (e.g., `GitHub` -> Productivity, `YouTube` -> Entertainment, `Instagram` -> Social Media).
3. **Continuous Alert Check**: After each insert, `_check_desktop_alerts()` checks the unbroken trailing streak (resetting if you switch categories or pause `> 30s`). Crossing **120 min** of continuous Social Media or **90 min** of continuous Productivity triggers a one-time, non-blocking popup until you take a break.
4. **Dashboard Sync & Rule Overrides**: Clicking **Open Dashboard** opens `http://127.0.0.1:8000/#key=...`, stores the key in `sessionStorage`, strips it from the URL, and refreshes charts every 60 seconds. Changing an app's category in **Top Applications** writes to `category_rules`, immediately recalculating both past and future analytics via `COALESCE(r.category, a.category, 'Other')`.

---

## 5. How a User Can Use It

### Option 1: Download & Install from GitHub Releases (Recommended — Windows)
1. Go to the **Releases** page on GitHub (`ahmed-hashamm/ai-productivity-tracker`) and download **`AIProductivityTracker-Setup.exe`** (installer) or **`AIProductivityTracker-win64.zip`** (portable).
2. Run the installer (or unzip and double-click `AIProductivityTracker.exe`).
3. Leave the desktop window open while you work; your data is saved locally in `%LOCALAPPDATA%\AIProductivityTracker\data\productivity.db`.
4. Click **Open Dashboard** in the top-right corner of the desktop window to view your KPIs, charts, alerts, and usage patterns—no terminal or manual API key typing required.

### Option 2: Run from Source (Developers)
- Double-click `start.bat` (creates `.venv`, installs dependencies, builds the dashboard if needed, and launches `main.py`), or run `.\.venv\Scripts\python.exe -m pytest -q` to run the test suite.
