import plotly.express as px
import streamlit as st

from config.theme import METRIC_LABELS, get_plotly_theme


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

    ts_df = df_dash.copy()
    if selected_region != "Tất cả":
        ts_df = ts_df[ts_df["region"] == selected_region]
    if selected_sub_region != "Tất cả":
        ts_df = ts_df[ts_df["sub-region"] == selected_sub_region]
    if selected_country != "Tất cả":
        ts_df = ts_df[ts_df["name"] == selected_country]

    ts_grouped = (
        ts_df.groupby(["year", "region"], as_index=False)[selected_metric_key]
        .mean()
        .dropna(subset=[selected_metric_key])
    )
    fig_line = px.line(
        ts_grouped,
        x="year",
        y=selected_metric_key,
        color="region",
        markers=True,
        labels={"year": "Năm", selected_metric_key: METRIC_LABELS[selected_metric_key], "region": "Khu vực"},
        color_discrete_sequence=["#533afd", "#2ecc71", "#f1c40f", "#e74c3c", "#e67e22"],
    )
    fig_line.update_layout(**get_plotly_theme(), height=450)
    st.plotly_chart(fig_line, width="stretch")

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
        )
        fig_scatter.update_layout(**get_plotly_theme(), height=500)
        st.plotly_chart(fig_scatter, width="stretch")
    else:
        st.warning("⚠️ Không đủ dữ liệu hợp lệ để hiển thị biểu đồ tương quan.")