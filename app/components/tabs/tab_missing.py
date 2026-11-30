import plotly.express as px
import streamlit as st

from config.theme import CUSTOM_COLOR_SCALE, METRIC_LABELS, get_plotly_theme


def render_tab_missing(df_full):
    st.header("Phân tích độ tin cậy và dữ liệu khuyết thiếu từ năm 1960 đến năm 2019")
    st.info(
        "💡 Đánh giá mức độ đứt gãy dữ liệu ở giai đoạn 1960–1999 so với giai đoạn đầy đủ từ năm 2000 trở đi."
    )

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
        color="Tỷ lệ khuyết thiếu (%)",
        color_continuous_scale=CUSTOM_COLOR_SCALE,
        range_y=[0, 100],
    )
    fig_miss_bar.update_layout(**get_plotly_theme(), height=450)
    st.plotly_chart(fig_miss_bar, width="stretch")
    st.markdown("---")

    st.subheader("Diễn biến tỷ lệ thiếu dữ liệu của các biến chính qua các năm")
    yearly_missing = (
        df_full.groupby("year")[["total_electricity", "renewable", "CO2"]]
        .apply(lambda x: x.isnull().mean() * 100)
        .reset_index()
    )
    fig_miss_time = px.line(
        yearly_missing,
        x="year",
        y=["total_electricity", "renewable", "CO2"],
        labels={"value": "Tỷ lệ thiếu (%)", "year": "Năm", "variable": "Biến dữ liệu"},
        color_discrete_map={"total_electricity": "#e74c3c", "renewable": "#2ecc71", "CO2": "#f1c40f"},
    )
    fig_miss_time.update_layout(**get_plotly_theme(), height=400)
    st.plotly_chart(fig_miss_time, width="stretch")