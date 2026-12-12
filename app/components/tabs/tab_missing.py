import plotly.express as px
import streamlit as st

from config.color_modes import get_color_mode, get_region_dash, get_region_hex_colors
from config.theme import METRIC_LABELS, get_plotly_theme


def _get_missing_color(mode: str) -> str:
    """Missing-data color: distinct from low-value colors (grey hatch handled via legend note)."""
    mode_colors = {
        "Standard": "#808080",
        "Colorblind-Safe Universal": "#6b7280",
        "Deuteranopia/Protanopia Safe": "#6b7280",
        "Tritanopia Safe": "#6b7280",
    }
    return mode_colors.get(mode, "#808080")


def render_tab_missing(df_full):
    st.header("Phân tích độ tin cậy và dữ liệu khuyết thiếu từ năm 1960 đến năm 2019")
    st.info(
        "💡 Đánh giá mức độ đứt gãy dữ liệu ở giai đoạn 1960–1999 so với giai đoạn đầy đủ từ năm 2000 trở đi."
    )

    mode = get_color_mode()
    region_hex = get_region_hex_colors(mode)
    dash_map = get_region_dash(mode)
    missing_color = _get_missing_color(mode)

    missing_pct = (df_full.isnull().mean() * 100).round(2).reset_index()
    missing_pct.columns = ["Mã biến", "Tỷ lệ khuyết thiếu (%)"]
    missing_pct["Tên biến dữ liệu"] = missing_pct["Mã biến"].map(lambda x: METRIC_LABELS.get(x, x))

    st.subheader("**Bảng tỷ lệ dữ liệu thiếu toàn dải từ năm 1960 đến năm 2019**")
    st.dataframe(
        missing_pct[["Tên biến dữ liệu", "Tỷ lệ khuyết thiếu (%)"]],
        width="stretch",
        hide_index=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    st.subheader("**Biểu đồ trực quan tỷ lệ khuyết thiếu của các biến trong dữ liệu**")
    fig_miss_bar = px.bar(
        missing_pct,
        x="Tên biến dữ liệu",
        y="Tỷ lệ khuyết thiếu (%)",
        color="Mã biến",
        color_discrete_sequence=[missing_color],
        text="Tỷ lệ khuyết thiếu (%)",
        range_y=[0, 100],
        labels={"Mã biến": "Biến", "Tỷ lệ khuyết thiếu (%)": "Tỷ lệ thiếu (%)"},
    )
    fig_miss_bar.update_traces(texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False)
    fig_miss_bar.update_layout(**get_plotly_theme(), height=450)
    fig_miss_bar.update_yaxes(range=[0, 100])
    st.plotly_chart(fig_miss_bar, width="stretch")
    st.markdown("---")

    st.subheader("Diễn biến tỷ lệ thiếu dữ liệu của các biến chính qua các năm")
    yearly_missing = (
        df_full.groupby("year")[["total_electricity", "renewable", "CO2"]]
        .apply(lambda x: x.isnull().mean() * 100)
        .reset_index()
    )
    # Redundant encoding: distinct line dashes per variable (not only color)
    fig_miss_time = px.line(
        yearly_missing,
        x="year",
        y=["total_electricity", "renewable", "CO2"],
        labels={"value": "Tỷ lệ thiếu (%)", "year": "Năm", "variable": "Biến dữ liệu"},
        color_discrete_map={
            "total_electricity": region_hex.get("Africa", "#e74c3c"),
            "renewable": region_hex.get("Asia", "#2ecc71"),
            "CO2": region_hex.get("Europe", "#f1c40f"),
        },
    )
    dash_by_var = {
        "total_electricity": dash_map.get("Africa", "solid"),
        "renewable": dash_map.get("Asia", "dash"),
        "CO2": dash_map.get("Europe", "dot"),
    }
    for trace in fig_miss_time.data:
        if hasattr(trace, "line") and trace.line is not None:
            if trace.name in dash_by_var:
                trace.line.dash = dash_by_var[trace.name]
    fig_miss_time.update_layout(**get_plotly_theme(), height=400)
    fig_miss_time.update_yaxes(range=[0, 100])
    st.plotly_chart(fig_miss_time, width="stretch")