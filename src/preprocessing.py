"""Tiền xử lý và lưu dữ liệu năng lượng toàn cầu."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional, Tuple, Union

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATHS = (
    PROJECT_ROOT / "data" / "raw-data" / "energy.csv",
)
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned-data"
FULL_FILENAME = "energy-full-1960-2019.csv"
DASHBOARD_FILENAME = "energy-dashboard-2000-2019.csv"

YEAR_COLUMN = "year"
NUMERIC_COLUMNS = (
    "CO2",
    "total_electricity",
    "renewable",
    "no_renewable",
    "GDP",
    "Population",
)
REQUIRED_COLUMNS = (
    "name",
    "alpha-3",
    "region",
    "sub-region",
    YEAR_COLUMN,
    *NUMERIC_COLUMNS,
)

def _resolve_raw_path(path: Optional[Union[str, Path]] = None) -> Path:
    # Tìm file dữ liệu nguồn theo đường dẫn truyền vào hoặc cấu trúc dự án.
    if path is not None:
        return Path(path)
    for candidate in RAW_PATHS:
        if candidate.is_file():
            return candidate
    expected_paths = ", ".join(str(candidate) for candidate in RAW_PATHS)
    raise FileNotFoundError(f"Không tìm thấy dữ liệu nguồn. Đã kiểm tra: {expected_paths}")

def load_raw_data(path: Optional[Union[str, Path]] = None) -> pd.DataFrame:
    # Đọc CSV bằng UTF-8 và thử lại với latin1 khi giải mã UTF-8 thất bại.
    source = _resolve_raw_path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu nguồn: {source}")
    try:
        return pd.read_csv(source, encoding="utf-8")
    except UnicodeDecodeError:
        try:
            return pd.read_csv(source, encoding="latin1")
        except (OSError, pd.errors.ParserError) as error:
            raise ValueError(f"Không thể đọc dữ liệu CSV: {source}") from error
    except (OSError, pd.errors.ParserError) as error:
        raise ValueError(f"Không thể đọc dữ liệu CSV: {source}") from error

def _safe_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    # Chia hai chuỗi số, trả về NaN khi dữ liệu không hợp lệ hoặc mẫu số bằng 0.
    numerator_values = numerator.to_numpy(dtype=np.float64)
    denominator_values = denominator.to_numpy(dtype=np.float64)
    result = np.full(numerator_values.shape, np.nan, dtype=np.float64)
    valid = (
        np.isfinite(numerator_values)
        & np.isfinite(denominator_values)
        & (denominator_values != 0)
    )
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        np.divide(
            numerator_values,
            denominator_values,
            out=result,
            where=valid,
        )
    result[~np.isfinite(result)] = np.nan
    return pd.Series(result, index=numerator.index, dtype="float64")

def clean_data(raw: pd.DataFrame) -> pd.DataFrame:
    # Chuẩn hóa dữ liệu, loại cột index thừa và tạo các biến dẫn xuất.
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(raw.columns))
    if missing_columns:
        raise ValueError(f"Thiếu các cột bắt buộc trong dữ liệu nguồn: {missing_columns}")

    data = raw.drop(columns=["Unnamed: 0"], errors="ignore").copy()
    for column in data.select_dtypes(include=["object", "string"]).columns:
        data[column] = data[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    year_values = pd.to_numeric(data[YEAR_COLUMN], errors="coerce")
    invalid_years = year_values.isna() | (year_values % 1 != 0)
    if invalid_years.any():
        raise ValueError("Cột year có giá trị thiếu hoặc không phải số nguyên.")
    data[YEAR_COLUMN] = year_values.astype("int64")

    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce").astype("float64")

    data["co2_per_capita"] = _safe_ratio(data["CO2"] * 1e3, data["Population"])
    data["gdp_per_capita"] = _safe_ratio(data["GDP"], data["Population"])
    with np.errstate(over="ignore", invalid="ignore"):
        electricity_kwh = data["total_electricity"] * 1e9
    data["electricity_per_capita_kwh"] = _safe_ratio(
        electricity_kwh, data["Population"]
    )
    return data

def save_cleaned_data(
    data: pd.DataFrame, output_dir: Optional[Union[str, Path]] = None
) -> Tuple[Path, Path]:
    # Lưu dữ liệu toàn kỳ và lát cắt 2000–2019 mà không điền giá trị thiếu.
    destination = Path(output_dir) if output_dir is not None else CLEANED_DIR
    destination.mkdir(parents=True, exist_ok=True)

    full_path = destination / FULL_FILENAME
    dashboard_path = destination / DASHBOARD_FILENAME
    data.to_csv(full_path, index=False)
    data.loc[data[YEAR_COLUMN].between(2000, 2019)].to_csv(
        dashboard_path, index=False
    )
    return full_path, dashboard_path

def preprocess_data(
    raw_path: Optional[Union[str, Path]] = None,
    output_dir: Optional[Union[str, Path]] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    # Làm sạch dữ liệu nguồn, lưu hai CSV và trả về cả hai DataFrame.
    cleaned = clean_data(load_raw_data(raw_path))
    save_cleaned_data(cleaned, output_dir)
    dashboard = cleaned.loc[cleaned[YEAR_COLUMN].between(2000, 2019)].copy()
    return cleaned, dashboard

def load_full_data(path: Optional[Union[str, Path]] = None) -> pd.DataFrame:
    # Đọc dữ liệu sạch toàn giai đoạn 1960–2019.
    source = Path(path) if path is not None else CLEANED_DIR / FULL_FILENAME
    return pd.read_csv(source)

def load_dashboard_data(path: Optional[Union[str, Path]] = None) -> pd.DataFrame:
    # Đọc dữ liệu sạch giai đoạn 2000–2019 dành cho ứng dụng Dashboard.
    source = Path(path) if path is not None else CLEANED_DIR / DASHBOARD_FILENAME
    return pd.read_csv(source)

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    full_data, dashboard_data = preprocess_data()
    print(f"Đã lưu dữ liệu toàn giai đoạn gồm {len(full_data):,} dòng.")
    print(f"Đã lưu dữ liệu Dashboard gồm {len(dashboard_data):,} dòng.")
    print(f"Thư mục lưu dữ liệu: {CLEANED_DIR}")
