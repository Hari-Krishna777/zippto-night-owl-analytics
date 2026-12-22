# ZippTo Night Owl Analytics

End-to-end business analytics project evaluating whether ZippTo should **continue, expand, modify, or discontinue** midnight grocery delivery (12:00 AM – 4:00 AM IST).

## Business Objective
Provide ZippTo's CFO with an evidence-based recommendation grounded in demand, unit economics, delivery operations, customer repeat behaviour, and the night free-delivery experiment.

- **Analysis Window:** 16 weeks starting **3 August 2026**
- **Night Delivery Window:** **00:00 – 04:00 IST** (launched **28 September 2026, 00:00 IST**)
- **Primary Reference Files:** `questions.md`, `cost_sheet.json`, `docs/dataset_readme.md`

## Tech Stack
- **Data Processing & Analysis:** Python, Pandas, NumPy, SciPy
- **Visualization (EDA):** Matplotlib, Seaborn
- **Database & BI (Upcoming):** PostgreSQL, SQL, Power BI
- **Testing & Version Control:** Pytest, Git, GitHub

## Repository Structure
```text
zippto-night-owl-analytics/
├── data/
│   ├── raw_data/          # Raw source files (gitignored; kept locally only)
│   └── processed/         # Cleaned analytical outputs (gitignored)
├── docs/                  # Dataset notes, data dictionary, business & KPI docs
├── notebooks/             # Exploration, cleaning, unit economics, experiment notebooks
├── src/
│   ├── data/              # Data loading, cleaning, and validation modules
│   └── analytics/         # Revenue, unit economics, and experiment modules
├── sql/                   # PostgreSQL schema and 12 business question queries
├── powerbi/
│   └── screenshots/       # Dashboard exports and visuals
├── reports/               # Inventory, data quality, and CFO executive reports
├── tests/                 # Automated data quality and unit economics tests
├── cost_sheet.json        # Cost and margin parameter sheet
├── questions.md           # 12 official business questions and definitions
├── requirements.txt       # Python dependencies
├── .gitignore
└── README.md
```

## Setup (Local)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> **Note:** Raw datasets in `data/raw_data/` are excluded from version control and must be placed locally before running the pipeline.

## Project Roadmap
- [x] **Day 1 — Module 1:** Project Initialization
- [x] **Day 1 — Modules 2–5:** Dataset Inventory, EDA, Business Understanding & KPI Dictionary
- [ ] **Day 2:** Data Cleaning, Integration, Feature Engineering & Store-Night Calendar
- [ ] **Day 3:** PostgreSQL Schema & 12 Analytical SQL Queries
- [ ] **Day 4:** Unit Economics, Experiment Evaluation & Scenario Analysis
- [ ] **Day 5:** Power BI Dashboard & Final CFO Report
