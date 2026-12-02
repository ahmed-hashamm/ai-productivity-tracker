@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    python -m venv .venv
    .venv\Scripts\python.exe -m pip install --upgrade pip
    .venv\Scripts\python.exe -m pip install -r requirements-tracker.txt
)

if not exist "dashboard\dist\index.html" (
    where npm >nul 2>nul
    if %errorlevel%==0 (
        echo Building web dashboard...
        pushd dashboard
        call npm ci
        call npm run build
        popd
    )
)

echo Starting AI Productivity Tracker...
.venv\Scripts\python.exe main.py
