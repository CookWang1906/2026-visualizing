import pandas as pd
import streamlit as st


def render_kpi(
    df_dash,
    filtered_df,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
):
    avg_co2 = filtered_df["CO2"].mean() if "CO2" in filtered_df.columns else 0
    avg_renew = filtered_df["renewable"].mean() if "renewable" in filtered_df.columns else 0
    avg_gdp = filtered_df["gdp_per_capita"].mean() if "gdp_per_capita" in filtered_df.columns else 0

    prev_df = df_dash[df_dash["year"] == selected_year - 1].copy()
    if selected_region != "Tất cả":
        prev_df = prev_df[prev_df["region"] == selected_region]
    if selected_sub_region != "Tất cả":
        prev_df = prev_df[prev_df["sub-region"] == selected_sub_region]
    if selected_country != "Tất cả":
        prev_df = prev_df[prev_df["name"] == selected_country]

    has_prev = selected_year > 2000 and not prev_df.empty

    def _delta(curr, prev):
        if not has_prev or pd.isna(curr) or pd.isna(prev) or prev == 0:
            return None
        return f"{(curr - prev) / prev * 100:+.1f}% so với {selected_year - 1}"

    prev_co2 = prev_df["CO2"].mean() if "CO2" in prev_df.columns else float("nan")
    prev_renew = prev_df["renewable"].mean() if "renewable" in prev_df.columns else float("nan")
    prev_gdp = prev_df["gdp_per_capita"].mean() if "gdp_per_capita" in prev_df.columns else float("nan")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Số quốc gia đang được theo dõi", f"{filtered_df['name'].nunique()}")
    with col2:
        st.metric(
            "Phát thải CO2 trung bình",
            f"{avg_co2:,.1f} triệu tấn" if not pd.isna(avg_co2) else "N/A",
            delta=_delta(avg_co2, prev_co2),
        )
    with col3:
        st.metric(
            "Tỷ trọng tái tạo trung bình",
            f"{avg_renew:.1f}%" if not pd.isna(avg_renew) else "N/A",
            delta=_delta(avg_renew, prev_renew),
        )
    with col4:
        st.metric(
            "GDP/người trung bình",
            f"${avg_gdp:,.0f}" if not pd.isna(avg_gdp) else "N/A",
            delta=_delta(avg_gdp, prev_gdp),
        )