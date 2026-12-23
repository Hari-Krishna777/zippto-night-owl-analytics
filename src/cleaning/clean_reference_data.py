"""Reusable cleaning functions for stores, riders, cost_rider_by_hour, and experiment_assignment."""

import pandas as pd

from src.cleaning.clean_customers import standardize_city


def clean_stores(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean stores.csv and validate store_id uniqueness."""
    raw_rows = len(df)
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    exact_dups = int(out.duplicated().sum())
    out = out.drop_duplicates()
    out["store_id"] = out["store_id"].astype(str).str.strip()
    out["city"] = standardize_city(out["city"])
    out["night_enabled"] = out["night_enabled"].astype(bool)

    if out["store_id"].duplicated().any():
        raise ValueError("Duplicate store_id found in stores.csv")

    return out, {
        "dataset": "stores",
        "raw_rows": raw_rows,
        "final_rows": len(out),
        "exact_duplicates_removed": exact_dups,
        "nulls_remaining": int(out.isna().sum().sum()),
        "transformations": ["Standardized city names", "Cast night_enabled to bool"],
    }


def clean_riders(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean riders.csv and validate rider_id uniqueness."""
    raw_rows = len(df)
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    exact_dups = int(out.duplicated().sum())
    out = out.drop_duplicates()
    out["rider_id"] = out["rider_id"].astype(str).str.strip()
    out["city"] = standardize_city(out["city"])

    if out["rider_id"].duplicated().any():
        raise ValueError("Duplicate rider_id found in riders.csv")

    return out, {
        "dataset": "riders",
        "raw_rows": raw_rows,
        "final_rows": len(out),
        "exact_duplicates_removed": exact_dups,
        "nulls_remaining": int(out.isna().sum().sum()),
        "transformations": ["Standardized city names", "Validated rider_id uniqueness"],
    }


def clean_cost_rider_by_hour(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean cost_rider_by_hour.csv and validate 0-23 hour coverage."""
    raw_rows = len(df)
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    exact_dups = int(out.duplicated().sum())
    out = out.drop_duplicates()
    out["hour"] = out["hour"].astype(int)
    out["rider_cost_per_order"] = out["rider_cost_per_order"].astype(float)

    if set(out["hour"]) != set(range(24)):
        raise ValueError("cost_rider_by_hour must cover all hours 0-23")
    if (out["rider_cost_per_order"] < 0).any():
        raise ValueError("Negative rider_cost_per_order found")

    return out, {
        "dataset": "cost_rider_by_hour",
        "raw_rows": raw_rows,
        "final_rows": len(out),
        "exact_duplicates_removed": exact_dups,
        "nulls_remaining": int(out.isna().sum().sum()),
        "transformations": ["Validated hours 0-23 and non-negative rider costs"],
    }


def clean_experiment_assignment(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean experiment_assignment.csv and validate customer_id uniqueness."""
    raw_rows = len(df)
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    exact_dups = int(out.duplicated().sum())
    out = out.drop_duplicates()
    out["customer_id"] = out["customer_id"].astype(str).str.strip()
    out["experiment_group"] = out["experiment_group"].astype(str).str.strip().str.lower()
    out["assigned_at"] = pd.to_datetime(out["assigned_at"], format="%Y-%m-%d", errors="raise")

    if out["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer_id found in experiment_assignment.csv")

    return out, {
        "dataset": "experiment_assignment",
        "raw_rows": raw_rows,
        "final_rows": len(out),
        "exact_duplicates_removed": exact_dups,
        "nulls_remaining": int(out.isna().sum().sum()),
        "transformations": [
            "Normalized experiment_group casing",
            "Parsed assigned_at to datetime64[ns]",
        ],
    }
