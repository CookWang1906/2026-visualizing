"""Kiểm thử pipeline tiền xử lý dữ liệu."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.preprocessing import (
    clean_data,
    load_dashboard_data,
    load_full_data,
    load_raw_data,
    preprocess_data,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "data" / "cleaned-data"

def test_pipeline_creates_expected_cleaned_files() -> None:
    # Pipeline tạo đủ dữ liệu toàn kỳ và dữ liệu Dashboard.
    full, dashboard = preprocess_data()

    assert (OUTPUT_DIR / "energy-full-1960-2019.csv").is_file()
    assert (OUTPUT_DIR / "energy-dashboard-2000-2019.csv").is_file()
    assert len(full) == 9_340
    assert len(dashboard) == 3_906
    assert len(load_full_data()) == 9_340
    assert len(load_dashboard_data()) == 3_906

def test_cleaned_data_has_expected_types_and_no_infinite_features() -> None:
    # Dữ liệu sạch có kiểu số đúng và không có infinity ở các biến dẫn xuất.
    full = load_full_data()

    assert "Unnamed: 0" not in full.columns
    assert full["year"].dtype == np.dtype("int64")
    for column in (
        "CO2",
        "total_electricity",
        "renewable",
        "no_renewable",
        "GDP",
        "Population",
        "co2_per_capita",
        "gdp_per_capita",
        "electricity_per_capita_kwh",
    ):
        assert full[column].dtype == np.dtype("float64")
        assert not np.isinf(full[column].to_numpy()).any()

def test_dashboard_period_is_limited_to_2000_through_2019() -> None:
    # File Dashboard chỉ chứa năm trong khoảng 2000–2019.
    dashboard = load_dashboard_data()

    assert dashboard["year"].between(2000, 2019).all()

def test_clean_data_handles_zero_and_missing_denominators() -> None:
    # Các tỷ lệ trả NaN khi mẫu số không hợp lệ và tính đúng với dữ liệu hợp lệ.
    raw = pd.DataFrame(
        {
            "Unnamed: 0": [1, 2, 3],
            "name": [" Zero ", "Missing", "Regular"],
            "alpha-3": ["ZZZ", "MIS", "REG"],
            "region": [" Test ", "Test", "Test"],
            "sub-region": [" Area ", "Area", "Area"],
            "year": [2000, 2001, 2002],
            "CO2": [10.0, np.nan, 10.0],
            "total_electricity": [2.0, 2.0, 2.0],
            "renewable": [50.0, 50.0, 50.0],
            "no_renewable": [50.0, 50.0, 50.0],
            "GDP": [100.0, 100.0, 100.0],
            "Population": [0.0, np.nan, 2.0],
        }
    )

    cleaned = clean_data(raw)
    derived_columns = (
        "co2_per_capita",
        "gdp_per_capita",
        "electricity_per_capita_kwh",
    )

    assert cleaned.loc[0, "name"] == "Zero"
    assert cleaned.loc[0, "region"] == "Test"
    assert cleaned.loc[0, "year"] == 2000
    assert cleaned.loc[:1, list(derived_columns)].isna().all().all()
    assert cleaned.loc[2, "co2_per_capita"] == 5000.0
    assert cleaned.loc[2, "gdp_per_capita"] == 50.0
    assert cleaned.loc[2, "electricity_per_capita_kwh"] == 1e9

def test_load_raw_data_falls_back_to_latin1(tmp_path: Path) -> None:
    # File latin1 được đọc đúng khi giải mã UTF-8 thất bại.
    source = tmp_path / "latin1.csv"
    source.write_bytes("name,value\nCafé,1\n".encode("latin1"))

    data = load_raw_data(source)
    assert data.loc[0, "name"] == "Café"

def test_clean_data_rejects_missing_required_columns() -> None:
    # Báo lỗi rõ ràng khi dữ liệu nguồn thiếu cột bắt buộc.
    with pytest.raises(ValueError, match="Thiếu các cột bắt buộc"):
        clean_data(pd.DataFrame({"year": [2000]}))
