"""Idempotent loader to populate PostgreSQL tables from Day 2 cleaned & analytical CSVs."""

import io
import os
import pandas as pd
import psycopg2

from src.config import ANALYTICAL_DATA_DIR, PROCESSED_DATA_DIR

PG_DSN = os.getenv(
    "ZIPPTO_PG_DSN",
    "dbname=zippto_night_owl user=postgres password=postgres host=127.0.0.1 port=5432",
)

ORDERS_TABLE_COLS = [
    "order_id",
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "created_at_ist",
    "source_system",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "order_date",
    "order_hour",
    "day_of_week",
    "month",
    "is_weekend",
    "is_night",
    "is_since_launch",
    "order_week",
    "time_of_day_category",
    "net_goods_value",
    "net_revenue",
    "packaging_cost",
    "rider_cost",
    "delivery_duration",
    "delivery_delay_minutes",
    "is_on_time",
    "delivery_performance_category",
    "order_status_category",
    "customer_tenure_days",
    "customer_delivered_order_count",
    "is_repeat_customer",
    "customer_activity_category",
]


def copy_df(cur, df: pd.DataFrame, table_name: str) -> None:
    """Fast-load a DataFrame into PostgreSQL via COPY FROM STDIN."""
    buf = io.StringIO()
    df.to_csv(buf, index=False, na_rep="\\N")
    buf.seek(0)
    cols = ", ".join(df.columns)
    cur.copy_expert(
        f"COPY {table_name} ({cols}) FROM STDIN WITH (FORMAT csv, HEADER true, NULL '\\N')",
        buf,
    )


def main() -> None:
    """Load all 7 tables and reconcile row counts and key aggregates against Pandas."""
    customers = pd.read_csv(PROCESSED_DATA_DIR / "customers_clean.csv")
    stores = pd.read_csv(PROCESSED_DATA_DIR / "stores_clean.csv")
    riders = pd.read_csv(PROCESSED_DATA_DIR / "riders_clean.csv")
    rider_hourly = pd.read_csv(PROCESSED_DATA_DIR / "cost_rider_by_hour_clean.csv")
    experiment = pd.read_csv(PROCESSED_DATA_DIR / "experiment_assignment_clean.csv")
    orders_all = pd.read_csv(ANALYTICAL_DATA_DIR / "orders_features.csv")
    orders = orders_all[ORDERS_TABLE_COLS].copy()
    calendar = pd.read_csv(ANALYTICAL_DATA_DIR / "store_night_calendar.csv")

    # Convert nullable boolean is_on_time cleanly for Postgres COPY
    orders["is_on_time"] = orders["is_on_time"].astype("boolean")

    load_plan = [
        ("customers", customers),
        ("stores", stores),
        ("riders", riders),
        ("rider_hourly_cost", rider_hourly),
        ("experiment_assignment", experiment),
        ("orders", orders),
        ("store_night_calendar", calendar),
    ]

    with psycopg2.connect(PG_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "TRUNCATE store_night_calendar, orders, experiment_assignment, "
                "rider_hourly_cost, riders, stores, customers CASCADE;"
            )
            for table_name, df in load_plan:
                copy_df(cur, df, table_name)
                cur.execute(f"SELECT COUNT(*) FROM {table_name};")
                pg_count = cur.fetchone()[0]
                assert pg_count == len(df), f"Count mismatch on {table_name}: pg={pg_count} vs pd={len(df)}"
                print(f"[LOADED] {table_name}: {pg_count:,} rows")

            # Aggregate parity check: Pandas vs PostgreSQL
            cur.execute(
                "SELECT COUNT(*), ROUND(SUM(gmv), 2), ROUND(SUM(net_revenue), 2) "
                "FROM orders WHERE status = 'DELIVERED';"
            )
            pg_del_cnt, pg_gmv, pg_rev = cur.fetchone()
            pd_del = orders[orders["status"] == "DELIVERED"]
            assert pg_del_cnt == len(pd_del)
            assert abs(float(pg_gmv) - round(float(pd_del["gmv"].sum()), 2)) < 0.05
            assert abs(float(pg_rev) - round(float(pd_del["net_revenue"].sum()), 2)) < 0.05
            print(
                f"[PARITY OK] DELIVERED orders={pg_del_cnt:,} | "
                f"GMV=INR {float(pg_gmv):,.2f} | Net Revenue=INR {float(pg_rev):,.2f}"
            )
        conn.commit()


if __name__ == "__main__":
    main()
