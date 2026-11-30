import pandas as pd
import plotly.express as px
import streamlit as st

from config.theme import CUSTOM_COLOR_SCALE, METRIC_LABELS, get_plotly_theme


def _convert_units(val, key):
    if pd.isna(val):
        return "Không có dữ liệu"
    if "%" in METRIC_LABELS.get(key, "") or "renewable" in key:
        return f"{val:.2f}%"
    if val >= 1_000_000_000:
        return f"{val / 1_000_000_000:.2f} tỉ"
    if val >= 1_000_000:
        return f"{val / 1_000_000:.2f} triệu"
    return f"{val:,.2f}"


def render_tab_map(
    df_dash,
    filtered_df,
    selected_metric_key,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
):
    st.subheader(
        f"Phân bố không gian toàn cầu theo {METRIC_LABELS[selected_metric_key]} năm {selected_year}"
    )
    st.info(
        "💡 Trực quan hóa không gian giúp nhà hoạch định chiến lược nhận diện nhanh các quốc gia trọng điểm."
    )

    if filtered_df.empty:
        st.warning("⚠️ Không có dữ liệu phù hợp với bộ lọc hiện tại.")
        return

    plot_df = filtered_df.copy()
    plot_df["Formatted_Metric"] = plot_df[selected_metric_key].apply(
        lambda x: _convert_units(x, selected_metric_key)
    )
    plot_df["Formatted_GDP"] = (
        plot_df["GDP"].apply(lambda x: _convert_units(x, "GDP"))
        if "GDP" in plot_df.columns
        else "N/A"
    )
    plot_df["Formatted_Population"] = (
        plot_df["Population"].apply(lambda x: _convert_units(x, "Population"))
        if "Population" in plot_df.columns
        else "N/A"
    )

    fig_map = px.choropleth(
        plot_df,
        locations="alpha-3",
        color=selected_metric_key,
        hover_name="name",
        custom_data=[
            "Formatted_Metric",
            "Formatted_GDP",
            "Formatted_Population",
            "region",
            "sub-region",
        ],
        color_continuous_scale=CUSTOM_COLOR_SCALE,
        labels={selected_metric_key: METRIC_LABELS[selected_metric_key]},
    )
    fig_map.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br><br>"
            "- Khu vực: %{customdata[3]}<br>"
            "- Tiểu khu vực: %{customdata[4]}<br>"
            "- Dân số: %{customdata[2]}<br>"
            "- Tổng GDP: %{customdata[1]}<br>"
            f"- {METRIC_LABELS[selected_metric_key]}: <b>%{{customdata[0]}}</b><extra></extra>"
        )
    )
    fig_map.update_layout(
        **get_plotly_theme(),
        height=777,
        geo=dict(
            bgcolor="rgba(0,0,0,0)",
            showland=True,
            landcolor="rgba(128, 128, 128, 0.12)",
            subunitcolor="rgba(128, 128, 128, 0.2)",
            countrycolor="rgba(128, 128, 128, 0.2)",
            showframe=True,
            showcoastlines=True,
            projection_type="natural earth",
        ),
        coloraxis_colorbar=dict(
            title=dict(text=METRIC_LABELS[selected_metric_key], side="top"),
            orientation="h",
            y=0.02,
            x=0.5,
            xanchor="center",
            len=0.6,
        ),
    )
    if selected_region != "Tất cả" or selected_sub_region != "Tất cả" or selected_country != "Tất cả":
        fig_map.update_geos(fitbounds="locations", visible=True)
    st.plotly_chart(fig_map, width="stretch")

    if selected_country == "Tất cả":
        st.markdown("---")
        st.subheader(f"Top 10 quốc gia dẫn đầu về {METRIC_LABELS[selected_metric_key]}")
        top10 = filtered_df.nlargest(10, selected_metric_key).dropna(subset=[selected_metric_key])
        if not top10.empty:
            fig_top10 = px.bar(
                top10,
                x=selected_metric_key,
                y="name",
                orientation="h",
                color=selected_metric_key,
                color_continuous_scale=CUSTOM_COLOR_SCALE,
                labels={selected_metric_key: METRIC_LABELS[selected_metric_key], "name": "Quốc gia"},
            )
            fig_top10.update_layout(yaxis={"categoryorder": "total ascending"})
            fig_top10.update_layout(**get_plotly_theme(), height=400)
            st.plotly_chart(fig_top10, width="stretch")

    if selected_country != "Tất cả":
        st.markdown("---")
        st.subheader(
            f"{METRIC_LABELS[selected_metric_key]} của {selected_country} từ năm 2000 đến năm 2019"
        )
        country_ts = df_dash[df_dash["name"] == selected_country].copy()
        if selected_metric_key in country_ts.columns:
            country_ts = country_ts.dropna(subset=[selected_metric_key]).sort_values("year")
        if not country_ts.empty:
            fig_country = px.bar(
                country_ts,
                x="year",
                y=selected_metric_key,
                color=selected_metric_key,
                color_continuous_scale=CUSTOM_COLOR_SCALE,
                labels={"year": "Năm", selected_metric_key: METRIC_LABELS[selected_metric_key]},
            )
            fig_country.update_layout(**get_plotly_theme(), height=400)
            st.plotly_chart(fig_country, width="stretch")
        else:
            st.warning("⚠️ Không có dữ liệu cho quốc gia này.")