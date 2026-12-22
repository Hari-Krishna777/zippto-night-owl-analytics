"""Project-wide configuration and relative path definitions."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw_data"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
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
