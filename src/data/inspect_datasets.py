"""Inspect all raw datasets and generate a structured schema & relationship summary."""

import json
from pathlib import Path
import pandas as pd

from src.config import COST_SHEET_PATH, RAW_FILES, REPORTS_DIR


def inspect_dataframe(name: str, path: Path) -> dict:
    """Load a CSV and return its schema, quality metrics, and sample values."""
    df = pd.read_csv(path)
    n_rows, n_cols = df.shape
    dup_rows = int(df.duplicated().sum())

    columns_info = []
    pk_candidates = []
    for col in df.columns:
        series = df[col]
        null_count = int(series.isna().sum())
        null_pct = round((null_count / n_rows) * 100, 2) if n_rows else 0.0
        n_unique = int(series.nunique(dropna=True))
        is_pk = (null_count == 0) and (n_unique == n_rows)
        if is_pk:
            pk_candidates.append(col)

        sample_vals = series.dropna().unique()[:5].tolist()
        col_summary = {
            "column": col,
            "dtype": str(series.dtype),
            "null_count": null_count,
            "null_pct": null_pct,
            "n_unique": n_unique,
            "is_pk_candidate": is_pk,
            "samples": [str(v) for v in sample_vals],
        }
        if pd.api.types.is_numeric_dtype(series):
            col_summary["min"] = None if series.dropna().empty else float(series.min())
            col_summary["max"] = None if series.dropna().empty else float(series.max())
        columns_info.append(col_summary)

    return {
        "dataset": name,
        "file": path.name,
        "size_bytes": path.stat().st_size,
        "rows": n_rows,
        "columns": n_cols,
        "duplicate_rows": dup_rows,
        "pk_candidates": pk_candidates,
        "schema": columns_info,
        "df": df,
    }


def check_relationships(frames: dict[str, pd.DataFrame]) -> list[dict]:
    """Check referential integrity across loaded datasets where key columns exist."""
    checks = []
    orders = frames.get("orders")
    if orders is None:
        return checks

    fk_targets = [
        ("orders", "customer_id", "customers", "customer_id"),
        ("orders", "store_id", "stores", "store_id"),
        ("orders", "rider_id", "riders", "rider_id"),
        ("experiment_assignment", "customer_id", "customers", "customer_id"),
    ]
    for child_name, child_col, parent_name, parent_col in fk_targets:
        child_df = frames.get(child_name)
        parent_df = frames.get(parent_name)
        if child_df is None or parent_df is None:
            continue
        if child_col not in child_df.columns or parent_col not in parent_df.columns:
            continue
        child_vals = set(child_df[child_col].dropna().unique())
        parent_vals = set(parent_df[parent_col].dropna().unique())
        unmatched = child_vals - parent_vals
        checks.append(
            {
                "child": f"{child_name}.{child_col}",
                "parent": f"{parent_name}.{parent_col}",
                "child_distinct": len(child_vals),
                "parent_distinct": len(parent_vals),
                "unmatched_keys": len(unmatched),
                "sample_unmatched": [str(x) for x in sorted(unmatched)[:5]],
            }
        )
    return checks


def main() -> None:
    """Run dataset inspection and print JSON summary."""
    results = []
    frames = {}
    for name, path in RAW_FILES.items():
        if not path.exists():
            results.append({"dataset": name, "file": str(path), "missing": True})
            continue
        info = inspect_dataframe(name, path)
        frames[name] = info.pop("df")
        results.append(info)

    cost_sheet = json.loads(COST_SHEET_PATH.read_text(encoding="utf-8")) if COST_SHEET_PATH.exists() else {}
    relationships = check_relationships(frames)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORTS_DIR / "_schema_inspection.json"
    payload = {
        "datasets": results,
        "cost_sheet": cost_sheet,
        "relationships": relationships,
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote schema inspection to {out_path}")
    for ds in results:
        if ds.get("missing"):
            print(f"[MISSING] {ds['dataset']}")
        else:
            print(
                f"{ds['dataset']}: {ds['rows']:,} rows x {ds['columns']} cols | "
                f"dups={ds['duplicate_rows']:,} | PK={ds['pk_candidates']}"
            )


if __name__ == "__main__":
    main()
