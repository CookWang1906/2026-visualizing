"""Thống kê mô tả cho phân phối, khoảng tin cậy và tương quan."""

from __future__ import annotations

from typing import Hashable, Iterable, Optional, Sequence

import numpy as np
import pandas as pd
from scipy import stats

SUMMARY_COLUMNS = (
    "n",
    "mean",
    "median",
    "std",
    "q1",
    "q3",
    "iqr",
    "min",
    "max",
    "lower_fence",
    "upper_fence",
    "outlier_count",
)


def clean_numeric_series(values: Iterable) -> pd.Series:
    # Ép kiểu số, loại NaN và vô cực để chỉ giữ giá trị hợp lệ khi vẽ biểu đồ.
    numeric = pd.to_numeric(pd.Series(list(values)), errors="coerce").astype("float64")
    finite = np.isfinite(numeric.to_numpy(dtype="float64"))
    return numeric.loc[finite].reset_index(drop=True)


def distribution_summary(values: Iterable) -> dict:
    # Tóm tắt phân phối: trung tâm (mean/median), độ lệch (std/IQR) và outlier theo hàng rào 1.5*IQR.
    cleaned = clean_numeric_series(values)
    n = int(cleaned.shape[0])
    empty = {column: float("nan") for column in SUMMARY_COLUMNS}
    empty["n"] = 0
    empty["outlier_count"] = 0
    if n == 0:
        return empty

    q1, median, q3 = (float(v) for v in cleaned.quantile([0.25, 0.5, 0.75]))
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    outlier_count = int(((cleaned < lower_fence) | (cleaned > upper_fence)).sum())

    return {
        "n": n,
        "mean": float(cleaned.mean()),
        "median": median,
        "std": float(cleaned.std(ddof=1)) if n > 1 else float("nan"),
        "q1": q1,
        "q3": q3,
        "iqr": float(iqr),
        "min": float(cleaned.min()),
        "max": float(cleaned.max()),
        "lower_fence": float(lower_fence),
        "upper_fence": float(upper_fence),
        "outlier_count": outlier_count,
    }


def prepare_distribution_frame(
    data: pd.DataFrame,
    metric: str,
    group_column: Optional[str] = None,
    positive_only: bool = False,
) -> pd.DataFrame:
    # Chuẩn bị dữ liệu vẽ phân phối: kiểm tra cột, loại NaN/inf và nhãn nhóm trống, tùy chọn chỉ giữ giá trị > 0 cho thang log.
    if metric not in data.columns:
        raise ValueError(f"Thiếu cột chỉ số cần phân tích: {metric}")
    if group_column is not None and group_column not in data.columns:
        raise ValueError(f"Thiếu cột nhóm cần phân tích: {group_column}")

    columns = [metric] + ([group_column] if group_column else [])
    prepared = data.loc[:, columns].copy()
    prepared[metric] = pd.to_numeric(prepared[metric], errors="coerce").astype("float64")
    finite = np.isfinite(prepared[metric].to_numpy(dtype="float64"))
    prepared = prepared.loc[finite]

    if group_column is not None:
        group_values = prepared[group_column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )
        prepared = prepared.loc[group_values.notna() & (group_values != "")]
        prepared[group_column] = group_values.loc[prepared.index]

    if positive_only:
        prepared = prepared.loc[prepared[metric] > 0]

    return prepared.reset_index(drop=True)


def group_distribution_summaries(
    data: pd.DataFrame,
    metric: str,
    group_column: str,
    positive_only: bool = False,
) -> pd.DataFrame:
    # Tổng hợp thống kê phân phối cho từng nhóm theo cùng quy tắc làm sạch như biểu đồ.
    prepared = prepare_distribution_frame(
        data, metric, group_column=group_column, positive_only=positive_only
    )
    records: list[dict[Hashable, object]] = []
    for group_value in sorted(prepared[group_column].dropna().unique(), key=str):
        group_values = prepared.loc[prepared[group_column] == group_value, metric]
        records.append({group_column: group_value, **distribution_summary(group_values)})
    return pd.DataFrame.from_records(records, columns=[group_column, *SUMMARY_COLUMNS])


CI_COLUMNS = ("n", "mean", "std", "se", "t_critical", "margin_of_error", "lower", "upper")


def _clean_pair(x_values: Iterable, y_values: Iterable) -> tuple[np.ndarray, np.ndarray]:
    # Ghép từng cặp quan sát và loại các cặp có giá trị thiếu/vô cực ở một trong hai biến.
    pair = pd.DataFrame({"x": list(x_values), "y": list(y_values)})
    for column in ("x", "y"):
        pair[column] = pd.to_numeric(pair[column], errors="coerce").astype("float64")
    finite = np.isfinite(pair["x"].to_numpy()) & np.isfinite(pair["y"].to_numpy())
    pair = pair.loc[finite]
    return pair["x"].to_numpy(dtype="float64"), pair["y"].to_numpy(dtype="float64")


def confidence_interval_95(values: Iterable, confidence: float = 0.95) -> dict:
    # Khoảng tin cậy của mean: mean +/- t_critical * (std / sqrt(n)); không tạo CI khi n <= 1.
    if not 0 < confidence < 1:
        raise ValueError("Mức tin cậy phải nằm trong khoảng (0, 1).")

    cleaned = clean_numeric_series(values)
    n = int(cleaned.shape[0])
    result = {
        "n": n,
        "mean": float("nan"),
        "std": float("nan"),
        "se": float("nan"),
        "t_critical": float("nan"),
        "margin_of_error": float("nan"),
        "lower": float("nan"),
        "upper": float("nan"),
        "confidence": float(confidence),
    }
    if n == 0:
        return result

    mean = float(cleaned.mean())
    result["mean"] = mean
    if n == 1:
        return result

    std = float(cleaned.std(ddof=1))
    se = std / np.sqrt(n)
    t_critical = float(stats.t.ppf((1 + confidence) / 2, df=n - 1))
    margin = t_critical * se
    result.update(
        std=std,
        se=float(se),
        t_critical=t_critical,
        margin_of_error=float(margin),
        lower=mean - margin,
        upper=mean + margin,
    )
    return result


def group_mean_ci(
    data: pd.DataFrame,
    metric: str,
    group_columns: Sequence[str],
    confidence: float = 0.95,
) -> pd.DataFrame:
    # CI của mean cho từng nhóm (ví dụ theo năm + khu vực) sau khi loại giá trị thiếu/vô cực.
    group_columns = list(group_columns)
    missing = sorted({metric, *group_columns} - set(data.columns))
    if missing:
        raise ValueError(f"Thiếu các cột cần tính CI: {missing}")

    prepared = data.loc[:, [*group_columns, metric]].copy()
    prepared[metric] = pd.to_numeric(prepared[metric], errors="coerce").astype("float64")
    finite = np.isfinite(prepared[metric].to_numpy(dtype="float64"))
    prepared = prepared.loc[finite].dropna(subset=group_columns)
    for column in group_columns:
        if prepared[column].dtype == object:
            stripped = prepared[column].map(
                lambda value: value.strip() if isinstance(value, str) else value
            )
            prepared = prepared.loc[stripped != ""]
            prepared[column] = stripped.loc[prepared.index]

    records: list[dict] = []
    if not prepared.empty:
        for keys, group in prepared.groupby(group_columns, sort=True):
            key_values = keys if isinstance(keys, tuple) else (keys,)
            record = dict(zip(group_columns, key_values))
            record.update(confidence_interval_95(group[metric], confidence=confidence))
            records.append(record)

    return pd.DataFrame.from_records(
        records, columns=[*group_columns, *CI_COLUMNS, "confidence"]
    )


def regression_confidence_band(
    x_values: Iterable,
    y_values: Iterable,
    confidence: float = 0.95,
    n_points: int = 100,
) -> tuple[pd.DataFrame, dict]:
    # Hồi quy tuyến tính OLS kèm dải tin cậy 95% cho đường fit trung bình (không phải prediction interval).
    if not 0 < confidence < 1:
        raise ValueError("Mức tin cậy phải nằm trong khoảng (0, 1).")
    if n_points < 2:
        raise ValueError("Số điểm lưới hồi quy phải từ 2 trở lên.")

    x, y = _clean_pair(x_values, y_values)
    n = int(x.shape[0])
    if n < 3:
        raise ValueError(f"Cần ít nhất 3 cặp quan sát hợp lệ để hồi quy, hiện có n = {n}.")
    if float(np.ptp(x)) == 0.0:
        raise ValueError("Biến x không có biến thiên nên không thể hồi quy.")

    fit = stats.linregress(x, y)
    slope = float(fit.slope)
    intercept = float(fit.intercept)
    residuals = y - (intercept + slope * x)
    dof = n - 2
    residual_std = float(np.sqrt(np.sum(residuals**2) / dof))
    t_critical = float(stats.t.ppf((1 + confidence) / 2, df=dof))

    x_grid = np.linspace(float(x.min()), float(x.max()), n_points)
    y_fit = intercept + slope * x_grid
    sxx = float(np.sum((x - x.mean()) ** 2))
    se_fit = residual_std * np.sqrt(1.0 / n + (x_grid - x.mean()) ** 2 / sxx)
    margin = t_critical * se_fit

    band = pd.DataFrame(
        {
            "x": x_grid,
            "y_fit": y_fit,
            "ci_lower": y_fit - margin,
            "ci_upper": y_fit + margin,
        }
    )
    reg_stats = {
        "n": n,
        "slope": slope,
        "intercept": intercept,
        "r_value": float(fit.rvalue),
        "p_value": float(fit.pvalue),
        "residual_std": residual_std,
        "t_critical": t_critical,
        "confidence": float(confidence),
    }
    return band, reg_stats


def correlation_pair(x_values: Iterable, y_values: Iterable, method: str = "pearson") -> dict:
    # Hệ số tương quan từng cặp kèm p-value và cỡ mẫu sau khi loại cặp thiếu/vô cực.
    if method not in {"pearson", "spearman"}:
        raise ValueError("method phải là 'pearson' hoặc 'spearman'.")

    x, y = _clean_pair(x_values, y_values)
    n = int(x.shape[0])
    result = {
        "method": method,
        "coefficient": float("nan"),
        "p_value": float("nan"),
        "n": n,
    }
    if n < 3 or float(np.ptp(x)) == 0.0 or float(np.ptp(y)) == 0.0:
        return result

    func = stats.pearsonr if method == "pearson" else stats.spearmanr
    coefficient, p_value = func(x, y)
    result["coefficient"] = float(coefficient)
    result["p_value"] = float(p_value)
    return result


def correlation_pairs(data: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    # Bảng tương quan từng cặp biến: Pearson và Spearman kèm p-value, n theo từng cặp dữ liệu hợp lệ.
    columns = list(columns)
    missing = sorted(set(columns) - set(data.columns))
    if missing:
        raise ValueError(f"Thiếu các cột cần tính tương quan: {missing}")

    records: list[dict] = []
    for i, first in enumerate(columns):
        for second in columns[i + 1:]:
            pearson = correlation_pair(data[first], data[second], method="pearson")
            spearman = correlation_pair(data[first], data[second], method="spearman")
            records.append(
                {
                    "variable_1": first,
                    "variable_2": second,
                    "pearson_r": pearson["coefficient"],
                    "pearson_p_value": pearson["p_value"],
                    "spearman_rho": spearman["coefficient"],
                    "spearman_p_value": spearman["p_value"],
                    "n": pearson["n"],
                }
            )
    return pd.DataFrame.from_records(
        records,
        columns=[
            "variable_1",
            "variable_2",
            "pearson_r",
            "pearson_p_value",
            "spearman_rho",
            "spearman_p_value",
            "n",
        ],
    )


def format_value(value, decimals: int = 2) -> str:
    # Làm tròn và định dạng số cho tooltip/nhãn; giá trị không hợp lệ hiển thị "N/A".
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return "N/A"
    if not np.isfinite(numeric):
        return "N/A"
    return f"{numeric:,.{decimals}f}"


def format_metric_value(value, metric_key: Optional[str] = None) -> str:
    # Định dạng theo đơn vị biến: % cho tỷ trọng tái tạo, $ cho GDP/người, số nguyên cho GDP/Dân số.
    if metric_key in {"renewable", "no_renewable"}:
        return "N/A" if format_value(value, 1) == "N/A" else f"{format_value(value, 1)}%"
    if metric_key == "gdp_per_capita":
        formatted = format_value(value, 0)
        return formatted if formatted == "N/A" else f"${formatted}"
    if metric_key in {"GDP", "Population"}:
        return format_value(value, 0)
    return format_value(value, 2)


def format_ci_tooltip(
    mean,
    lower,
    upper,
    n,
    metric_key: Optional[str] = None,
    confidence: float = 0.95,
) -> str:
    # Chuỗi tooltip gồm mean, khoảng tin cậy đã làm tròn theo đơn vị biến và cỡ mẫu n.
    if format_value(lower) == "N/A" or format_value(upper) == "N/A":
        ci_text = "N/A"
    else:
        ci_text = (
            f"[{format_metric_value(lower, metric_key)}, "
            f"{format_metric_value(upper, metric_key)}]"
        )
    label = f"{confidence * 100:.0f}% CI"
    return (
        f"Mean: {format_metric_value(mean, metric_key)} | "
        f"{label}: {ci_text} | n = {int(n):,}"
    )

def prediction_interval_95(values: Iterable, confidence: float = 0.95) -> dict:
    # Khoang du bao cho mot quan sat moi: mean +/- t * std * sqrt(1 + 1/n).
    if not 0 < confidence < 1:
        raise ValueError("Muc tin cay phai nam trong (0, 1).")
    cleaned = clean_numeric_series(values)
    n = int(cleaned.shape[0])
    result = {"n": n, "mean": float("nan"), "lower": float("nan"), "upper": float("nan"), "confidence": float(confidence)}
    if n == 0:
        return result
    mean = float(cleaned.mean())
    result["mean"] = mean
    if n == 1:
        return result
    std = float(cleaned.std(ddof=1))
    t_critical = float(stats.t.ppf((1 + confidence) / 2, df=n - 1))
    margin = t_critical * std * np.sqrt(1 + 1.0 / n)
    result.update(lower=mean - margin, upper=mean + margin)
    return result
