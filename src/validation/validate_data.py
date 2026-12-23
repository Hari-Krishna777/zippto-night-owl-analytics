"""Automated data quality and referential integrity validation for Day 2 outputs."""

import json
import pandas as pd

from src.config import ANALYTICAL_DATA_DIR, NIGHT_HOURS, PROCESSED_DATA_DIR, REPORTS_DIR


def run_validations() -> dict:
    """Run all automated data quality checks and return structured results."""
    orders = pd.read_csv(ANALYTICAL_DATA_DIR / "orders_features.csv")
    orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
    orders["order_date"] = pd.to_datetime(orders["order_date"]).dt.date

    customers = pd.read_csv(PROCESSED_DATA_DIR / "customers_clean.csv")
    stores = pd.read_csv(PROCESSED_DATA_DIR / "stores_clean.csv")
    riders = pd.read_csv(PROCESSED_DATA_DIR / "riders_clean.csv")
    exp = pd.read_csv(PROCESSED_DATA_DIR / "experiment_assignment_clean.csv")
    cal = pd.read_csv(ANALYTICAL_DATA_DIR / "store_night_calendar.csv")
    cal["night_date"] = pd.to_datetime(cal["night_date"]).dt.date

    checks: list[dict] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})
        if not passed:
            raise AssertionError(f"Validation failed [{name}]: {detail}")

    # 1. Primary key uniqueness
    record("orders_pk_unique", not orders["order_id"].duplicated().any(), f"rows={len(orders)}")
    record("customers_pk_unique", not customers["customer_id"].duplicated().any(), f"rows={len(customers)}")
    record("stores_pk_unique", not stores["store_id"].duplicated().any(), f"rows={len(stores)}")
    record("riders_pk_unique", not riders["rider_id"].duplicated().any(), f"rows={len(riders)}")
    record("calendar_pk_unique", not cal.duplicated(subset=["store_id", "night_date"]).any(), f"rows={len(cal)}")

    # 2. Required non-null columns
    req_order_cols = [
        "order_id", "customer_id", "store_id", "rider_id", "city",
        "created_at_ist", "status", "gmv", "discount", "delivery_fee",
        "rider_cost", "packaging_cost", "net_revenue", "experiment_group",
    ]
    null_counts = {c: int(orders[c].isna().sum()) for c in req_order_cols if orders[c].isna().any()}
    record("orders_required_non_null", len(null_counts) == 0, f"nulls={null_counts}")

    # 3. Valid timestamps & night classification
    record("orders_valid_ist_timestamps", not orders["created_at_ist"].isna().any(), "0 NaT timestamps")
    night_match = (orders["is_night"] == orders["order_hour"].isin(NIGHT_HOURS)).all()
    record("night_classification_exact", bool(night_match), "is_night matches hours {0,1,2,3} IST")

    # 4. Financial & test-order invariants
    delivered = orders["status"] == "DELIVERED"
    record("no_test_orders_remaining", not orders["is_test"].any() and not (orders["customer_id"] == "C_TEST_QA").any(), "0 test orders")
    record("delivered_positive_gmv", bool((orders.loc[delivered, "gmv"] > 0).all()), "All DELIVERED gmv > 0")
    record("non_negative_discount_fee_cost", bool(((orders["discount"] >= 0) & (orders["delivery_fee"] >= 0) & (orders["rider_cost"] >= 0)).all()), "All >= 0")

    # 5. Referential integrity
    record("fk_orders_customers", set(orders["customer_id"]).issubset(set(customers["customer_id"])), "100% customer FK valid")
    record("fk_orders_stores", set(orders["store_id"]).issubset(set(stores["store_id"])), "100% store FK valid")
    record("fk_orders_riders", set(orders["rider_id"]).issubset(set(riders["rider_id"])), "100% rider FK valid")
    record("fk_orders_experiment", set(orders["customer_id"]).issubset(set(exp["customer_id"])), "100% experiment FK valid")

    # 6. Store-night calendar completeness & reconciliation
    n_night_stores = int((stores["night_enabled"] == True).sum())  # noqa: E712
    n_nights = cal["night_date"].nunique()
    record("calendar_complete_grid", len(cal) == n_night_stores * n_nights, f"{len(cal)} == {n_night_stores} x {n_nights}")

    night_del_orders = orders.loc[delivered & orders["is_night"] & orders["is_since_launch"]]
    orders_night_cnt = int(night_del_orders["order_id"].nunique())
    cal_night_cnt = int(cal["night_delivered_orders"].sum())
    record(
        "calendar_reconciles_night_orders",
        orders_night_cnt == cal_night_cnt,
        f"orders_features={orders_night_cnt} vs calendar={cal_night_cnt}",
    )

    non_night_store_night_orders = int(
        orders.loc[delivered & orders["is_night"] & orders["is_since_launch"] & (~orders["night_enabled"]), "order_id"].nunique()
    )
    record("no_orders_on_non_night_stores", non_night_store_night_orders == 0, f"count={non_night_store_night_orders}")

    return {"all_passed": True, "total_checks": len(checks), "checks": checks}


def main() -> None:
    """Run validations and save reports/validation_results.json."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    summary = run_validations()
    out_path = REPORTS_DIR / "validation_results.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[VALIDATION] {summary['total_checks']}/{summary['total_checks']} checks PASSED -> {out_path}")


if __name__ == "__main__":
    main()
