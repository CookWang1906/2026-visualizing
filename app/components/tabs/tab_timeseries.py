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
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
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
from config.theme import COLORS, METRIC_LABELS, chart_height, get_plotly_theme, note, palette, show_chart

DISTRIBUTION_METRIC_LABELS = {
    **METRIC_LABELS,
    "GDP": "Tổng GDP (USD)",
    "Population": "Dân số (người)",
}
BOX_GROUP_OPTIONS = ("Toàn bộ dữ liệu đang lọc", "Region", "Country")
BOX_GROUP_COLUMNS = {"Region": "region", "Country": "name"}


def _apply_cascade(df, selected_region, selected_sub_region, selected_country):
    cascaded = df
    if selected_region != "Tất cả":
        cascaded = cascaded[cascaded["region"] == selected_region]
    if selected_sub_region != "Tất cả":
        cascaded = cascaded[cascaded["sub-region"] == selected_sub_region]
    if selected_country != "Tất cả":
        cascaded = cascaded[cascaded["name"] == selected_country]
    return cascaded


def _hex_to_rgba(color, alpha):
    if isinstance(color, str) and color.startswith("#") and len(color) == 7:
        r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
        return f"rgba({r}, {g}, {b}, {alpha})"
    return color


def _add_ci_to_timeseries_fig(fig, ci_df):
    """Gắn vạch lỗi 95% CI và dải mờ vào từng đường trung bình theo khu vực."""
    mean_traces = list(fig.data)
    band_traces = []
    for trace in mean_traces:
        subset = ci_df[ci_df["region"] == trace.name].sort_values("year")
        if subset.empty:
            continue
        color = trace.line.color if trace.line and trace.line.color else COLORS["primary"]
        upper_dev = (subset["upper"] - subset["mean"]).fillna(0).to_numpy(dtype=float)
        lower_dev = (subset["mean"] - subset["lower"]).fillna(0).to_numpy(dtype=float)
        trace.update(
            error_y=dict(
                type="data",
                symmetric=False,
                array=upper_dev.tolist(),
                arrayminus=lower_dev.tolist(),
                color=color,
                thickness=1.2,
                width=3,
                visible=True,
            )
        )
        trace.hovertemplate = "<b>%{fullData.name}</b><br>Năm %{x:.0f}<br>%{customdata[0]}<extra></extra>"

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
                    name=f"{trace.name} 95% CI",
                )
            )
    return go.Figure(data=band_traces + mean_traces, layout=fig.layout)


def _render_time_series(df_dash, key, selected_region, selected_sub_region, selected_country, region_colors, mode):
    label = METRIC_LABELS[key]
    st.subheader(f"Xu hướng {label} theo khu vực giai đoạn 2000–2019")

    ts_df = _apply_cascade(df_dash, selected_region, selected_sub_region, selected_country)
    try:
        ci_df = group_mean_ci(ts_df, key, ["year", "region"])
    except ValueError as error:
        st.warning(f"{error}")
        return
    if ci_df.empty:
        st.warning("Không đủ dữ liệu hợp lệ để vẽ chuỗi thời gian.")
        return

    ci_df = ci_df.copy()
    ci_df["_tooltip"] = [
        format_ci_tooltip(mean, lower, upper, n, metric_key=key)
        for mean, lower, upper, n in zip(ci_df["mean"], ci_df["lower"], ci_df["upper"], ci_df["n"])
    ]
    fig = px.line(
        ci_df,
        x="year",
        y="mean",
        color="region",
        markers=True,
        symbol="region",
        custom_data=["_tooltip"],
        labels={"year": "Năm", "mean": label, "region": "Khu vực"},
        color_discrete_map=region_colors,
        symbol_map=get_region_marker(mode),
    )
    fig = _add_ci_to_timeseries_fig(fig, ci_df)

    dash_map = get_region_dash(mode)
    for trace in fig.data:
        if trace.name in dash_map and trace.mode and "lines" in trace.mode:
            trace.line.dash = dash_map[trace.name]

    fig.update_layout(**get_plotly_theme(), height=chart_height(450))
    show_chart(fig)
    note(
        "Vạch lỗi và dải mờ là khoảng tin cậy 95% của trung bình theo năm và khu vực: "
        "mean ± t × SE, với SE = độ lệch chuẩn / √n, n là số quốc gia có dữ liệu trong nhóm. "
        "Đây là khoảng cho trung bình mẫu, không phải khoảng dự báo cho từng quốc gia. "
        "Nhóm có n ≤ 1 không vẽ CI. Chạm hoặc di chuột vào điểm để xem mean, CI và n."
    )


def _render_scatter(filtered_df, selected_year, region_colors, mode):
    st.subheader(f"GDP và phát thải CO2 theo quốc gia năm {selected_year}")
    df = filtered_df.dropna(subset=["GDP", "CO2", "Population"])
    df = df[(df["GDP"] > 0) & (df["CO2"] > 0) & (df["Population"] > 0)]
    if df.empty:
        st.warning("Không đủ dữ liệu hợp lệ để vẽ biểu đồ tương quan.")
        return

    fig = px.scatter(
        df,
        x="GDP",
        y="CO2",
        size="Population",
        color="region",
        symbol="region",
        hover_name="name",
        log_x=True,
        log_y=True,
        size_max=40,
        labels={
            "GDP": "Tổng GDP (thang log)",
            "CO2": "Phát thải CO2 (nghìn tấn, thang log)",
            "Population": "Dân số",
            "region": "Khu vực",
        },
        color_discrete_map=region_colors,
        symbol_map=get_region_marker(mode),
    )
    fig.update_layout(**get_plotly_theme(), height=chart_height(500))

    try:
        band, reg = regression_confidence_band(
            np.log10(df["GDP"].to_numpy(dtype=float)),
            np.log10(df["CO2"].to_numpy(dtype=float)),
        )
        band_trace = go.Scatter(
            x=(10 ** band["x"]).tolist() + (10 ** band["x"].iloc[::-1]).tolist(),
            y=pd.concat([band["ci_upper"], band["ci_lower"].iloc[::-1]]).tolist(),
            mode="lines",
            fill="toself",
            fillcolor=_hex_to_rgba(palette()["text"], 0.12),
            line=dict(width=0),
            hoverinfo="skip",
            name="Dải tin cậy 95% (hồi quy)",
        )
        fit_trace = go.Scatter(
            x=(10 ** band["x"]).tolist(),
            y=(10 ** band["y_fit"]).tolist(),
            mode="lines",
            name="Đường hồi quy log–log",
            line=dict(color=palette()["text"], width=2, dash="dash"),
            hovertemplate=(
                "GDP: %{x:,.3g} USD"
                "<br>CO₂ khớp: %{y:,.3g} nghìn tấn"
                "<extra>Hồi quy</extra>"
            ),
        )
        fig = go.Figure(data=[band_trace, fit_trace] + list(fig.data), layout=fig.layout)
        show_chart(fig)
        note(
            f"Hồi quy log10(CO2) theo log10(GDP): hệ số góc {reg['slope']:.3f}, "
            f"Pearson r = {reg['r_value']:.3f} (trên thang log), p = {reg['p_value']:.3g}, n = {reg['n']:,}. "
            "Dải sáng là khoảng tin cậy 95% cho đường trung bình kỳ vọng. "
            "Các quốc gia lớn có thể kéo đường hồi quy, nên đọc cùng bong bóng ở trên."
        )
    except ValueError as error:
        show_chart(fig)
        st.caption(f"Không đủ dữ liệu hợp lệ để hồi quy GDP–CO2: {error}")

    note(
        "**Tương quan không đồng nghĩa nhân quả.** GDP và CO2 cùng tăng có thể do dân số, cơ cấu công nghiệp "
        "hoặc giá năng lượng. Biểu đồ chỉ mô tả quan hệ quan sát được trong năm đã chọn."
    )


def _render_correlation(filtered_df, selected_year):
    st.subheader(f"Ma trận tương quan giữa các chỉ số năm {selected_year}")
    note(
        "Tính trên năm đã chọn sau bộ lọc, loại từng cặp thiếu dữ liệu riêng. "
        "Spearman bền hơn với phân phối lệch vì dùng hạng thay vì giá trị gốc."
    )
    if filtered_df.empty:
        st.warning("Không có dữ liệu phù hợp với bộ lọc hiện tại để tính tương quan.")
        return

    pairs = correlation_pairs(filtered_df, ["GDP", "Population", "CO2", "total_electricity"])
    display = pd.DataFrame(
        {
            "Cặp biến": pairs["variable_1"] + " – " + pairs["variable_2"],
            "Pearson r": pairs["pearson_r"].round(3),
            "p (Pearson)": pairs["pearson_p_value"].map(lambda v: "N/A" if pd.isna(v) else f"{v:.3g}"),
            "Spearman ρ": pairs["spearman_rho"].round(3),
            "p (Spearman)": pairs["spearman_p_value"].map(lambda v: "N/A" if pd.isna(v) else f"{v:.3g}"),
            "n": pairs["n"].astype(int),
        }
    )
    st.dataframe(display, width="stretch", hide_index=True)
    st.caption(
        "p nhỏ cho thấy tương quan quan sát khó xảy ra nếu hai biến không liên hệ. "
        "p không đo độ mạnh của quan hệ; hãy đọc r hoặc ρ cho độ mạnh."
    )


def _add_reference_lines(fig, mean_pos, median_pos, mean_text, median_text):
    if mean_pos is not None and np.isfinite(mean_pos):
        fig.add_vline(
            x=float(mean_pos), line_color="#E8A33D", line_width=2,
            annotation_text=mean_text, annotation_position="top left",
        )
    if median_pos is not None and np.isfinite(median_pos):
        fig.add_vline(
            x=float(median_pos), line_color="#7FB77E", line_width=2, line_dash="dash",
            annotation_text=median_text, annotation_position="top right",
        )


@st.fragment
def _render_distribution(
    df_dash, filtered_df, selected_metric_key, selected_year, selected_region, selected_sub_region, selected_country, region_colors
):
    st.subheader("Phân phối: histogram và boxplot")
    note("Phân phối cho biết giá trị thường nằm ở đâu, lệch về phía nào và có quốc gia bất thường không.")

    metric_options = list(DISTRIBUTION_METRIC_LABELS.keys())
    default_index = metric_options.index(selected_metric_key) if selected_metric_key in metric_options else 0
    col_a, col_b = st.columns(2)
    metric = col_a.selectbox(
        "Chỉ số phân tích", metric_options, index=default_index,
        format_func=lambda k: DISTRIBUTION_METRIC_LABELS[k], key="distribution_metric_select",
    )
    hist_scale = col_b.selectbox("Histogram hiển thị", ["Tần suất", "Tỷ lệ (%)"], key="distribution_hist_scale_select")

    col_c, col_d = st.columns(2)
    use_log = col_c.checkbox("Thang log10 (cho biến lệch mạnh)", value=False, key="distribution_log_checkbox")
    box_group = col_d.selectbox("Boxplot nhóm theo", list(BOX_GROUP_OPTIONS), key="distribution_box_group_select")
    group_column = BOX_GROUP_COLUMNS.get(box_group)
    metric_label = DISTRIBUTION_METRIC_LABELS[metric]
    value_label = f"log10({metric_label})" if use_log else metric_label
    plot_col = "_plot_value"

    # Histogram luôn dùng năm đã chọn, để lựa chọn boxplot không làm đổi phạm vi của histogram.
    try:
        hist_df = prepare_distribution_frame(filtered_df, metric, positive_only=use_log).copy()
    except ValueError as error:
        st.warning(f"{error}")
        return
    if hist_df.empty:
        st.warning("Không đủ dữ liệu hợp lệ sau khi loại giá trị thiếu, vô cực hoặc ≤ 0 (thang log).")
        return

    dropped_non_positive = 0
    if use_log:
        full_count = len(prepare_distribution_frame(filtered_df, metric))
        dropped_non_positive = full_count - len(hist_df)

    hist_df[plot_col] = np.log10(hist_df[metric]) if use_log else hist_df[metric]
    summary = distribution_summary(hist_df[metric])

    scope = f"Histogram: năm {selected_year}, n = {summary['n']:,} quan sát hợp lệ."
    if dropped_non_positive:
        scope += f" Đã loại {dropped_non_positive:,} giá trị ≤ 0 để dùng thang log."
    st.caption(scope)

    # Đường tham chiếu nằm trong không gian đang vẽ. Với thang log, mean và median là của log10,
    # nên nhãn ghi rõ điều đó để không nhầm với mean của giá trị gốc.
    plot_mean = hist_df[plot_col].mean()
    plot_median = hist_df[plot_col].median()
    if use_log:
        mean_text, median_text = f"Mean log10: {plot_mean:.2f}", f"Median log10: {plot_median:.2f}"
    else:
        mean_text, median_text = f"Mean: {summary['mean']:,.2f}", f"Median: {summary['median']:,.2f}"

    fig_hist = px.histogram(
        hist_df,
        x=plot_col,
        nbins=30,
        histnorm="percent" if hist_scale == "Tỷ lệ (%)" else None,
        labels={plot_col: value_label, "count": "Số quan sát", "percent": "Tỷ lệ (%)"},
        color_discrete_sequence=[COLORS["primary"]],
        opacity=0.85,
    )
    _add_reference_lines(fig_hist, plot_mean, plot_median, mean_text, median_text)
    fig_hist.update_layout(**get_plotly_theme(), height=chart_height(420), bargap=0.05)
    show_chart(fig_hist)

    # Boxplot: không nhóm thì dùng chung dữ liệu năm đã chọn; nhóm theo Country thì gộp 2000–2019.
    if group_column is None:
        box_df = hist_df
    else:
        pool = _apply_cascade(df_dash, selected_region, selected_sub_region, selected_country) if group_column == "name" else filtered_df
        box_df = prepare_distribution_frame(pool, metric, group_column=group_column, positive_only=use_log).copy()
        box_df[plot_col] = np.log10(box_df[metric]) if use_log else box_df[metric]
        if group_column == "name":
            st.caption("Boxplot theo quốc gia gộp 2000–2019 để mỗi quốc gia có nhiều quan sát.")

    if group_column == "region":
        box_height = 420
    elif group_column == "name":
        box_height = min(1600, max(420, 24 * int(box_df[group_column].nunique()) + 140))
    else:
        box_height = 340

    box_labels = {plot_col: value_label, "region": "Khu vực", "name": "Quốc gia"}
    if group_column == "region":
        fig_box = px.box(box_df, x=plot_col, y="region", color="region", points="outliers",
                         color_discrete_map=region_colors, labels=box_labels)
        fig_box.update_layout(showlegend=False)
    elif group_column == "name":
        # Mỗi quốc gia một màu sẽ lặp màu và vô nghĩa, nên dùng một màu nhấn duy nhất.
        fig_box = px.box(box_df, x=plot_col, y="name", points="outliers", labels=box_labels)
        fig_box.update_traces(marker_color=COLORS["primary"], line_color=COLORS["primary"])
    else:
        fig_box = px.box(box_df, x=plot_col, points="outliers", labels=box_labels)
        fig_box.update_traces(marker_color=COLORS["primary"], line_color=COLORS["primary"])
        _add_reference_lines(fig_box, plot_mean, plot_median, mean_text, median_text)

    fig_box.update_layout(**get_plotly_theme(), height=chart_height(box_height, 0.8, 320))
    show_chart(fig_box)

    st.markdown("**Chỉ số tóm tắt (thang gốc)**")
    summary_table = pd.DataFrame(
        [
            {
                "Số quan sát": summary["n"],
                "Trung bình": round(summary["mean"], 2),
                "Trung vị": round(summary["median"], 2),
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
        group_summaries = group_distribution_summaries(pool, metric, group_column, positive_only=use_log)
        if not group_summaries.empty:
            group_summaries = group_summaries.sort_values("median", ascending=False)
            names = {group_column: "Khu vực" if group_column == "region" else "Quốc gia", "n": "Số quan sát",
                     "mean": "Trung bình", "median": "Trung vị", "q1": "Q1", "q3": "Q3",
                     "iqr": "IQR", "outlier_count": "Outlier"}
            st.markdown(f"**Tóm tắt theo {names[group_column].lower()}**")
            st.dataframe(
                group_summaries.loc[:, list(names)].rename(columns=names),
                width="stretch", hide_index=True, height=320,
            )

    st.markdown(
        """
        **Cách đọc**

        - **Histogram:** cột cao là khoảng giá trị có nhiều quan sát. Đuôi dài về phải thường làm mean lớn hơn median.
        - **Mean và median:** mean nhạy với outlier, median bền hơn. Khoảng cách giữa chúng là dấu hiệu nhanh của độ lệch.
        - **Boxplot:** hộp chứa 50% quan sát giữa (Q1 đến Q3), vạch trong hộp là median, râu kéo tới 1.5×IQR. Điểm ngoài râu là outlier cần kiểm tra, không mặc định là lỗi dữ liệu.
        - **Thang log10:** dùng cho biến lệch mạnh như GDP hay dân số. Khi bật, mean và median được tính trên log10 và nhãn ghi rõ điều đó.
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
    mode = get_color_mode()
    region_colors = get_region_hex_colors(mode)

    _render_time_series(df_dash, selected_metric_key, selected_region, selected_sub_region, selected_country, region_colors, mode)
    st.markdown("---")

    _render_scatter(filtered_df, selected_year, region_colors, mode)
    st.markdown("---")
    
    _render_correlation(filtered_df, selected_year)
    st.markdown("---")
    
    _render_distribution(
        df_dash, filtered_df, selected_metric_key, selected_year,
        selected_region, selected_sub_region, selected_country, region_colors,
    )
