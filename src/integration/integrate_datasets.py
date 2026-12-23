"""Integrate cleaned orders with customers, stores, riders, experiment, and hourly rider cost."""

import json
import pandas as pd

from src.config import ANALYTICAL_DATA_DIR, PROCESSED_DATA_DIR, REPORTS_DIR


def load_cleaned_tables() -> dict[str, pd.DataFrame]:
    """Load all cleaned CSVs from data/processed/."""
    orders = pd.read_csv(PROCESSED_DATA_DIR / "orders_clean.csv")
    orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
    customers = pd.read_csv(PROCESSED_DATA_DIR / "customers_clean.csv")
    stores = pd.read_csv(PROCESSED_DATA_DIR / "stores_clean.csv")
    riders = pd.read_csv(PROCESSED_DATA_DIR / "riders_clean.csv")
    cost_hour = pd.read_csv(PROCESSED_DATA_DIR / "cost_rider_by_hour_clean.csv")
    experiment = pd.read_csv(PROCESSED_DATA_DIR / "experiment_assignment_clean.csv")
    return {
        "orders": orders,
        "customers": customers,
        "stores": stores,
        "riders": riders,
        "cost_rider_by_hour": cost_hour,
        "experiment_assignment": experiment,
    }


def integrate_orders(tables: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, list[dict]]:
    """Join orders with dimension tables using verified 1-to-1 / many-to-1 keys."""
    orders = tables["orders"].copy()
    orders["order_hour"] = orders["created_at_ist"].dt.hour

    join_audit: list[dict] = []
    base_rows = len(orders)

    def _safe_left_join(
        left: pd.DataFrame,
        right: pd.DataFrame,
        left_on: str,
        right_on: str,
        table_name: str,
        check_col: str,
    ) -> pd.DataFrame:
        before = len(left)
        merged = left.merge(right, left_on=left_on, right_on=right_on, how="left", validate="m:1")
        if left_on != right_on and right_on in merged.columns:
            merged = merged.drop(columns=[right_on])
        after = len(merged)
        unmatched = int(merged[check_col].isna().sum())
        if after != before:
            raise AssertionError(f"Row count changed after joining {table_name}: {before} -> {after}")
        if unmatched > 0:
            raise AssertionError(f"Found {unmatched} unmatched keys joining {table_name}")
        join_audit.append(
            {
                "joined_table": table_name,
                "join_type": "LEFT (many-to-one)",
                "join_key": f"{left_on} = {right_on}",
                "rows_before": before,
                "rows_after": after,
                "unmatched_rows": unmatched,
            }
        )
        return merged

    customers_dim = tables["customers"].rename(columns={"city": "customer_city"})
    stores_dim = tables["stores"].rename(columns={"city": "store_city"})
    riders_dim = tables["riders"].rename(columns={"city": "rider_city"})
    exp_dim = tables["experiment_assignment"]
    cost_dim = tables["cost_rider_by_hour"]

    integrated = _safe_left_join(orders, customers_dim, "customer_id", "customer_id", "customers_clean", "signup_date")
    integrated = _safe_left_join(integrated, stores_dim, "store_id", "store_id", "stores_clean", "night_enabled")
    integrated = _safe_left_join(integrated, riders_dim, "rider_id", "rider_id", "riders_clean", "rider_city")
    integrated = _safe_left_join(integrated, exp_dim, "customer_id", "customer_id", "experiment_assignment_clean", "experiment_group")
    integrated = _safe_left_join(integrated, cost_dim, "order_hour", "hour", "cost_rider_by_hour_clean", "rider_cost_per_order")

    assert len(integrated) == base_rows
    return integrated, join_audit


def main() -> None:
    """Run dataset integration and save orders_integrated.csv + integration_audit.json."""
    ANALYTICAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    tables = load_cleaned_tables()
    integrated, join_audit = integrate_orders(tables)

    out_path = ANALYTICAL_DATA_DIR / "orders_integrated.csv"
    integrated.to_csv(out_path, index=False)

    audit_path = REPORTS_DIR / "integration_audit.json"
    audit_path.write_text(json.dumps(join_audit, indent=2), encoding="utf-8")

    print(f"[INTEGRATED] orders_integrated.csv: {len(integrated):,} rows x {integrated.shape[1]} cols")
    for entry in join_audit:
        print(f"  - {entry['joined_table']}: {entry['rows_before']:,} -> {entry['rows_after']:,} (unmatched={entry['unmatched_rows']})")


if __name__ == "__main__":
    main()
