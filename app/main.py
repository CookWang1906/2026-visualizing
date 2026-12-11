import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st

from components.kpi import render_kpi
from components.sidebar import render_sidebar
from components.tabs.tab_map import render_tab_map
from components.tabs.tab_missing import render_tab_missing
from components.tabs.tab_timeseries import render_tab_timeseries
from config.theme import apply_theme
from data.loader import load_data

# ==========================================
# 1. CẤU HÌNH TRANG & GIAO DIỆN
# ==========================================
st.set_page_config(
    page_title="Energy Transition & CO2 Analytics Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()

# Neo vị trí đầu trang + nút về đầu trang (góc dưới phải)
st.markdown('<a id="top"></a>', unsafe_allow_html=True)
st.markdown('<a href="#top" class="back-to-top" title="Về đầu trang">↑</a>', unsafe_allow_html=True)

# ==========================================
# 2. TẢI DỮ LIỆU AN TOÀN
# ==========================================
df_dash, df_full = load_data()

if df_dash is None or df_full is None:
    st.error("⚠️ **Thiếu file dữ liệu trong thư mục `data/cleaned-data/`!**")
    st.stop()

# ==========================================
# 3. THANH BÊN (SIDEBAR) & BỘ LỌC ĐỘNG
# ==========================================
filters = render_sidebar(df_dash)
selected_year = filters["year"]
selected_region = filters["region"]
selected_sub_region = filters["sub_region"]
selected_country = filters["country"]
selected_metric_key = filters["metric_key"]

# Áp dụng các bộ lọc cuối cùng
filtered_df = df_dash[df_dash["year"] == selected_year].copy()
if selected_region != "Tất cả":
    filtered_df = filtered_df[filtered_df["region"] == selected_region]
if selected_sub_region != "Tất cả":
    filtered_df = filtered_df[filtered_df["sub-region"] == selected_sub_region]
if selected_country != "Tất cả":
    filtered_df = filtered_df[filtered_df["name"] == selected_country]

# ==========================================
# 4. TIÊU ĐỀ & KPI TỔNG QUAN
# ==========================================
st.title("Chuyển dịch năng lượng và phát thải CO2 toàn cầu")
st.markdown("Nền tảng phân tích chuyên sâu | Giai đoạn: 2000–2019")
st.caption("Hướng dẫn đọc dữ liệu: • Biểu đồ tròn/hàng: rê chuột vào từng phần để xem giá trị. • Boxplot: điểm ngoài cục là outlier (1.5×IQR). • Scatter: tooltip hiện Mean/95% CI/n. • Chuyển đổi tab và chọn năm/khu vực tại thanh bên trái.")

render_kpi(
    df_dash,
    filtered_df,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
)
st.markdown("")

# ==========================================
# 5. HỆ THỐNG TABS
# ==========================================
tab1, tab2, tab3 = st.tabs(
    [
        "🗺️ Bản đồ và chiến lược (User Story 1)",
        "📈 Chuỗi thời gian và tương quan đa biến",
        "🔍 Kiểm định dữ liệu thiếu và độ tin cậy (User Story 2)",
    ]
)

with tab1:
    render_tab_map(
        df_dash,
        filtered_df,
        selected_metric_key,
        selected_year,
        selected_region,
        selected_sub_region,
        selected_country,
    )

with tab2:
    render_tab_timeseries(
        df_dash,
        filtered_df,
        selected_metric_key,
        selected_year,
        selected_region,
        selected_sub_region,
        selected_country,
    )

with tab3:
    render_tab_missing(df_full)