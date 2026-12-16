import streamlit as st

from config.color_modes import COLOR_MODES
from config.theme import METRIC_LABELS

def _reset_filters():
    st.session_state["year_slider"] = st.session_state.get("_max_year", 2019)
    st.session_state["region_select"] = "Tất cả"
    st.session_state["subregion_select"] = "Tất cả"
    st.session_state["country_select"] = "Tất cả"
    st.session_state["metric_select"] = next(iter(METRIC_LABELS))
    # Giữ nguyên chế độ màu và chế độ hiển thị do người dùng chọn.

def _on_region_change():
    st.session_state["subregion_select"] = "Tất cả"
    st.session_state["country_select"] = "Tất cả"

def _on_subregion_change():
    st.session_state["country_select"] = "Tất cả"

def render_sidebar(df_dash):
    st.sidebar.markdown("<div class='kicker'>Bộ lọc dữ liệu</div>", unsafe_allow_html=True)

    min_y = int(df_dash["year"].min())
    max_y = int(df_dash["year"].max())
    st.session_state["_max_year"] = max_y
    st.session_state.setdefault("year_slider", max_y)
    selected_year = st.sidebar.slider(
        "Năm phân tích", min_value=min_y, max_value=max_y, key="year_slider"
    )

    regions = ["Tất cả"] + sorted(df_dash["region"].dropna().unique())
    if st.session_state.get("region_select") not in regions:
        st.session_state["region_select"] = "Tất cả"
    selected_region = st.sidebar.selectbox(
        "Khu vực", regions, key="region_select", on_change=_on_region_change
    )

    temp_df = df_dash if selected_region == "Tất cả" else df_dash[df_dash["region"] == selected_region]
    sub_regions = ["Tất cả"] + sorted(temp_df["sub-region"].dropna().unique())
    if st.session_state.get("subregion_select") not in sub_regions:
        st.session_state["subregion_select"] = "Tất cả"
    selected_sub_region = st.sidebar.selectbox(
        "Tiểu khu vực", sub_regions, key="subregion_select", on_change=_on_subregion_change
    )

    if selected_sub_region != "Tất cả":
        temp_df = temp_df[temp_df["sub-region"] == selected_sub_region]
    country_pool = ["Tất cả"] + sorted(temp_df["name"].dropna().unique())
    if st.session_state.get("country_select") not in country_pool:
        st.session_state["country_select"] = "Tất cả"
    selected_country = st.sidebar.selectbox("Quốc gia", country_pool, key="country_select")

    selected_metric_key = st.sidebar.selectbox(
        "Chỉ số trọng tâm",
        list(METRIC_LABELS.keys()),
        format_func=lambda x: METRIC_LABELS[x],
        key="metric_select",
    )

    st.sidebar.button("Đặt lại bộ lọc", use_container_width=True, on_click=_reset_filters)

    st.sidebar.markdown("---")
    
    st.sidebar.markdown("<div class='kicker'>Giao diện</div>", unsafe_allow_html=True)
    st.sidebar.selectbox(
        "Bảng màu",
        COLOR_MODES,
        key="color_mode",
        help="Bảng màu cho người mù màu, thang xám dùng để kiểm tra khi in đen trắng.",
    )

    st.sidebar.radio(
        "Chế độ hiển thị",
        ["Sáng", "Tối"],
        index=0,
        horizontal=True,
        key="app_theme",
    )
    
    return {
        "year": selected_year,
        "region": selected_region,
        "sub_region": selected_sub_region,
        "country": selected_country,
        "metric_key": selected_metric_key,
    }
