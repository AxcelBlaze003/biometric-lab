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

## Option 1: Download the Standalone App (No Python Required)

Download the pre-built application for your operating system from the [**latest release**](https://github.com/AxcelBlaze003/biometric-lab/releases/latest):

- **Windows:** Download `BioMetricLab-Windows.exe`, then double-click it to start the local server and open BioMetricLab in your browser.
- **macOS (Apple Silicon and Intel):** Download `BioMetricLab-macOS.zip`, unzip it, and open `BioMetricLab.app`.
- **Linux (x86_64):** Download `BioMetricLab-Linux`, then run:

  ```bash
  chmod +x BioMetricLab-Linux
  ./BioMetricLab-Linux
  ```

*(Every merge to `main` automatically rebuilds all three platform binaries via GitHub Actions.)*

---

## Option 2: Run from Source (Windows, macOS, or Linux)

Requires **Python 3.10+**. The launcher scripts automatically create an isolated `.venv`, sync `requirements.txt`, start the local HTTP server (`127.0.0.1`), and open your browser.

### Windows

```powershell
git clone https://github.com/AxcelBlaze003/biometric-lab.git
cd biometric-lab
.\startapp.bat
```

### macOS or Linux

```bash
git clone https://github.com/AxcelBlaze003/biometric-lab.git
cd biometric-lab
chmod +x startapp.sh
./startapp.sh
```

For a manual start after setup, activate the virtual environment and run `python app.py`:

```text
Windows:  .venv\Scripts\python.exe app.py
macOS/Linux: .venv/bin/python app.py
```

The server uses a random local port on `127.0.0.1` and opens the browser automatically. Stop the server with `Ctrl+C`.

## Project Architecture

```text
biometric-lab/
├── .github/workflows/
│   └── build-releases.yml      # Automated Windows, macOS & Linux builds on merge to main
├── startapp.bat                # Windows one-click venv setup & launcher
├── startapp.sh                 # macOS / Linux setup & launcher
├── requirements.txt            # fpdf2, pillow
├── app.py                      # Local ThreadingHTTPServer + REST API & auto-browser launch
├── engine.py                   # Pure Python metabolic, macro & goal-adaptive training engine
├── exporters.py                # CSV, PNG (Pillow), and PDF (fpdf2) report generators
├── tests/
│   └── test_app.py             # Engine and CSV export tests
└── ui/
    ├── index.html              # Semantic UI layout + Health Advisory banner
    ├── styles.css              # Dark theme, advisory card & responsive grid styles
    ├── foods.js                # Default food & macro catalog
    └── app.js                  # Frontend state, target-scaling meal builder & fetch API client
```

## Scientific References

- Mifflin MD et al. (1990) — A new predictive equation for resting energy expenditure in healthy individuals. *American Journal of Clinical Nutrition* (PMID: 2305711).
- Morton RW et al. (2018) — A systematic review, meta-analysis and meta-regression of the effect of protein supplementation on resistance training-induced gains in muscle mass and strength in healthy adults. *British Journal of Sports Medicine* (PMID: 28698222).
- Paluch AE et al. (2022) — Daily steps and all-cause mortality: a meta-analysis of 15 international cohorts. *The Lancet Public Health* (PMID: 35247352).
- Longland TM et al. (2016) — Higher compared with lower dietary protein during an energy deficit combined with intense exercise promotes greater lean mass gain and fat mass loss. *American Journal of Clinical Nutrition* (PMID: 26817506).