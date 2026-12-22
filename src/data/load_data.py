"""Reusable data loading utilities for ZippTo Night Owl Analytics."""

import json
import pandas as pd

from src.config import COST_SHEET_PATH, RAW_FILES


def load_raw_dataset(name: str) -> pd.DataFrame:
    """Load a raw CSV dataset by its logical key in config.RAW_FILES."""
    if name not in RAW_FILES:
        valid = ", ".join(sorted(RAW_FILES.keys()))
        raise ValueError(f"Unknown dataset '{name}'. Valid options: {valid}")
    path = RAW_FILES[name]
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    return pd.read_csv(path)


def load_all_raw_datasets() -> dict[str, pd.DataFrame]:
    """Load all available raw CSV datasets into a dictionary."""
    return {name: pd.read_csv(path) for name, path in RAW_FILES.items() if path.exists()}


def load_cost_sheet() -> dict:
    """Load cost assumptions from cost_sheet.json."""
    if not COST_SHEET_PATH.exists():
        raise FileNotFoundError(f"Cost sheet not found: {COST_SHEET_PATH}")
    return json.loads(COST_SHEET_PATH.read_text(encoding="utf-8"))
