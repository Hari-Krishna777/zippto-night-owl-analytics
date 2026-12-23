"""Run the complete Day 2 data cleaning pipeline and save cleaned outputs to data/processed/."""

import json

from src.cleaning.clean_customers import clean_customers
from src.cleaning.clean_orders import clean_orders
from src.cleaning.clean_reference_data import (
    clean_cost_rider_by_hour,
    clean_experiment_assignment,
    clean_riders,
    clean_stores,
)
from src.config import PROCESSED_DATA_DIR, REPORTS_DIR
from src.data.load_data import load_raw_dataset


def main() -> None:
    """Clean all 6 tabular datasets, save to data/processed/, and write cleaning audit."""
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    cleaners = [
        ("customers", clean_customers),
        ("stores", clean_stores),
        ("riders", clean_riders),
        ("cost_rider_by_hour", clean_cost_rider_by_hour),
        ("experiment_assignment", clean_experiment_assignment),
        ("orders", clean_orders),
    ]

    audits = []
    for name, fn in cleaners:
        raw_df = load_raw_dataset(name)
        cleaned_df, audit = fn(raw_df)
        out_path = PROCESSED_DATA_DIR / f"{name}_clean.csv"
        cleaned_df.to_csv(out_path, index=False)
        audits.append(audit)
        print(f"[CLEANED] {name}: {audit['raw_rows']:,} -> {audit['final_rows']:,} rows ({out_path.name})")

    audit_path = REPORTS_DIR / "cleaning_audit.json"
    audit_path.write_text(json.dumps(audits, indent=2), encoding="utf-8")
    print(f"Saved cleaning audit to {audit_path}")


if __name__ == "__main__":
    main()
