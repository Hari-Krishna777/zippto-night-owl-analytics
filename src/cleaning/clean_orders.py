"""Reusable cleaning functions for orders.csv."""

import pandas as pd

from src.cleaning.clean_customers import standardize_city


def normalize_created_at_to_ist(df: pd.DataFrame) -> tuple[pd.Series, int]:
    """Convert mixed UTC ('Z') and IST timestamps to timezone-aware IST (Asia/Kolkata).

    Returns (ist_series, utc_row_count).
    """
    raw_ts = df["created_at"].astype(str).str.strip()
    is_utc = raw_ts.str.endswith("Z")
    utc_count = int(is_utc.sum())

    parsed_ist = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns, Asia/Kolkata]")

    if is_utc.any():
        utc_dt = pd.to_datetime(raw_ts.loc[is_utc], utc=True, errors="raise")
        parsed_ist.loc[is_utc] = utc_dt.dt.tz_convert("Asia/Kolkata")

    if (~is_utc).any():
        local_dt = pd.to_datetime(raw_ts.loc[~is_utc], errors="raise")
        parsed_ist.loc[~is_utc] = local_dt.dt.tz_localize("Asia/Kolkata")

    return parsed_ist, utc_count


def clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean orders.csv: normalize timestamps & cities, deduplicate by order_id, remove test orders.

    Retains DELIVERED, REFUNDED, and CANCELLED rows so both delivered KPIs and refund/net-GMV
    analyses remain accurate.
    """
    raw_rows = len(df)
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    # Track UTC timestamp count on raw rows (before deduplication)
    out["created_at_ist"], raw_utc_rows = normalize_created_at_to_ist(out)

    # Standardize text fields before deduplication so cross-system variants match
    out["order_id"] = out["order_id"].astype(str).str.strip()
    out["customer_id"] = out["customer_id"].astype(str).str.strip()
    out["store_id"] = out["store_id"].astype(str).str.strip()
    out["rider_id"] = out["rider_id"].astype(str).str.strip()
    out["city"] = standardize_city(out["city"])
    out["source_system"] = out["source_system"].astype(str).str.strip().str.lower()
    out["status"] = out["status"].astype(str).str.strip().str.upper()
    out["is_test"] = out["is_test"].astype(bool)

    # Exact row duplicates
    exact_dups = int(out.duplicated().sum())
    out = out.drop_duplicates()

    # Cross-system / spelling-variant duplicates sharing the same order_id
    # Prefer 'app' over 'legacy_pos' deterministically
    pre_id_dedup = len(out)
    out = out.sort_values(by=["order_id", "source_system"], ascending=[True, True])
    out = out.drop_duplicates(subset=["order_id"], keep="first")
    cross_system_dups = pre_id_dedup - len(out)
    total_dups_removed = exact_dups + cross_system_dups

    # Exclude internal QA/test orders
    test_mask = out["is_test"] | (out["customer_id"] == "C_TEST_QA")
    test_orders_removed = int(test_mask.sum())
    out = out.loc[~test_mask].copy()

    # Handle promo_code missingness explicitly
    promo_nulls = int(out["promo_code"].isna().sum())
    out["promo_code"] = out["promo_code"].fillna("NONE").astype(str).str.strip().str.upper()

    # Numeric type validation
    for col in ("gmv", "discount", "delivery_fee", "delivered_minutes"):
        out[col] = pd.to_numeric(out[col], errors="raise")
    out["promised_minutes"] = out["promised_minutes"].astype(int)

    # Validate status & financial invariants
    invalid_neg_delivered = int(((out["status"] == "DELIVERED") & (out["gmv"] <= 0)).sum())
    if invalid_neg_delivered > 0:
        raise ValueError(f"Found {invalid_neg_delivered} DELIVERED orders with non-positive GMV")

    delivered_null_mins = int(((out["status"] == "DELIVERED") & out["delivered_minutes"].isna()).sum())
    if delivered_null_mins > 0:
        raise ValueError(f"Found {delivered_null_mins} DELIVERED orders with null delivered_minutes")

    out = out.reset_index(drop=True)

    audit = {
        "dataset": "orders",
        "raw_rows": raw_rows,
        "raw_utc_timestamp_rows": raw_utc_rows,
        "exact_duplicates_removed": exact_dups,
        "cross_system_duplicates_removed": cross_system_dups,
        "total_duplicates_removed": total_dups_removed,
        "test_orders_removed": test_orders_removed,
        "final_rows": len(out),
        "status_breakdown": out["status"].value_counts().to_dict(),
        "promo_code_nulls_filled": promo_nulls,
        "delivered_minutes_nulls_expected_non_delivered": int(out["delivered_minutes"].isna().sum()),
        "transformations": [
            "Converted mixed UTC/IST created_at timestamps to Asia/Kolkata (IST)",
            "Standardized 13 raw city spellings to 4 canonical cities",
            "Removed exact duplicates and cross-system order_id duplicates",
            "Excluded is_test=True and C_TEST_QA rows",
            "Filled missing promo_code with 'NONE'",
        ],
    }
    return out, audit
