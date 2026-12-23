"""Feature engineering pipeline for ZippTo Night Owl Analytics."""

import numpy as np
import pandas as pd

from src.config import ANALYTICAL_DATA_DIR, LAUNCH_TIMESTAMP_IST, NIGHT_HOURS
from src.data.load_data import load_cost_sheet


def categorize_time_of_day(hour: int) -> str:
    """Map IST hour (0-23) to a readable time-of-day bucket."""
    if hour in NIGHT_HOURS:
        return "Night (00-04)"
    if 4 <= hour < 12:
        return "Morning (04-12)"
    if 12 <= hour < 17:
        return "Afternoon (12-17)"
    if 17 <= hour < 21:
        return "Evening (17-21)"
    return "Late Evening (21-24)"


def engineer_features(df: pd.DataFrame, cost_sheet: dict) -> pd.DataFrame:
    """Add temporal, financial, customer, and operational features to integrated orders."""
    out = df.copy()
    out["created_at_ist"] = pd.to_datetime(out["created_at_ist"])
    out["signup_date"] = pd.to_datetime(out["signup_date"])

    # 1. Temporal features (IST)
    launch_ts = pd.Timestamp(LAUNCH_TIMESTAMP_IST)
    project_start = pd.Timestamp("2026-08-03 00:00:00+05:30")

    out["order_date"] = out["created_at_ist"].dt.date
    out["order_hour"] = out["created_at_ist"].dt.hour
    out["day_of_week"] = out["created_at_ist"].dt.day_name()
    out["month"] = out["created_at_ist"].dt.strftime("%Y-%m")
    out["is_weekend"] = out["created_at_ist"].dt.day_of_week >= 5
    out["is_night"] = out["order_hour"].isin(NIGHT_HOURS)
    out["is_since_launch"] = out["created_at_ist"] >= launch_ts
    out["order_week"] = ((out["created_at_ist"] - project_start).dt.days // 7) + 1
    out["time_of_day_category"] = out["order_hour"].map(categorize_time_of_day)

    # 2. Order & financial features
    is_delivered = out["status"] == "DELIVERED"
    margin = float(cost_sheet["gross_margin_on_goods"])
    pkg_cost = float(cost_sheet["packaging_cost_per_order"])

    out["net_goods_value"] = out["gmv"] - out["discount"]
    out["net_revenue"] = np.where(
        is_delivered,
        margin * (out["gmv"] - out["discount"]) + out["delivery_fee"],
        0.0,
    )
    out["packaging_cost"] = np.where(is_delivered, pkg_cost, 0.0)
    out["rider_cost"] = np.where(is_delivered, out["rider_cost_per_order"], 0.0)

    # 3. Operational delivery features
    out["delivery_duration"] = out["delivered_minutes"]
    out["delivery_delay_minutes"] = out["delivered_minutes"] - out["promised_minutes"]
    out["is_on_time"] = np.where(
        is_delivered,
        out["delivered_minutes"] <= out["promised_minutes"],
        pd.NA,
    )
    out["delivery_performance_category"] = np.where(
        ~is_delivered,
        "Not Delivered",
        np.where(out["delivered_minutes"] <= out["promised_minutes"], "On-Time", "Delayed"),
    )
    status_map = {"DELIVERED": "Fulfilled", "REFUNDED": "Refunded", "CANCELLED": "Cancelled"}
    out["order_status_category"] = out["status"].map(status_map).fillna("Other")

    # 4. Customer features
    order_dt_naive = out["created_at_ist"].dt.tz_localize(None).dt.normalize()
    out["customer_tenure_days"] = (order_dt_naive - out["signup_date"]).dt.days

    delivered_counts = (
        out.loc[is_delivered]
        .groupby("customer_id")["order_id"]
        .nunique()
        .rename("customer_delivered_order_count")
    )
    out = out.merge(delivered_counts, on="customer_id", how="left")
    out["customer_delivered_order_count"] = out["customer_delivered_order_count"].fillna(0).astype(int)
    out["is_repeat_customer"] = out["customer_delivered_order_count"] >= 2
    out["customer_activity_category"] = np.select(
        [
            out["customer_delivered_order_count"] == 0,
            out["customer_delivered_order_count"] == 1,
            out["customer_delivered_order_count"].between(2, 5),
        ],
        ["No Delivered Orders", "One-Time", "Repeat (2-5)"],
        default="Loyal (6+)",
    )

    return out


def main() -> None:
    """Load orders_integrated.csv, engineer features, and save orders_features.csv."""
    in_path = ANALYTICAL_DATA_DIR / "orders_integrated.csv"
    out_path = ANALYTICAL_DATA_DIR / "orders_features.csv"

    df = pd.read_csv(in_path)
    cost_sheet = load_cost_sheet()
    featured = engineer_features(df, cost_sheet)
    featured.to_csv(out_path, index=False)
    print(f"[FEATURES] orders_features.csv: {len(featured):,} rows x {featured.shape[1]} cols")


if __name__ == "__main__":
    main()
