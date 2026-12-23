"""Project-wide configuration and relative path definitions."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw_data"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
ANALYTICAL_DATA_DIR = DATA_DIR / "analytical"
REPORTS_DIR = PROJECT_ROOT / "reports"
DOCS_DIR = PROJECT_ROOT / "docs"

COST_SHEET_PATH = PROJECT_ROOT / "cost_sheet.json"

RAW_FILES = {
    "orders": RAW_DATA_DIR / "orders.csv",
    "customers": RAW_DATA_DIR / "customers.csv",
    "stores": RAW_DATA_DIR / "stores.csv",
    "riders": RAW_DATA_DIR / "riders.csv",
    "cost_rider_by_hour": RAW_DATA_DIR / "cost_rider_by_hour.csv",
    "experiment_assignment": RAW_DATA_DIR / "experiment_assignment.csv",
}

LAUNCH_TIMESTAMP_IST = "2026-09-28 00:00:00+05:30"
NIGHT_HOURS = (0, 1, 2, 3)

CITY_CANONICAL_MAP = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}
