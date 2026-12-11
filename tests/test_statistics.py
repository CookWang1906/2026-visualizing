"""Kiểm thử thống kê phân phối dùng cho Histogram/Boxplot."""

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.statistics import (
    clean_numeric_series,
    confidence_interval_95,
    correlation_pair,
    correlation_pairs,
    distribution_summary,
    format_ci_tooltip,
    format_metric_value,
    format_value,
    group_distribution_summaries,
    group_mean_ci,
    prepare_distribution_frame,
    prediction_interval_95,
    regression_confidence_band,
)


def test_clean_numeric_series_drops_missing_infinite_and_non_numeric() -> None:
    # Chỉ giữ số hữu hạn để NaN/inf/không phải số không vào được biểu đồ.
    cleaned = clean_numeric_series([1.0, np.nan, np.inf, -np.inf, "2.5", "bad", None])

    assert cleaned.tolist() == [1.0, 2.5]


def test_distribution_summary_mean_median_and_quartiles_are_correct() -> None:
    # Mean/median/Q1/Q3/IQR khớp giá trị đã biết trên mẫu đối xứng 1..5.
    summary = distribution_summary([1, 2, 3, 4, 5])

    assert summary["n"] == 5
    assert summary["mean"] == pytest.approx(3.0)
    assert summary["median"] == pytest.approx(3.0)
    assert summary["q1"] == pytest.approx(2.0)
    assert summary["q3"] == pytest.approx(4.0)
    assert summary["iqr"] == pytest.approx(2.0)
    assert summary["std"] == pytest.approx(math.sqrt(2.5))
    assert summary["outlier_count"] == 0


def test_distribution_summary_detects_outlier_beyond_1_5_iqr_fence() -> None:
    # Giá trị 100 nằm ngoài hàng rào trên nên bị đếm là outlier, frequence của outlier = 1.
    summary = distribution_summary([1, 2, 3, 4, 5, 100])

    assert summary["outlier_count"] == 1
    assert summary["upper_fence"] < 100
    assert summary["max"] == pytest.approx(100.0)


def test_distribution_summary_handles_empty_and_single_value() -> None:
    # Bộ lọc rỗng không gây lỗi và mẫu đơn không tạo độ lệch chuẩn ảo.
    empty = distribution_summary([np.nan, np.inf])
    assert empty["n"] == 0
    assert math.isnan(empty["mean"])
    assert empty["outlier_count"] == 0

    single = distribution_summary([7.0])
    assert single["n"] == 1
    assert single["median"] == pytest.approx(7.0)
    assert math.isnan(single["std"])
    assert single["outlier_count"] == 0


def test_prepare_distribution_frame_filters_invalid_values_and_groups() -> None:
    # Loại NaN/inf ở chỉ số và nhãn nhóm trống trước khi vẽ Histogram/Boxplot.
    data = pd.DataFrame(
        {
            "CO2": [1.0, np.nan, np.inf, 4.0, 5.0],
            "region": ["A", "A", "B", " ", None],
        }
    )

    prepared = prepare_distribution_frame(data, "CO2", group_column="region")

    assert prepared["CO2"].tolist() == [1.0]
    assert prepared["region"].tolist() == ["A"]


def test_prepare_distribution_frame_positive_only_for_log_scale() -> None:
    # Thang log chỉ giữ giá trị > 0.
    data = pd.DataFrame({"GDP": [-1.0, 0.0, 10.0, 100.0]})

    prepared = prepare_distribution_frame(data, "GDP", positive_only=True)

    assert prepared["GDP"].tolist() == [10.0, 100.0]


def test_prepare_distribution_frame_rejects_missing_columns() -> None:
    # Thiếu cột chỉ số/nhóm phải báo lỗi rõ ràng thay vì vẽ biểu đồ sai.
    with pytest.raises(ValueError, match="Thiếu cột chỉ số"):
        prepare_distribution_frame(pd.DataFrame({"year": [2019]}), "CO2")
    with pytest.raises(ValueError, match="Thiếu cột nhóm"):
        prepare_distribution_frame(
            pd.DataFrame({"CO2": [1.0]}), "CO2", group_column="region"
        )


def test_group_distribution_summaries_matches_manual_groups() -> None:
    # Thống kê theo Region khớp tính tay cho từng nhóm.
    data = pd.DataFrame(
        {
            "renewable": [10.0, 20.0, 30.0, 40.0, 60.0],
            "region": ["A", "A", "A", "B", "B"],
        }
    )

    summaries = group_distribution_summaries(data, "renewable", "region").set_index(
        "region"
    )

    assert summaries.loc["A", "n"] == 3
    assert summaries.loc["A", "median"] == pytest.approx(20.0)
    assert summaries.loc["B", "mean"] == pytest.approx(50.0)
    assert summaries.loc["B", "median"] == pytest.approx(50.0)


def test_confidence_interval_matches_scipy_t_on_fixed_sample() -> None:
    # CI 95% khớp mean +/- t*SE tính độc lập bằng scipy.stats.t trên mẫu cố định 1..5.
    values = [1.0, 2.0, 3.0, 4.0, 5.0]
    ci = confidence_interval_95(values)

    mean = float(np.mean(values))
    se = float(np.std(values, ddof=1) / np.sqrt(len(values)))
    t_crit = float(stats.t.ppf(0.975, df=len(values) - 1))

    assert ci["n"] == 5
    assert ci["mean"] == pytest.approx(mean)
    assert ci["se"] == pytest.approx(se)
    assert ci["lower"] == pytest.approx(mean - t_crit * se)
    assert ci["upper"] == pytest.approx(mean + t_crit * se)
    assert ci["lower"] <= ci["mean"] <= ci["upper"]


def test_confidence_interval_not_created_for_n_at_most_1_or_missing() -> None:
    # n <= 1 hoặc toàn bộ thiếu/inf thì không tạo CI ảo.
    single = confidence_interval_95([42.0])
    assert single["n"] == 1
    assert single["mean"] == pytest.approx(42.0)
    assert math.isnan(single["lower"]) and math.isnan(single["upper"])

    empty = confidence_interval_95([np.nan, np.inf, None])
    assert empty["n"] == 0
    assert math.isnan(empty["mean"]) and math.isnan(empty["lower"])

    constant = confidence_interval_95([5.0, 5.0, 5.0])
    assert constant["lower"] == pytest.approx(5.0)
    assert constant["upper"] == pytest.approx(5.0)

    with pytest.raises(ValueError, match="Mức tin cậy"):
        confidence_interval_95([1.0, 2.0], confidence=1.5)


def test_group_mean_ci_counts_only_finite_values_per_group() -> None:
    # CI theo năm+khu vực: n chỉ đếm giá trị hữu hạn, upper >= mean >= lower khi có CI.
    data = pd.DataFrame(
        {
            "year": [2019, 2019, 2019, 2019, 2019, 2018],
            "region": ["A", "A", "A", "A", "B", "B"],
            "CO2": [10.0, 20.0, np.nan, np.inf, 5.0, 7.0],
        }
    )

    grouped = group_mean_ci(data, "CO2", ["year", "region"]).set_index(["year", "region"])

    assert grouped.loc[(2019, "A"), "n"] == 2
    assert grouped.loc[(2019, "A"), "mean"] == pytest.approx(15.0)
    assert grouped.loc[(2019, "A"), "lower"] <= 15.0 <= grouped.loc[(2019, "A"), "upper"]
    # Nhóm chỉ có một quan sát: giữ mean nhưng CI là NaN.
    assert grouped.loc[(2019, "B"), "n"] == 1
    assert math.isnan(grouped.loc[(2018, "B"), "lower"])


def test_regression_band_matches_linregress_and_contains_fit() -> None:
    # Slope/intercept/r/p khớp scipy.stats.linregress; dải chứa đường fit và hẹp nhất quanh mean(x).
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    y = np.array([2.1, 3.9, 6.2, 7.8, 10.1, 12.0])
    band, reg = regression_confidence_band(x, y, n_points=25)
    reference = stats.linregress(x, y)

    assert reg["n"] == 6
    assert reg["slope"] == pytest.approx(reference.slope)
    assert reg["intercept"] == pytest.approx(reference.intercept)
    assert reg["r_value"] == pytest.approx(reference.rvalue)
    assert reg["p_value"] == pytest.approx(reference.pvalue)
    assert (band["ci_lower"] <= band["y_fit"]).all()
    assert (band["y_fit"] <= band["ci_upper"]).all()
    widths = band["ci_upper"] - band["ci_lower"]
    center_idx = int(np.argmin(np.abs(band["x"] - x.mean())))
    assert widths.iloc[center_idx] == pytest.approx(widths.min())


def test_regression_band_rejects_insufficient_or_constant_x() -> None:
    # Cần n >= 3 cặp hợp lệ và x có biến thiên; cặp thiếu bị loại trước khi đếm n.
    with pytest.raises(ValueError, match="ít nhất 3"):
        regression_confidence_band([1.0, np.nan], [2.0, 3.0])
    with pytest.raises(ValueError, match="không có biến thiên"):
        regression_confidence_band([2.0, 2.0, 2.0], [1.0, 2.0, 3.0])

    _, reg = regression_confidence_band([1.0, 2.0, 3.0, np.inf], [2.0, 4.0, 6.0, 8.0])
    assert reg["n"] == 3
    assert reg["slope"] == pytest.approx(2.0)
    assert reg["r_value"] == pytest.approx(1.0)


def test_correlation_pair_known_perfect_and_invalid_cases() -> None:
    # Tương quan hoàn hảo: r = 1 và p rất nhỏ; mẫu < 3 hoặc hằng số trả NaN.
    x = [1.0, 2.0, 3.0, 4.0, 5.0]
    pearson = correlation_pair(x, [2 * v + 1 for v in x], method="pearson")
    spearman = correlation_pair(x, [v**2 for v in x], method="spearman")

    assert pearson["coefficient"] == pytest.approx(1.0)
    assert pearson["p_value"] < 0.001
    assert spearman["coefficient"] == pytest.approx(1.0)
    assert pearson["n"] == 5

    too_small = correlation_pair([1.0, 2.0], [1.0, 2.0])
    assert too_small["n"] == 2
    assert math.isnan(too_small["coefficient"])

    constant = correlation_pair([3.0, 3.0, 3.0], x[:3])
    assert math.isnan(constant["coefficient"])

    with pytest.raises(ValueError, match="method"):
        correlation_pair(x, x, method="kendall")


def test_correlation_pair_matches_scipy_on_pseudo_random_sample() -> None:
    # Mẫu cố định kiểu ngẫu nhiên: hệ số/p-value khớp scipy và n đếm đúng sau khi loại missing.
    x = [1.0, 4.0, 2.0, 8.0, 3.0, 7.0, 5.0, 6.0, np.nan]
    y = [3.0, 1.0, 4.0, 2.0, 9.0, 5.0, 8.0, 6.0, 1.0]

    result = correlation_pair(x, y, method="pearson")
    expected_r, expected_p = stats.pearsonr(x[:-1], y[:-1])

    assert result["n"] == 8
    assert result["coefficient"] == pytest.approx(expected_r)
    assert result["p_value"] == pytest.approx(expected_p)


def test_correlation_pairs_reports_both_methods_and_pairwise_n() -> None:
    # Bảng từng cặp gồm Pearson/Spearman, p-value và n riêng sau khi loại missing theo cặp.
    data = pd.DataFrame(
        {
            "GDP": [1.0, 2.0, 3.0, 4.0, np.nan],
            "CO2": [2.0, 4.0, 6.0, 8.0, 10.0],
            "Population": [5.0, 4.0, 3.0, 2.0, 1.0],
        }
    )

    pairs = correlation_pairs(data, ["GDP", "CO2", "Population"]).set_index(
        ["variable_1", "variable_2"]
    )

    assert pairs.loc[("GDP", "CO2"), "pearson_r"] == pytest.approx(1.0)
    assert pairs.loc[("GDP", "CO2"), "n"] == 4
    assert pairs.loc[("GDP", "Population"), "spearman_rho"] == pytest.approx(-1.0)
    assert pairs.loc[("CO2", "Population"), "n"] == 5


def test_formatting_and_ci_tooltip_text() -> None:
    # Tooltip/nhãn đã làm tròn: đúng đơn vị theo biến, NaN/inf thành "N/A", n hiển thị rõ.
    assert format_value(1234.5) == "1,234.50"
    assert format_value(np.nan) == "N/A"
    assert format_value(np.inf) == "N/A"
    assert format_metric_value(50.25, "renewable") == "50.2%"
    assert format_metric_value(1234.6, "gdp_per_capita") == "$1,235"
    assert format_metric_value(987654.0, "Population") == "987,654"

    tooltip = format_ci_tooltip(15.0, 10.0, 20.0, 2, metric_key="CO2")
    assert tooltip == "Mean: 15.00 | 95% CI: [10.00, 20.00] | n = 2"

    no_ci = format_ci_tooltip(15.0, np.nan, np.nan, 1, metric_key="CO2")
    assert "95% CI: N/A" in no_ci and "n = 1" in no_ci


def test_prediction_interval_matches_formula_and_wider_than_ci() -> None:
    # PI 95% = mean +/- t * std * sqrt(1 + 1/n); luôn rộng hơn CI.
    values = [1.0, 2.0, 3.0, 4.0, 5.0]
    ci = confidence_interval_95(values)
    pi = prediction_interval_95(values)

    mean = float(np.mean(values))
    std = float(np.std(values, ddof=1))
    n = len(values)
    t_crit = float(stats.t.ppf(0.975, df=n - 1))
    expected_pi_lower = mean - t_crit * std * np.sqrt(1 + 1.0 / n)
    expected_pi_upper = mean + t_crit * std * np.sqrt(1 + 1.0 / n)

    assert pi["n"] == 5
    assert pi["mean"] == pytest.approx(mean)
    assert pi["lower"] == pytest.approx(expected_pi_lower)
    assert pi["upper"] == pytest.approx(expected_pi_upper)
    assert pi["lower"] < ci["lower"]
    assert pi["upper"] > ci["upper"]


def test_prediction_interval_not_created_for_n_at_most_1() -> None:
    # n <= 1 => không tạo PI.
    single = prediction_interval_95([42.0])
    assert single["n"] == 1
    assert math.isnan(single["lower"]) and math.isnan(single["upper"])

    empty = prediction_interval_95([np.nan, np.inf])
    assert empty["n"] == 0


def test_correlation_pair_returns_n_and_handles_missing() -> None:
    # correlation_pair trả về n đúng sau khi loại missing theo cặp.
    x = [1.0, 2.0, np.nan, 4.0, 5.0]
    y = [2.0, 4.0, 6.0, 8.0, np.nan]
    result = correlation_pair(x, y, method="pearson")
    assert result["n"] == 3
    assert not math.isnan(result["coefficient"])


def test_correlation_pair_sample_size_reflected_in_p_value() -> None:
    # Kích thước mẫu ảnh hưởng p-value: n lớn => p nhỏ hơn khi r giống nhau.
    x_large = list(range(1, 101))
    y_large = [v + np.random.default_rng(0).normal(0, 1) for v in x_large]
    x_small = x_large[:10]
    y_small = y_large[:10]

    large = correlation_pair(x_large, y_large, method="pearson")
    small = correlation_pair(x_small, y_small, method="pearson")

    assert large["n"] == 100
    assert small["n"] == 10
    # Same correlation coefficient approximately but different p-values
    assert large["p_value"] < small["p_value"]
