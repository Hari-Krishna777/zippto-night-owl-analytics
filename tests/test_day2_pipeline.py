"""Automated Day 2 pipeline and data quality tests."""

import pandas as pd

from src.cleaning.clean_customers import standardize_city
from src.features.store_night_calendar import build_store_night_calendar
from src.validation.validate_data import run_validations


def test_standardize_city_aliases():
    raw = pd.Series(["bengaluru ", "BLR", "Bangalore", "Bombay", "mumbai", "Gurgaon", "Hyd"])
    expected = ["Bengaluru", "Bengaluru", "Bengaluru", "Mumbai", "Mumbai", "Gurugram", "Hyderabad"]
    assert standardize_city(raw).tolist() == expected


def test_store_night_calendar_retains_zero_order_nights():
    stores = pd.DataFrame({
        "store_id": ["S1", "S2"],
        "city": ["Bengaluru", "Mumbai"],
        "night_enabled": [True, False],
    })
    orders = pd.DataFrame({
        "order_id": ["O1"],
        "store_id": ["S1"],
        "order_date": ["2026-09-28"],
        "status": ["DELIVERED"],
        "is_night": [True],
        "gmv": [500.0],
        "discount": [0.0],
        "delivery_fee": [0.0],
        "net_revenue": [110.0],
        "rider_cost": [58.0],
        "packaging_cost": [7.0],
    })
    # Add a second date to force a zero-order night on 2026-09-29
    orders = pd.concat([
        orders,
        pd.DataFrame({
            "order_id": ["O2"],
            "store_id": ["S1"],
            "order_date": ["2026-09-29"],
            "status": ["DELIVERED"],
            "is_night": [False],
            "gmv": [300.0],
            "discount": [0.0],
            "delivery_fee": [15.0],
            "net_revenue": [81.0],
            "rider_cost": [34.0],
            "packaging_cost": [7.0],
        }),
    ], ignore_index=True)

    cal = build_store_night_calendar(orders, stores, {"night_store_cost_per_store_per_night_inr": 2300.0})
    assert len(cal) == 2
    assert cal["is_zero_order_night"].sum() == 1
    assert cal.loc[cal["is_zero_order_night"], "night_store_cost"].iloc[0] == 2300.0


def test_full_day2_validation_suite():
    result = run_validations()
    assert result["all_passed"] is True
    assert result["total_checks"] >= 14
