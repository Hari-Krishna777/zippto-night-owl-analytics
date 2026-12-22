"""Day 1 smoke tests for project configuration and raw dataset availability."""

from src.config import COST_SHEET_PATH, RAW_FILES
from src.data.load_data import load_cost_sheet, load_raw_dataset


def test_all_expected_raw_files_exist():
    for name, path in RAW_FILES.items():
        assert path.exists(), f"Missing raw dataset {name} at {path}"


def test_cost_sheet_has_required_keys():
    assert COST_SHEET_PATH.exists()
    cost_sheet = load_cost_sheet()
    for key in (
        "gross_margin_on_goods",
        "packaging_cost_per_order",
        "night_store_cost_per_store_per_night_inr",
    ):
        assert key in cost_sheet


def test_dimension_tables_load_non_empty():
    for name in ("customers", "stores", "riders", "cost_rider_by_hour", "experiment_assignment"):
        df = load_raw_dataset(name)
        assert not df.empty, f"{name} loaded empty"
