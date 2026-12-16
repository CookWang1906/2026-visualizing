import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config.color_modes import OKABE
from config.theme import METRIC_LABELS, chart_height, get_plotly_theme, ink, note, palette, show_chart, value_font

LABELS = {
    **METRIC_LABELS,
    "GDP": "Tổng GDP (USD)",
    "Population": "Dân số (người)",
}
ANALYSIS_COLS = [
    "CO2", "co2_per_capita", "renewable", "no_renewable", "total_electricity",
    "electricity_per_capita_kwh", "gdp_per_capita", "GDP", "Population",
]
# Ba biến chính theo dõi qua thời gian. Màu lấy từ bộ Okabe–Ito, kèm kiểu nét để không chỉ dựa vào màu.
TREND_COLS = ["total_electricity", "renewable", "CO2"]
TREND_STYLE = {
    "total_electricity": (OKABE["sky"], "solid"),
    "renewable": (OKABE["green"], "dash"),
    "CO2": (OKABE["orange"], "dot"),
}


def render_tab_missing(df_full):
    note("Giai đoạn trước năm 2000 thiếu nhiều dữ liệu hơn hẳn. Các biểu đồ ở tab 1 và tab 2 chỉ dùng giá trị đã có, không điền thêm, nên độ tin cậy của chúng phụ thuộc vào các biểu đồ dưới đây")

    cols = [c for c in ANALYSIS_COLS if c in df_full.columns]
    missing = (df_full[cols].isnull().mean() * 100).round(1)
    table = (
        missing.rename("Tỷ lệ thiếu (%)")
        .rename_axis("Biến")
        .reset_index()
        .assign(**{"Tên biến": lambda d: d["Biến"].map(lambda c: LABELS.get(c, c))})
        .sort_values("Tỷ lệ thiếu (%)", ascending=False)
    )

    st.subheader("Tỷ lệ dữ liệu thiếu theo biến")
    fig_bar = px.bar(
        table,
        x="Tỷ lệ thiếu (%)",
        y="Tên biến",
        orientation="h",
        text="Tỷ lệ thiếu (%)",
        labels={"Tên biến": "Biến"},
    )
    fig_bar.update_traces(marker_color=palette()["muted"], texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False, textfont=value_font())
    fig_bar.update_layout(**get_plotly_theme(), height=chart_height(420, 0.9, 320))
    fig_bar.update_yaxes(categoryorder="total ascending", automargin=True)
    fig_bar.update_xaxes(range=[0, 105])
    show_chart(fig_bar)

    with st.expander("Bảng số liệu đầy đủ"):
        st.dataframe(
            table[["Tên biến", "Tỷ lệ thiếu (%)"]],
            width="stretch",
            hide_index=True,
        )

    st.subheader("Diễn biến tỷ lệ thiếu theo năm")
    yearly = (df_full[TREND_COLS].isnull().groupby(df_full["year"]).mean() * 100).reset_index()
    fig_time = go.Figure()
    for col in TREND_COLS:
        color, dash = TREND_STYLE[col]
        fig_time.add_trace(
            go.Scatter(
                x=yearly["year"],
                y=yearly[col],
                name=LABELS[col],
                mode="lines",
                line=dict(color=color, dash=dash, width=2),
                hovertemplate="%{x}: %{y:.1f}%<extra>" + LABELS[col] + "</extra>",
            )
        )
    fig_time.update_layout(**get_plotly_theme(), height=chart_height(380), xaxis_title="Năm", yaxis_title="Tỷ lệ thiếu (%)")
    fig_time.update_yaxes(range=[0, 100])
    show_chart(fig_time)
    note("Đường đứt quãng ở những năm không có dữ liệu. Biểu đồ không nối qua khoảng trống để tránh tạo xu hướng giả.")

    st.subheader("Mức thiếu theo khu vực và biến")
    sub = df_full.dropna(subset=["region"])
    matrix = sub[TREND_COLS].isnull().groupby(sub["region"]).mean() * 100
    fig_heat = px.imshow(
        matrix.values,
        x=[LABELS[c] for c in TREND_COLS],
        y=matrix.index.tolist(),
        zmin=0,
        zmax=100,
        color_continuous_scale="Cividis",
        text_auto=".0f",
        aspect="auto",
        labels={"color": "Tỷ lệ thiếu (%)"},
    )
    fig_heat.update_traces(textfont=dict(color=ink()))
    fig_heat.update_layout(**get_plotly_theme(), height=chart_height(340, 0.9, 260))
    show_chart(fig_heat)

    st.markdown("---")
    st.subheader("Phương án xử lý")
    note(
        "**1. Không điền khuyết cho biểu đồ mô tả.** Khoảng trống được giữ nguyên, tránh tạo đỉnh giả và giảm phương sai giả.  \n"
        "**2. Loại theo cặp hoặc theo quan sát.** Tương quan loại từng cặp thiếu; khoảng tin cậy chỉ tính trên quốc gia có giá trị.  \n"
        "**3. Nếu cần mô hình hóa,** nên dùng multiple imputation và báo cáo rõ cơ chế giả định (MCAR, MAR hay MNAR). "
        "Biểu đồ này không đủ để phân biệt MAR với MNAR."
    )
