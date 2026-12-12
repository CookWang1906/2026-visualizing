import streamlit as st

from config.theme import METRIC_LABELS

def _reset_filters():
    st.session_state["year_slider"] = 2019
    st.session_state["region_select"] = "Tất cả"
    st.session_state["subregion_select"] = "Tất cả"
    st.session_state["country_select"] = "Tất cả"
    st.session_state["metric_select"] = list(METRIC_LABELS.keys())[0]
    # Preserve user's color mode choice — do NOT reset color_mode here

def _on_region_change():
    st.session_state["subregion_select"] = "Tất cả"
    st.session_state["country_select"] = "Tất cả"

def _on_subregion_change():
    st.session_state["country_select"] = "Tất cả"

def render_sidebar(df_dash):
    st.sidebar.markdown(
        "<h2 style='text-align:center; margin:0;'>Bộ lọc dữ liệu</h2><br><br>",
        unsafe_allow_html=True,
    )

    min_y = int(df_dash["year"].min())
    max_y = int(df_dash["year"].max())
    st.session_state.setdefault("year_slider", 2019)
    selected_year = st.sidebar.slider(
        "📅 Chọn năm phân tích", min_value=min_y, max_value=max_y, key="year_slider"
    )

    regions = ["Tất cả"] + sorted(df_dash["region"].dropna().unique())
    selected_region = st.sidebar.selectbox(
        "🌍 Chọn khu vực (Region)",
        regions,
        key="region_select",
        on_change=_on_region_change,
    )

    temp_df = df_dash.copy()
    if selected_region != "Tất cả":
        temp_df = temp_df[temp_df["region"] == selected_region]

    sub_regions = ["Tất cả"] + sorted(temp_df["sub-region"].dropna().unique())
    selected_sub_region = st.sidebar.selectbox(
        "📍 Chọn tiểu khu vực",
        sub_regions,
        key="subregion_select",
        on_change=_on_subregion_change,
    )

    if selected_sub_region != "Tất cả":
        temp_df = temp_df[temp_df["sub-region"] == selected_sub_region]

    country_pool = sorted(temp_df["name"].dropna().unique())
    selected_country = st.sidebar.selectbox(
        "🏳️ Tra cứu quốc gia cụ thể", ["Tất cả"] + country_pool, key="country_select"
    )

    selected_metric_key = st.sidebar.selectbox(
        "📊 Chọn chỉ số trọng tâm",
        list(METRIC_LABELS.keys()),
        format_func=lambda x: METRIC_LABELS[x],
        key="metric_select",
    )

    st.sidebar.markdown("<br>", unsafe_allow_html=True)
    st.sidebar.button("🔄 Reset bộ lọc", use_container_width=True, on_click=_reset_filters)

    st.sidebar.markdown("<br>", unsafe_allow_html=True)
    st.sidebar.selectbox(
        "🎨 Chế độ màu",
        ["Standard", "Colorblind-Safe Universal", "Deuteranopia/Protanopia Safe", "Tritanopia Safe"],
        key="color_mode",
        help="Chọn bảng màu phù hợp cho người khiếm thị màu sắc. Các biểu đồ, bản đồ và KPI sẽ cập nhật ngay khi thay đổi.",
    )

    return {
        "year": selected_year,
        "region": selected_region,
        "sub_region": selected_sub_region,
        "country": selected_country,
        "metric_key": selected_metric_key,
    }
