# BioMetricLab

A lightweight, offline-first, cross-platform fitness and nutrition planner that runs locally in your default web browser, backed by peer-reviewed clinical research and one-click **CSV, PNG, and PDF** report exports.

---

## Features

- **Real-Time Metabolic Engine (`engine.py`):** Computes Resting Metabolic Rate (Mifflin-St Jeor), Total Daily Energy Expenditure (TDEE), goal-adjusted calorie targets (*Body Recomposition*, *Fat Loss*, *Lean Muscle Gain*, *Maintenance*), bodyweight-scaled protein/carb/fat splits, and daily NEAT step goals.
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
git clone [https://github.com/](https://github.com/)AxcelBlaze003/biometric-lab.git
cd biometric-lab
.\startapp.bat
```
---
### Scientific References
* Mifflin MD et al. (1990) — A new predictive equation for resting energy expenditure in healthy individuals. American Journal of Clinical Nutrition (PMID: 2305711).

* Morton RW et al. (2018) — A systematic review, meta-analysis and meta-regression of the effect of protein supplementation on resistance training-induced gains in muscle mass and strength in healthy adults. British Journal of Sports Medicine (PMID: 28698222).

* Paluch AE et al. (2022) — Daily steps and all-cause mortality: a meta-analysis of 15 international cohorts. The Lancet Public Health (PMID: 35247352).

* Longland TM et al. (2016) — Higher compared with lower dietary protein during an energy deficit combined with intense exercise promotes greater lean mass gain and fat mass loss. American Journal of Clinical Nutrition (PMID: 26817506).