#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] Python 3 is not installed. Please install Python 3 first."
  exit 1
fi

if [ ! -d ".venv" ]; then
  echo "[SETUP] Creating isolated Python environment..."
  python3 -m venv .venv
fi

if ! cmp -s requirements.txt .venv/installed_reqs.txt; then
  echo "[SETUP] Installing/updating dependencies..."
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/pip install -r requirements.txt
  cp requirements.txt .venv/installed_reqs.txt
fi

echo "[LAUNCH] Starting BioMetricLab..."
.venv/bin/python app.py