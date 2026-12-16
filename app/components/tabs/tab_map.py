import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config.color_modes import get_color_mode, get_continuous_scale, get_metric_family, get_region_hex_colors
from config.theme import METRIC_LABELS, chart_height, get_plotly_theme, ink, note, palette, show_chart, value_font

PERCENT_KEYS = {"renewable", "no_renewable"}
UNIT_LABELS = {
    "CO2": "nghìn tấn",
    "co2_per_capita": "tấn/người",
    "total_electricity": "TWh",
    "electricity_per_capita_kwh": "kWh/người",
    "gdp_per_capita": "USD/người",
    "GDP": "USD",
    "Population": "người",
}
ABBREVIATE_KEYS = {"GDP", "Population"}


def format_value(value, key) -> str:
    if pd.isna(value):
        return "Không có dữ liệu"
    if key in PERCENT_KEYS:
        return f"{value:,.2f}%"
    unit = UNIT_LABELS.get(key, "")
    if key in ABBREVIATE_KEYS:
        if abs(value) >= 1e9:
            return f"{value / 1e9:,.2f} tỉ {unit}".strip()
        if abs(value) >= 1e6:
            return f"{value / 1e6:,.2f} triệu {unit}".strip()
    return f"{value:,.2f} {unit}".strip()

def _axis_upper(series, pad=1.15) -> float:
    top = series.max()
    return float(top) * pad if pd.notna(top) and top > 0 else 1.0

def _text_format(key) -> str:
    return "%{text:,.1f}%" if key in PERCENT_KEYS else "%{text:,.2f}"

def _render_subregion(metric_df, key, label, year, region_colors):
    if not {"sub-region", "region"}.issubset(metric_df.columns):
        return
    sub = (
        metric_df.dropna(subset=["sub-region", "region"])
        .groupby(["sub-region", "region"])[key]
        .agg(mean_val="mean", n_countries="count")
        .reset_index()
        .sort_values("mean_val", ascending=True)
    )
    if sub.empty:
        return

    st.subheader(f"{label} trung bình theo tiểu khu vực năm {year}")
    note("Mỗi thanh là trung bình giản đơn của các quốc gia trong một tiểu khu vực, thanh dài nhất nằm trên cùng. Trung bình giản đơn không tính quy mô, nên quốc gia nhỏ có trọng số ngang quốc gia lớn.")
    
    fig = px.bar(
        sub,
        x="mean_val",
        y="sub-region",
        orientation="h",
        color="region",
        color_discrete_map=region_colors,
        hover_data={"mean_val": False, "sub-region": False, "region": True, "n_countries": True},
        labels={"sub-region": "Tiểu khu vực", "region": "Khu vực", "mean_val": label, "n_countries": "Số quốc gia"},
    )
    fig.update_layout(**get_plotly_theme(), height=chart_height(max(360, len(sub) * 32), 0.9, 300))
    fig.update_yaxes(categoryorder="array", categoryarray=sub["sub-region"].tolist(), automargin=True)
    fig.update_xaxes(range=[0, _axis_upper(sub["mean_val"])])
    show_chart(fig)

    table = sub.sort_values("mean_val", ascending=False).copy()
    table["formatted"] = table["mean_val"].apply(lambda v: format_value(v, key))
    with st.expander("Bảng số liệu đầy đủ"):
        st.dataframe(
            table[["sub-region", "region", "formatted", "n_countries"]].rename(
                columns={
                    "sub-region": "Tiểu khu vực",
                    "region": "Khu vực",
                    "formatted": "Giá trị trung bình",
                    "n_countries": "Số quốc gia",
                }
            ),
            width="stretch",
            hide_index=True,
        )

def _render_subregion_countries(df_dash, selected_region, selected_sub_region, key, label, scale):
    """Các quốc gia trong tiểu khu vực, animation theo năm 2000–2019 (nhấn ▶ để chạy)."""
    pool = df_dash[df_dash["sub-region"] == selected_sub_region]
    if selected_region != "Tất cả":
        pool = pool[pool["region"] == selected_region]
    pool = pool.dropna(subset=[key])
    if pool.empty:
        st.warning("Không có dữ liệu cho tiểu khu vực này.")
        return

    st.subheader(f"{label} của các quốc gia trong {selected_sub_region} giai đoạn 2000–2019")
    note("Nhấn ▶ để xem các quốc gia thay đổi qua từng năm. Thang trục ngang cố định cho cả giai đoạn 2000-2019, nên các năm có thể được so sánh trực tiếp. Quốc gia được sắp theo giá trị trung bình cả giai đoạn.")

    order = pool.groupby("name")[key].mean().sort_values().index.tolist()
    pool = pool.sort_values("year").assign(_series=selected_sub_region)
    accent = palette()["accent"]
    fig = px.bar(
        pool,
        x=key,
        y="name",
        color="_series",
        color_discrete_sequence=[accent],
        orientation="h",
        animation_frame="year",
        animation_group="name",
        category_orders={"name": order},
        range_x=[0, _axis_upper(pool[key])],
        text=key,
        labels={key: label, "name": "Quốc gia", "year": "Năm"},
    )
    fig.update_traces(texttemplate=_text_format(key), textposition="outside", cliponaxis=False, textfont=value_font())
    fig.update_layout(
        **get_plotly_theme(),
        height=chart_height(max(360, len(order) * 30 + 140), 0.9, 300),
        showlegend=False,
    )
    fig.update_yaxes(automargin=True)
    show_chart(fig)


def _render_subregion_block(
    metric_df, df_dash, key, label, year, region_colors, scale, selected_region, selected_sub_region
):
    if selected_sub_region == "Tất cả":
        _render_subregion(metric_df, key, label, year, region_colors)
        return

    _render_subregion_countries(df_dash, selected_region, selected_sub_region, key, label, scale)

def _render_top10(metric_df, key, label, scale):
    top10 = metric_df.nlargest(10, key)
    if top10.empty:
        return
    st.subheader(f"Top 10 quốc gia dẫn đầu về {label}")
    fig = px.bar(
        top10,
        x=key,
        y="name",
        orientation="h",
        color=key,
        color_continuous_scale=scale,
        labels={key: label, "name": "Quốc gia"},
        text=key,
    )
    fig.update_traces(texttemplate=_text_format(key), textposition="outside", cliponaxis=False, textfont=value_font())
    fig.update_layout(**get_plotly_theme(), height=chart_height(420, 0.9, 320), coloraxis_showscale=False)
    fig.update_yaxes(categoryorder="total ascending", automargin=True)
    fig.update_xaxes(range=[0, _axis_upper(top10[key])])
    show_chart(fig)


def _render_country_trend(df_dash, country, key, label, scale):
    st.subheader(f"{label} của {country} giai đoạn 2000–2019")
    ts = df_dash[df_dash["name"] == country].dropna(subset=[key]).sort_values("year")
    if ts.empty:
        st.warning("Không có dữ liệu cho quốc gia này.")
        return

    fig = px.bar(
        ts,
        x="year",
        y=key,
        color=key,
        color_continuous_scale=scale,
        text=key,
        labels={"year": "Năm", key: label},
    )
    fig.update_traces(selector=dict(type="bar"), texttemplate=_text_format(key), textposition="outside", cliponaxis=False, textfont=value_font())
    fig.add_trace(
        go.Scatter(
            name="Xu hướng",
            x=ts["year"],
            y=ts[key],
            mode="lines+markers",
            line=dict(color=palette()["text"], width=2),
            marker=dict(color=palette()["text"], size=6),
            hovertemplate="Năm %{x}<br>%{y:,.2f}<extra>Xu hướng</extra>",
        )
    )
    fig.update_layout(**get_plotly_theme(), height=chart_height(400), coloraxis_showscale=False)
    fig.update_xaxes(dtick=2)
    fig.update_yaxes(range=[0, _axis_upper(ts[key], 1.25)])
    show_chart(fig)
    note("Đường nối đỉnh các cột thể hiện xu hướng: đi lên là tăng, đi xuống là giảm. Chiều cao mỗi cột là giá trị thực của năm đó, không làm mịn hay nội suy. Năm thiếu dữ liệu sẽ không có cột.")

def render_tab_map(
    df_dash,
    filtered_df,
    selected_metric_key,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
):
    key = selected_metric_key
    label = METRIC_LABELS[key]
    st.subheader(f"Phân bố toàn cầu theo {label} năm {selected_year}")
    note("Bản đồ cho thấy phân bố địa lý và các quốc gia trọng điểm. Cuộn để phóng to, kéo để di chuyển, nhấp đúp để về khung ban đầu. Biểu đồ xếp hạng bên dưới cho thấy mức chênh lệch thực tế.")

    if key not in filtered_df.columns:
        st.warning("Chỉ số này không có trong dữ liệu.")
        return
    metric_df = filtered_df.dropna(subset=[key])
    if metric_df.empty:
        st.warning("Không có dữ liệu cho chỉ số này trong bộ lọc hiện tại.")
        return

    mode = get_color_mode()
    region_colors = get_region_hex_colors(mode)
    scale = get_continuous_scale(get_metric_family(key), mode)

    map_df = metric_df.dropna(subset=["alpha-3"]).copy()
    missing_code = len(metric_df) - len(map_df)
    map_df["Formatted_Metric"] = map_df[key].apply(lambda v: format_value(v, key))
    map_df["Formatted_GDP"] = map_df["GDP"].apply(lambda v: format_value(v, "GDP")) if "GDP" in map_df else "N/A"
    map_df["Formatted_Population"] = (
        map_df["Population"].apply(lambda v: format_value(v, "Population")) if "Population" in map_df else "N/A"
    )

    if not map_df.empty:
        fig_map = px.choropleth(
            map_df,
            locations="alpha-3",
            color=key,
            hover_name="name",
            custom_data=["Formatted_Metric", "Formatted_GDP", "Formatted_Population", "region", "sub-region"],
            color_continuous_scale=scale,
            labels={key: label},
        )
        fig_map.update_traces(
            hovertemplate=(
                "<b>%{hovertext}</b><br>"
                "Khu vực: %{customdata[3]} · %{customdata[4]}<br>"
                "Dân số: %{customdata[2]}<br>"
                "Tổng GDP: %{customdata[1]}<br>"
                f"{label}: <b>%{{customdata[0]}}</b><extra></extra>"
            )
        )
        fig_map.update_layout(
            **get_plotly_theme(),
            height=chart_height(560, 0.8, 340),
            geo=dict(
                bgcolor="rgba(0,0,0,0)",
                showland=True,
                landcolor="rgba(236, 232, 222, 0.04)",
                subunitcolor="rgba(236, 232, 222, 0.12)",
                countrycolor="rgba(236, 232, 222, 0.12)",
                showframe=False,
                showcoastlines=True,
                coastlinecolor="rgba(236, 232, 222, 0.15)",
                projection_type="natural earth",
            ),
            coloraxis_colorbar=dict(
                title=dict(text=label, side="top", font=dict(color=ink())),
                tickfont=dict(color=ink()),
                orientation="h",
                y=-0.02,
                x=0.5,
                xanchor="center",
                len=0.6,
                thickness=10,
            ),
        )
        if selected_region != "Tất cả" or selected_sub_region != "Tất cả" or selected_country != "Tất cả":
            fig_map.update_geos(fitbounds="locations", visible=True)
        show_chart(fig_map, scroll_zoom=True)
    else:
        st.warning("Không có quốc gia nào có mã ISO để vẽ bản đồ.")

    if missing_code:
        st.caption(f"{missing_code} dòng không có mã quốc gia nên không hiển thị trên bản đồ. Các biểu đồ khác vẫn đầy đủ dữ liệu.")
    st.markdown("---")

    if selected_country == "Tất cả":
        _render_subregion_block(
            metric_df, df_dash, key, label, selected_year, region_colors, scale,
            selected_region, selected_sub_region,
        )
        _render_top10(metric_df, key, label, scale)
    else:
        _render_country_trend(df_dash, selected_country, key, label, scale)
