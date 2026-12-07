@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python 3 was not found in PATH.
    echo Install Python 3 from https://www.python.org/downloads/ and check "Add Python to PATH".
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [SETUP] Creating isolated Python environment...
    python -m venv .venv
)

fc /b requirements.txt .venv\installed_reqs.txt >nul 2>nul
if %errorlevel% neq 0 (
    echo [SETUP] Installing/updating dependencies...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\pip.exe" install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Dependency installation failed.
        pause
        exit /b 1
    )
    copy /y requirements.txt .venv\installed_reqs.txt >nul
)

echo [LAUNCH] Starting BioMetricLab...
".venv\Scripts\python.exe" app.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Application crashed. See error details above.
    pause
)