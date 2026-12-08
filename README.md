# BioMetricLab

A lightweight, offline-first, cross-platform fitness and nutrition planner that runs locally in your default web browser, backed by peer-reviewed clinical research and one-click **CSV, PNG, and PDF** report exports.

> **Health & Medical Advisory:** BioMetricLab is intended strictly for **general informational, educational, and fitness planning purposes only** and is **not for medical use**. It does not provide medical advice, clinical diagnosis, or treatment. Always consult a qualified physician or registered dietitian before starting any new nutrition plan, calorie restriction/surplus, or exercise regimen—particularly if you have pre-existing medical conditions, injuries, or metabolic concerns.

---

## Features

- **Real-Time Metabolic Engine (`engine.py`):** Computes Resting Metabolic Rate (Mifflin-St Jeor), Total Daily Energy Expenditure (TDEE), goal-adjusted calorie targets (*Body Recomposition*, *Fat Loss*, *Lean Muscle Gain*, *Maintenance*), bodyweight-scaled protein/carb/fat splits, and daily NEAT step goals.
- **Goal-Adaptive Training & Activity Splits (`engine.py`):** Dynamically adjusts workout split recommendations, volume, conditioning frequency, and step targets based on your chosen goal.
- **Smart Macro Meal Builder (`ui/app.js`):**
  - Supports **Non-Vegetarian**, **Eggetarian**, and **Vegetarian** preferences with Indian and global whole-food staples, custom food creation, and persistent local state (`localStorage`).
  - **Auto-Build Sample Day:** Dynamically scales portions (including quarter-serving precision) to hit your exact daily calorie and protein targets.
  - **Active-First Sorting & Remaining Readouts:** Pins selected meals to the top with scaled macro breakdowns and displays remaining calories/macros in real time.
- **One-Click File Exports (`exporters.py`):** Download your personalized blueprint and logged meal plan directly from the browser in three formats:
  - **CSV Spreadsheet (`.csv`)**
  - **High-Resolution Summary Card (`.png`)**
  - **Formatted Multi-Section Report (`.pdf`)**
- **Peer-Reviewed Evidence Tab:** Includes direct `PubMed` citations for the metabolic equations, protein thresholds, and daily step targets used in the calculations.

---

## Option 1: Download Standalone App (No Python Required)

Download the pre-built executable for your operating system from the [**Latest Release**](../../releases/latest):

- **Windows:** [`BioMetricLab-Windows.exe`](../../releases/latest/download/BioMetricLab-Windows.exe) — Double-click to start the local server and open BioMetricLab in your browser.
- **macOS (Apple Silicon & Intel):** [`BioMetricLab-macOS.zip`](../../releases/latest/download/BioMetricLab-macOS.zip) — Unzip and open `BioMetricLab.app`.
- **Linux (x86_64):** [`BioMetricLab-Linux`](../../releases/latest/download/BioMetricLab-Linux) — Run `chmod +x BioMetricLab-Linux && ./BioMetricLab-Linux`.

*(Every merge to `main` automatically rebuilds all three platform binaries via GitHub Actions.)*

---

## Option 2: Clone & Run from Source (Windows / macOS / Linux)

Requires **Python 3.10+**. The launcher scripts automatically create an isolated `.venv`, sync `requirements.txt`, start the local HTTP server (`127.0.0.1`), and open your browser.

### Windows
```powershell
git clone [https://github.com/](https://github.com/)<your-username>/<your-repo>.git
cd <your-repo>
.\startapp.bat