"""Generate a complete store-night calendar including zero-order nights since launch."""

import pandas as pd

from src.config import ANALYTICAL_DATA_DIR, PROCESSED_DATA_DIR
from src.data.load_data import load_cost_sheet


def build_store_night_calendar(
    orders_df: pd.DataFrame,
    stores_df: pd.DataFrame,
    cost_sheet: dict,
    launch_date: str = "2026-09-28",
) -> pd.DataFrame:
    """Create a full (store_id x night_date) calendar for night-enabled stores since launch."""
    night_stores = stores_df.loc[stores_df["night_enabled"] == True, ["store_id", "city", "night_enabled"]].copy()  # noqa: E712
    orders_df = orders_df.copy()
    orders_df["order_date"] = pd.to_datetime(orders_df["order_date"]).dt.date

    start_dt = pd.to_datetime(launch_date).date()
    end_dt = orders_df["order_date"].max()
    all_dates = pd.date_range(start=start_dt, end=end_dt, freq="D").date

    # Cartesian product of night-enabled stores x every night since launch
    calendar = night_stores.assign(_key=1).merge(
        pd.DataFrame({"night_date": all_dates, "_key": 1}),
        on="_key",
        how="inner",
    ).drop(columns=["_key"])

    # Aggregate delivered night orders per store-night since launch
    night_delivered = orders_df.loc[
        (orders_df["status"] == "DELIVERED")
        & (orders_df["is_night"] == True)  # noqa: E712
        & (orders_df["order_date"] >= start_dt)
    ]

    agg = (
        night_delivered.groupby(["store_id", "order_date"], as_index=False)
        .agg(
            night_delivered_orders=("order_id", "nunique"),
            night_gmv=("gmv", "sum"),
            night_discount=("discount", "sum"),
            night_delivery_fee=("delivery_fee", "sum"),
            night_net_revenue=("net_revenue", "sum"),
            night_rider_cost=("rider_cost", "sum"),
            night_packaging_cost=("packaging_cost", "sum"),
        )
        .rename(columns={"order_date": "night_date"})
    )

    cal = calendar.merge(agg, on=["store_id", "night_date"], how="left", validate="1:1")

    zero_fill_cols = [
        "night_delivered_orders",
        "night_gmv",
        "night_discount",
        "night_delivery_fee",
        "night_net_revenue",
        "night_rider_cost",
        "night_packaging_cost",
    ]
    for col in zero_fill_cols:
        cal[col] = cal[col].fillna(0.0)
    cal["night_delivered_orders"] = cal["night_delivered_orders"].astype(int)

    fixed_cost = float(cost_sheet["night_store_cost_per_store_per_night_inr"])
    cal["night_store_cost"] = fixed_cost
    cal["is_zero_order_night"] = cal["night_delivered_orders"] == 0
    cal["night_contribution_profit"] = (
        cal["night_net_revenue"]
        - cal["night_rider_cost"]
        - cal["night_packaging_cost"]
        - cal["night_store_cost"]
    )
    cal = cal.sort_values(["night_date", "store_id"]).reset_index(drop=True)
    return cal


def main() -> None:
    """Build and save store_night_calendar.csv in data/analytical/."""
    orders_df = pd.read_csv(ANALYTICAL_DATA_DIR / "orders_features.csv")
    stores_df = pd.read_csv(PROCESSED_DATA_DIR / "stores_clean.csv")
    cost_sheet = load_cost_sheet()

    cal = build_store_night_calendar(orders_df, stores_df, cost_sheet)
    out_path = ANALYTICAL_DATA_DIR / "store_night_calendar.csv"
    cal.to_csv(out_path, index=False)

    zero_nights = int(cal["is_zero_order_night"].sum())
    print(
        f"[CALENDAR] store_night_calendar.csv: {len(cal):,} store-nights "
        f"({cal['store_id'].nunique()} stores x {cal['night_date'].nunique()} nights) | "
        f"zero-order nights={zero_nights:,} | total night store cost=INR {cal['night_store_cost'].sum():,.0f}"
    )


if __name__ == "__main__":
    main()
