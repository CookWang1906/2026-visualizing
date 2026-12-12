import os
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

try:
    from src.statistics import (
        correlation_pairs,
        distribution_summary,
        format_ci_tooltip,
        group_distribution_summaries,
        group_mean_ci,
        prepare_distribution_frame,
        regression_confidence_band,
    )
except ModuleNotFoundError:
    sys.path.append(
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    )
    from src.statistics import (
        correlation_pairs,
        distribution_summary,
        format_ci_tooltip,
        group_distribution_summaries,
        group_mean_ci,
        prepare_distribution_frame,
        regression_confidence_band,
    )

from config.color_modes import get_color_mode, get_region_dash, get_region_hex_colors, get_region_marker
from config.theme import COLORS, METRIC_LABELS, get_plotly_theme

def _mode_region_colors():
    """Return {region: hex color} for the current color mode."""
    mode = get_color_mode()
    hex_colors = get_region_hex_colors(mode)
    return hex_colors


DISTRIBUTION_METRIC_LABELS = {
    **METRIC_LABELS,
    "GDP": "Tổng GDP (USD)",
    "Population": "Dân số (người)",
}
BOX_GROUP_OPTIONS = ("Toàn bộ dữ liệu đang lọc", "Region", "Country")
BOX_GROUP_COLUMNS = {"Region": "region", "Country": "name"}


def _apply_cascade(df, selected_region, selected_sub_region, selected_country):
    cascaded = df.copy()
    if selected_region != "Tất cả":
        cascaded = cascaded[cascaded["region"] == selected_region]
    if selected_sub_region != "Tất cả":
        cascaded = cascaded[cascaded["sub-region"] == selected_sub_region]
    if selected_country != "Tất cả":
        cascaded = cascaded[cascaded["name"] == selected_country]
    return cascaded


def _format_number(value):
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:,.2f}"


def _hex_to_rgba(color, alpha):
    # Chuyển màu hex của đường theo khu vực sang rgba để tô dải CI mờ cùng màu.
    if isinstance(color, str) and color.startswith("#") and len(color) == 7:
        red = int(color[1:3], 16)
        green = int(color[3:5], 16)
        blue = int(color[5:7], 16)
        return f"rgba({red}, {green}, {blue}, {alpha})"
    return color


def _add_ci_to_timeseries_fig(fig, ci_df):
    # Gắn vạch lỗi 95% CI, dải CI mờ và tooltip (mean/CI/n) vào từng đường trung bình theo khu vực.
    mean_traces = list(fig.data)
    band_traces = []
    for trace in mean_traces:
        region = trace.name
        subset = ci_df[ci_df["region"] == region].sort_values("year")
        if subset.empty:
            continue

        color = trace.line.color if trace.line and trace.line.color else COLORS["primary"]
        upper_deviation = (subset["upper"] - subset["mean"]).fillna(0).to_numpy(dtype=float)
        lower_deviation = (subset["mean"] - subset["lower"]).fillna(0).to_numpy(dtype=float)
        trace.update(
            error_y=dict(
                type="data",
                symmetric=False,
                array=upper_deviation.tolist(),
                arrayminus=lower_deviation.tolist(),
                color=color,
                thickness=1.2,
                width=3,
                visible=True,
            )
        )
        trace.hovertemplate = (
            "<b>%{fullData.name}</b><br>Năm %{x:.0f}<br>%{customdata[0]}<extra></extra>"
        )

        valid = subset.dropna(subset=["lower", "upper"])
        if not valid.empty:
            band_traces.append(
                go.Scatter(
                    x=pd.concat([valid["year"], valid["year"].iloc[::-1]]).tolist(),
                    y=pd.concat([valid["upper"], valid["lower"].iloc[::-1]]).tolist(),
                    mode="lines",
                    fill="toself",
                    fillcolor=_hex_to_rgba(color, 0.14),
                    line=dict(width=0),
                    hoverinfo="skip",
                    showlegend=False,
                    name=f"{region} 95% CI",
                )
            )

    return go.Figure(data=band_traces + mean_traces, layout=fig.layout)


def _render_correlation_section(filtered_df, selected_year):
    st.subheader(f"Kiểm định tương quan giữa các chỉ số năm {selected_year}")
    st.caption(
        "Tính trên dữ liệu của năm đã chọn sau bộ lọc sidebar, loại từng cặp thiếu dữ liệu riêng. "
        "Spearman bền vững hơn với phân phối lệch vì dùng hạng thay vì giá trị gốc."
    )

    if filtered_df.empty:
        st.warning("⚠️ Không có dữ liệu phù hợp với bộ lọc hiện tại để tính tương quan.")
        return

    pairs = correlation_pairs(filtered_df, ["GDP", "Population", "CO2", "total_electricity"])
    display = pd.DataFrame(
        {
            "Cặp biến": pairs["variable_1"] + " – " + pairs["variable_2"],
            "Pearson r": pairs["pearson_r"].round(3),
            "p-value (Pearson)": pairs["pearson_p_value"].map(
                lambda value: "N/A" if pd.isna(value) else f"{value:.3g}"
            ),
            "Spearman rho": pairs["spearman_rho"].round(3),
            "p-value (Spearman)": pairs["spearman_p_value"].map(
                lambda value: "N/A" if pd.isna(value) else f"{value:.3g}"
            ),
            "n": pairs["n"].astype(int),
        }
    )
    st.dataframe(display, width="stretch", hide_index=True, height=240)
    st.caption(
        "p-value nhỏ cho thấy tương quan quan sát khó xảy ra nếu hai biến không liên hệ "
        "(tuyến tính với Pearson, đơn điệu với Spearman) trong mẫu này; p-value không đo độ lớn "
        "của quan hệ. Tương quan không đồng nghĩa nhân quả và có thể bị nhiễu bởi các biến thứ ba."
    )


def _add_mean_median_lines(fig, mean_position, median_position, mean_value, median_value):
    if mean_position is not None and np.isfinite(mean_position):
        fig.add_vline(
            x=float(mean_position),
            line_color="#f1c40f",
            line_width=2,
            annotation_text=f"Mean: {_format_number(mean_value)}",
            annotation_position="top left",
        )
    if median_position is not None and np.isfinite(median_position):
        fig.add_vline(
            x=float(median_position),
            line_color="#2ecc71",
            line_width=2,
            line_dash="dash",
            annotation_text=f"Median: {_format_number(median_value)}",
            annotation_position="top right",
        )


def _render_distribution_section(
    df_dash,
    filtered_df,
    selected_metric_key,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
):
    st.subheader("Phân phối chỉ số - Histogram và Boxplot")
    st.caption(
        "Khu vực phân phối dùng cùng bộ lọc Region/Sub-region/Country ở sidebar; "
        "chỉ số phân phối có thể chọn độc lập với chỉ số trên bản đồ."
    )

    metric_options = list(DISTRIBUTION_METRIC_LABELS.keys())
    default_index = (
        metric_options.index(selected_metric_key)
        if selected_metric_key in metric_options
        else 0
    )
    col_metric, col_hist = st.columns(2)
    with col_metric:
        distribution_metric = st.selectbox(
            "📊 Chỉ số phân tích phân phối",
            metric_options,
            index=default_index,
            format_func=lambda key: DISTRIBUTION_METRIC_LABELS[key],
            key="distribution_metric_select",
        )
    with col_hist:
        hist_scale = st.selectbox(
            "📏 Histogram hiển thị theo",
            ["Tần suất", "Tỷ lệ (%)"],
            key="distribution_hist_scale_select",
        )

    col_log, col_group = st.columns(2)
    with col_log:
        use_log_scale = st.checkbox(
            "Thang log10 cho giá trị (biến phân phối cực sâu)",
            value=False,
            key="distribution_log_checkbox",
        )
    with col_group:
        box_group_option = st.selectbox(
            "📦 Boxplot nhóm theo",
            list(BOX_GROUP_OPTIONS),
            key="distribution_box_group_select",
        )

    group_column = BOX_GROUP_COLUMNS.get(box_group_option)

    if box_group_option == "Country":
        pool_df = _apply_cascade(
            df_dash, selected_region, selected_sub_region, selected_country
        )
        scope_text = "gộp 2000–2019 (không dùng năm đơn đã chọn) để mỗi quốc gia có nhiều quan sát"
    else:
        pool_df = filtered_df
        scope_text = f"năm {selected_year}"

    try:
        prepared_df = prepare_distribution_frame(
            pool_df,
            distribution_metric,
            group_column=group_column,
            positive_only=use_log_scale,
        )
    except ValueError as error:
        st.warning(f"⚠️ {error}")
        return

    dropped_non_positive = 0
    if use_log_scale:
        without_positive_filter = prepare_distribution_frame(
            pool_df, distribution_metric, group_column=group_column
        )
        dropped_non_positive = len(without_positive_filter) - len(prepared_df)

    if prepared_df.empty:
        st.warning(
            "⚠️ Không đủ dữ liệu hợp lệ để vẽ phân phối sau khi loại giá trị thiếu, "
            "vô cực và (nếu bật thang log) giá trị ≤ 0."
        )
        return

    summary = distribution_summary(prepared_df[distribution_metric])
    metric_label = DISTRIBUTION_METRIC_LABELS[distribution_metric]

    scope_caption = (
        f"Phạm vi phân phối: {scope_text}; n = {summary['n']:,} quan sát hợp lệ."
    )
    if dropped_non_positive:
        scope_caption += (
            f" Đã loại {dropped_non_positive:,} giá trị ≤ 0 để dùng thang log10."
        )
    st.caption(scope_caption)

    analysis_df = prepared_df.copy()
    if use_log_scale:
        analysis_df["_plot_value"] = np.log10(analysis_df[distribution_metric])
        value_axis_label = f"log10({metric_label})"
        mean_position = np.log10(summary["mean"]) if summary["mean"] > 0 else None
        median_position = (
            np.log10(summary["median"]) if summary["median"] > 0 else None
        )
    else:
        analysis_df["_plot_value"] = analysis_df[distribution_metric]
        value_axis_label = metric_label
        mean_position = summary["mean"]
        median_position = summary["median"]

    hist_labels = {
        "_plot_value": value_axis_label,
        "count": "Số quan sát",
        "percent": "Tỷ lệ (%)",
    }
    fig_hist = px.histogram(
        analysis_df,
        x="_plot_value",
        nbins=30,
        histnorm="percent" if hist_scale == "Tỷ lệ (%)" else "",
        labels=hist_labels,
        color_discrete_sequence=[COLORS["primary"]],
        opacity=0.85,
    )
    _add_mean_median_lines(
        fig_hist, mean_position, median_position, summary["mean"], summary["median"]
    )
    fig_hist.update_layout(**get_plotly_theme(), height=420, bargap=0.05)
    st.plotly_chart(fig_hist, width="stretch")

    group_labels = {"region": "Khu vực", "name": "Quốc gia"}
    box_height = 360
    if group_column == "name":
        n_groups = int(analysis_df[group_column].nunique())
        box_height = min(1600, max(420, 24 * n_groups + 140))
    elif group_column == "region":
        box_height = 420

    box_labels = {"_plot_value": value_axis_label}
    if group_column is not None:
        box_labels[group_column] = group_labels.get(group_column, "Nhóm")

    region_hex = _mode_region_colors()
    fig_box = px.box(
        analysis_df,
        x="_plot_value",
        y=group_column,
        color=group_column,
        points="outliers",
        labels=box_labels,
        color_discrete_sequence=list(region_hex.values()) if group_column else [COLORS["primary"]],
    )
    if group_column is None:
        _add_mean_median_lines(
            fig_box, mean_position, median_position, summary["mean"], summary["median"]
        )
    fig_box.update_layout(**get_plotly_theme(), height=box_height)
    st.plotly_chart(fig_box, width="stretch")

    st.markdown("**Chỉ số tóm tắt phân phối (thang gốc)**")
    summary_table = pd.DataFrame(
        [
            {
                "Số quan sát": summary["n"],
                "Trung bình (mean)": round(summary["mean"], 2),
                "Trung vị (median)": round(summary["median"], 2),
                "Độ lệch chuẩn": round(summary["std"], 2),
                "Q1": round(summary["q1"], 2),
                "Q3": round(summary["q3"], 2),
                "IQR": round(summary["iqr"], 2),
                "Min": round(summary["min"], 2),
                "Max": round(summary["max"], 2),
                "Outlier (ngoài 1.5×IQR)": summary["outlier_count"],
            }
        ]
    )
    st.dataframe(summary_table, width="stretch", hide_index=True)

    if group_column is not None:
        group_summaries = group_distribution_summaries(
            pool_df,
            distribution_metric,
            group_column,
            positive_only=use_log_scale,
        )
        if not group_summaries.empty:
            group_summaries = group_summaries.sort_values("median", ascending=False)
            display_columns = {
                group_column: group_labels.get(group_column, "Nhóm"),
                "n": "Số quan sát",
                "mean": "Trung bình",
                "median": "Trung vị",
                "q1": "Q1",
                "q3": "Q3",
                "iqr": "IQR",
                "outlier_count": "Outlier",
            }
            st.markdown(
                f"**Tóm tắt phân phối theo {group_labels.get(group_column, 'nhóm').lower()}**"
            )
            st.dataframe(
                group_summaries.loc[:, list(display_columns)].rename(
                    columns=display_columns
                ),
                width="stretch",
                hide_index=True,
                height=320,
            )

    st.markdown(
        """
        **Cách đọc biểu đồ phân phối**

        - **Histogram:** cột cao là khoảng giá trị có nhiều quan sát; đuôi dài lệch phải thường khiến mean lớn hơn median, còn lệch trái khiến mean nhỏ hơn median.
        - **Mean và median:** mean nhạy với outlier, median bền vững hơn khi phân phối lệch; khoảng cách mean–median là dấu hiệu nhanh của độ lệch.
        - **Boxplot:** hộp chứa 50% quan sát ở giữa (Q1 đến Q3), vạch trong hộp là median, râu kéo tới hàng rào 1.5×IQR; điểm nằm ngoài râu là outlier và cần kiểm tra lại, không mặc định là dữ liệu lỗi.
        - **Thang log10:** khi bật, trục giá trị được chuyển sang log10 để đọc các biến phân phối cực sâu như GDP, dân số hay sản lượng điện; bảng tóm tắt vẫn giữ thang gốc.
        """
    )


def render_tab_timeseries(
    df_dash,
    filtered_df,
    selected_metric_key,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
):
    st.subheader(
        f"Xu hướng chuỗi thời gian theo {METRIC_LABELS[selected_metric_key]} từ năm 2000 đến năm 2019"
    )

    ts_df = _apply_cascade(
        df_dash, selected_region, selected_sub_region, selected_country
    )

    try:
        ci_df = group_mean_ci(ts_df, selected_metric_key, ["year", "region"])
    except ValueError as error:
        st.warning(f"⚠️ {error}")
        ci_df = pd.DataFrame()

    if ci_df.empty:
        st.warning("⚠️ Không đủ dữ liệu hợp lệ để hiển thị chuỗi thời gian và khoảng tin cậy.")
    else:
        ci_df = ci_df.copy()
        ci_df["_tooltip"] = [
            format_ci_tooltip(mean, lower, upper, n, metric_key=selected_metric_key)
            for mean, lower, upper, n in zip(
                ci_df["mean"], ci_df["lower"], ci_df["upper"], ci_df["n"]
            )
        ]
        fig_line = px.line(
            ci_df,
            x="year",
            y="mean",
            color="region",
            markers=True,
            symbol="region",
            custom_data=["_tooltip"],
            labels={
                "year": "Năm",
                "mean": METRIC_LABELS[selected_metric_key],
                "region": "Khu vực",
            },
            color_discrete_sequence=list(_mode_region_colors().values()),
        )
        fig_line = _add_ci_to_timeseries_fig(fig_line, ci_df)
        # Redundant encoding: per-region line dash and marker symbol.
        mode = get_color_mode()
        dash_map = get_region_dash(mode)
        marker_map = get_region_marker(mode)
        for trace in fig_line.data:
            if hasattr(trace, "line") and trace.line is not None and trace.line.dash is None:
                region = trace.name
                if region in dash_map:
                    trace.line.dash = dash_map[region]
            if hasattr(trace, "marker") and trace.marker is not None:
                region = trace.name
                if region in marker_map:
                    trace.marker.symbol = marker_map[region]
        fig_line.update_layout(**get_plotly_theme(), height=450)
        st.plotly_chart(fig_line, width="stretch")
        st.info(
            "💡 Vạch lỗi và dải mờ là khoảng tin cậy 95% của trung bình theo năm–khu vực: "
            "mean ± t × SE, với SE = độ lệch chuẩn mẫu / √n và n là số quốc gia có dữ liệu "
            "trong nhóm đó. Đây là khoảng cho trung bình mẫu, không phải khoảng dự báo cho từng "
            "quốc gia; nhóm có n ≤ 1 không vẽ CI. Di chuột lên điểm để xem mean, 95% CI và n."
        )

    st.markdown("---")
    st.subheader(f"Tương quan kinh tế và phát thải (GDP so với CO2) năm {selected_year}")

    scatter_df = filtered_df.dropna(subset=["GDP", "CO2", "Population"]).copy()
    scatter_df = scatter_df[
        (scatter_df["GDP"] > 0) & (scatter_df["CO2"] > 0) & (scatter_df["Population"] > 0)
    ]

    if not scatter_df.empty:
        fig_scatter = px.scatter(
            scatter_df,
            x="GDP",
            y="CO2",
            size="Population",
            color="region",
            symbol="region",
            hover_name="name",
            log_x=True,
            log_y=True,
            size_max=45,
            labels={
                "GDP": "Tổng GDP (Thang đo Log)",
                "CO2": "Phát thải CO2 (Thang đo Log)",
                "Population": "Dân số",
                "region": "Khu vực",
            },
            color_discrete_sequence=list(_mode_region_colors().values()),
        )
        fig_scatter.update_layout(**get_plotly_theme(), height=500)

        try:
            band, reg_stats = regression_confidence_band(
                np.log10(scatter_df["GDP"].to_numpy(dtype=float)),
                np.log10(scatter_df["CO2"].to_numpy(dtype=float)),
            )
            band_trace = go.Scatter(
                x=(10**band["x"]).tolist() + (10**band["x"].iloc[::-1]).tolist(),
                y=pd.concat([band["ci_upper"], band["ci_lower"].iloc[::-1]]).tolist(),
                mode="lines",
                fill="toself",
                fillcolor="rgba(255, 255, 255, 0.18)",
                line=dict(width=0),
                hoverinfo="skip",
                showlegend=True,
                name="Dải tin cậy 95% (hồi quy)",
            )
            fit_trace = go.Scatter(
                x=(10**band["x"]).tolist(),
                y=(10**band["y_fit"]).tolist(),
                mode="lines",
                name="Đường hồi quy log–log",
                line=dict(color="#ffffff", width=2, dash="dash"),
                hovertemplate="GDP: %{x:,.3g}<br>CO2 fit: %{y:,.3g}<extra>Đường hồi quy</extra>",
            )
            fig_scatter = go.Figure(
                data=[band_trace, fit_trace] + list(fig_scatter.data),
                layout=fig_scatter.layout,
            )
            st.plotly_chart(fig_scatter, width="stretch")
            st.caption(
                f"Hồi quy log10(CO2) ~ log10(GDP): hệ số góc {reg_stats['slope']:.3f}, "
                f"Pearson r = {reg_stats['r_value']:.3f} (trên thang log), "
                f"p = {reg_stats['p_value']:.3g}, n = {reg_stats['n']:,}. "
                "Dải trắng là khoảng tin cậy 95% cho đường trung bình kỳ vọng."
            )
        except ValueError as error:
            st.plotly_chart(fig_scatter, width="stretch")
            st.caption(f"⚠️ Không đủ dữ liệu hợp lệ để fit hồi quy GDP–CO2: {error}")

        st.info(
            "💡 **Tương quan không đồng nghĩa nhân quả:** GDP và CO2 cùng biến động có thể do "
            "dân số, cơ cấu công nghiệp, giá năng lượng hoặc các yếu tố thứ ba khác; biểu đồ này "
            "chỉ mô tả quan hệ quan sát được trong năm đã chọn."
        )
    else:
        st.warning("⚠️ Không đủ dữ liệu hợp lệ để hiển thị biểu đồ tương quan.")

    st.markdown("---")
    _render_correlation_section(filtered_df, selected_year)

    st.markdown("---")
    _render_distribution_section(
        df_dash,
        filtered_df,
        selected_metric_key,
        selected_year,
        selected_region,
        selected_sub_region,
        selected_country,
    )
