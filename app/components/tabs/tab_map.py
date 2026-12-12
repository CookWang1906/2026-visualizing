import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config.color_modes import get_color_mode, get_continuous_scale, get_metric_family, get_region_hex_colors
from config.theme import METRIC_LABELS, get_plotly_theme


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

    mode = get_color_mode()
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

    color_scale = get_continuous_scale(get_metric_family(selected_metric_key), mode)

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
        color_continuous_scale=color_scale,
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

    # Nhiều quốc gia: xếp hạng tiểu khu vực theo giá trị trung bình (cột ngang, dài nhất nằm trên cùng) + bảng số liệu.
    # Một quốc gia: ẩn biểu đồ này, chỉ còn biểu đồ 2000-2019 của quốc gia ở phía dưới.
    region_colors = get_region_hex_colors(mode)
    if selected_metric_key in filtered_df.columns:
        if selected_country == "Tất cả":
            if "sub-region" in filtered_df.columns and "region" in filtered_df.columns:
                subregional = (
                    filtered_df.dropna(subset=[selected_metric_key, "sub-region", "region"])
                    .groupby(["sub-region", "region"])[selected_metric_key]
                    .agg(mean_val="mean", n_countries="count")
                    .reset_index()
                    .sort_values("mean_val", ascending=True)
                )
                if not subregional.empty:
                    st.markdown("---")
                    st.subheader(
                        f"{METRIC_LABELS[selected_metric_key]} trung bình theo tiểu khu vực năm {selected_year}"
                    )
                    st.caption(
                        "Mỗi cột là giá trị trung bình của chỉ số các quốc gia thuộc một tiểu khu vực, biểu đồ được xếp hạng giảm dần."
                    )
                    fig_subregion = px.bar(
                        subregional,
                        x="mean_val",
                        y="sub-region",
                        orientation="h",
                        color="region",
                        color_discrete_map=region_colors,
                        hover_data={
                            "mean_val": False,
                            "sub-region": False,
                            "region": True,
                            "n_countries": True,
                        },
                        labels={
                            "sub-region": "Tiểu khu vực",
                            "region": "Khu vực",
                            "mean_val": METRIC_LABELS[selected_metric_key],
                            "n_countries": "Số quốc gia",
                        },
                    )
                    fig_subregion.update_layout(**get_plotly_theme(), height=max(380, len(subregional) * 32))
                    fig_subregion.update_yaxes(
                        categoryorder="array",
                        categoryarray=subregional["sub-region"].tolist(),
                    )
                    sub_max = subregional["mean_val"].max()
                    fig_subregion.update_xaxes(range=[0, sub_max * 1.15 if sub_max and sub_max > 0 else 1])
                    st.plotly_chart(fig_subregion, width="stretch")

                    st.caption(
                        "Bảng số liệu đầy đủ của biểu đồ trên:"
                    )
                    ranking_table = subregional.copy()
                    ranking_table["formatted_mean"] = ranking_table["mean_val"].apply(
                        lambda x: _convert_units(x, selected_metric_key)
                    )
                    st.dataframe(
                        ranking_table[["sub-region", "region", "formatted_mean", "n_countries"]].rename(
                            columns={
                                "sub-region": "Tiểu khu vực",
                                "region": "Khu vực",
                                "formatted_mean": "Giá trị trung bình",
                                "n_countries": "Số quốc gia",
                            }
                        ),
                        width="stretch",
                        hide_index=True,
                    )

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
                color_continuous_scale=color_scale,
                labels={selected_metric_key: METRIC_LABELS[selected_metric_key], "name": "Quốc gia"},
                text=selected_metric_key,
            )
            fig_top10.update_traces(
                texttemplate="%{text:,.1f}%" if selected_metric_key in {"renewable", "no_renewable"} else "%{text:,.2f}",
                textposition="outside",
                cliponaxis=False,
            )
            fig_top10.update_layout(**get_plotly_theme(), height=400)
            fig_top10.update_yaxes(categoryorder="total ascending")
            fig_top10.update_xaxes(range=[0, top10[selected_metric_key].max() * 1.15])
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
                color_continuous_scale=color_scale,
                text=selected_metric_key,
                labels={"year": "Năm", selected_metric_key: METRIC_LABELS[selected_metric_key]},
            )
            fig_country.update_traces(
                texttemplate="%{text:,.1f}%" if selected_metric_key in {"renewable", "no_renewable"} else "%{text:,.2f}",
                textposition="outside",
                cliponaxis=False,
            )
            fig_country.add_trace(
                go.Scatter(
                    name="Xu hướng (nối đỉnh cột)",
                    x=country_ts["year"],
                    y=country_ts[selected_metric_key],
                    mode="lines+markers",
                    line=dict(color="#ffffff", width=2.5),
                    marker=dict(color="#ffffff", size=6),
                    hovertemplate=(
                        "%{x}<br>Giá trị: %{y:,.1f}%<extra>Xu hướng</extra>"
                        if selected_metric_key in {"renewable", "no_renewable"}
                        else "%{x}<br>Giá trị: %{y:,.2f}<extra>Xu hướng</extra>"
                    ),
                )
            )
            fig_country.update_layout(**get_plotly_theme(), height=400)
            fig_country.update_yaxes(range=[0, country_ts[selected_metric_key].max() * 1.25])
            st.plotly_chart(fig_country, width="stretch")
            st.caption(
                "Đường trắng nối đỉnh các cột theo từng năm cho thấy xu hướng tăng/giảm của chỉ số: "
                "đường đi lên là chỉ số tăng qua các năm, đi xuống là giảm, đi ngang là ổn định. "
                "Chiều cao mỗi cột vẫn là giá trị thực của năm đó (đường không làm mịn hay thay đổi dữ liệu). "
                "Con số phía trên mỗi cột là giá trị của năm tương ứng."
            )
        else:
            st.warning("⚠️ Không có dữ liệu cho quốc gia này.")