"""Reusable cleaning functions for customers.csv."""

import pandas as pd

from src.config import CITY_CANONICAL_MAP


def standardize_city(series: pd.Series) -> pd.Series:
    """Normalize city strings by trimming whitespace, lowercasing, and mapping aliases."""
    cleaned = series.astype(str).str.strip().str.lower()
    return cleaned.map(CITY_CANONICAL_MAP).fillna(series.astype(str).str.strip())


def clean_customers(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean customers dataset and return (cleaned_df, audit_log)."""
    raw_rows = len(df)
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    exact_dups = int(out.duplicated().sum())
    if exact_dups > 0:
        out = out.drop_duplicates()

    out["customer_id"] = out["customer_id"].astype(str).str.strip()
    out["city"] = standardize_city(out["city"])
    out["signup_date"] = pd.to_datetime(out["signup_date"], format="%Y-%m-%d", errors="raise")

    # Validate PK uniqueness
    if out["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer_id found in customers.csv")

    audit = {
        "dataset": "customers",
        "raw_rows": raw_rows,
        "final_rows": len(out),
        "exact_duplicates_removed": exact_dups,
        "nulls_remaining": int(out.isna().sum().sum()),
        "transformations": [
            "Standardized city names",
            "Parsed signup_date to datetime64[ns]",
            "Validated customer_id uniqueness",
        ],
    }
    return out, audit
