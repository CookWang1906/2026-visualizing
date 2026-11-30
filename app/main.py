import os
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# 1. CẤU HÌNH TRANG VÀ ĐƯỜNG DẪN DỮ LIỆU
# ==========================================
st.set_page_config(
    page_title="Trực quan hóa Năng lượng & Phát thải CO2",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Đường dẫn theo đúng cấu trúc thư mục dự án
DATA_DIR = "data"
CLEANED_DIR = os.path.join(DATA_DIR, "cleaned-data")

DASH_PATH = os.path.join(CLEANED_DIR, "energy-dashboard-2000-2019.csv")  # Tab 1 & Tab 2
FULL_PATH = os.path.join(CLEANED_DIR, "energy-full-1960-2019.csv")       # Tab 3 (Toàn dải)

# Danh sách các chỉ số phân tích (bao gồm các biến dẫn xuất mới)
METRICS = [
    "CO2",
    "co2_per_capita",
    "renewable",
    "total_electricity",
    "electricity_per_capita_kwh",
    "gdp_per_capita",
    "no_renewable",
]


# ==========================================
# 2. HÀM TẢI DỮ LIỆU AN TOÀN
# ==========================================
@st.cache_data
def load_data():
    """Đọc dữ liệu và tự động loại bỏ cột index thừa nếu có."""
    df_dash = pd.read_csv(DASH_PATH) if os.path.exists(DASH_PATH) else None
    df_full = pd.read_csv(FULL_PATH) if os.path.exists(FULL_PATH) else None

    for df in [df_dash, df_full]:
        if df is not None and "Unnamed: 0" in df.columns:
            df.drop(columns=["Unnamed: 0"], inplace=True)

    return df_dash, df_full


df_dash, df_full = load_data()


# ==========================================
# 3. KIỂM TRA TỒN TẠI FILE DỮ LIỆU (BẢO VỆ ỨNG DỤNG)
# ==========================================
missing_files = []
if df_dash is None:
    missing_files.append("cleaned-data/energy-dashboard-2000-2019.csv")
if df_full is None:
    missing_files.append("cleaned-data/energy-full-1960-2019.csv")

if missing_files:
    st.error("⚠️ **Thiếu file dữ liệu trong thư mục `data/`:**")
    for f in missing_files:
        st.write(f"   - `{f}`")
    st.info("👉 Vui lòng đặt các file CSV đã xử lý vào đúng thư mục `data/cleaned-data/` rồi tải lại trang.")
    st.stop()


# ==========================================
# 4. THANH BÊN (SIDEBAR) - BỘ LỌC ĐỘNG
# ==========================================
st.sidebar.header("🎛️ Bảng Điều Khiển")

# 4.1. Chọn năm (Mặc định năm 2019 theo User Story 1)
min_y = int(df_dash["year"].min())
max_y = int(df_dash["year"].max())
selected_year = st.sidebar.slider(
    "Chọn năm phân tích:", min_value=min_y, max_value=max_y, value=2019
)

# 4.2. Chọn Khu vực (Region)
regions = ["Tất cả"] + sorted(df_dash["region"].dropna().unique())
selected_region = st.sidebar.selectbox("Chọn Khu vực (Region):", regions)

# 4.3. Chọn Tiểu khu vực (Sub-region) - Lọc động theo Region đã chọn
if selected_region != "Tất cả":
    sub_regions = ["Tất cả"] + sorted(
        df_dash[df_dash["region"] == selected_region]["sub-region"].dropna().unique()
    )
else:
    sub_regions = ["Tất cả"] + sorted(df_dash["sub-region"].dropna().unique())

selected_sub_region = st.sidebar.selectbox("Chọn Tiểu khu vực (Sub-region):", sub_regions)

# 4.4. Chọn Chỉ số phân tích
selected_metric = st.sidebar.selectbox("Chọn chỉ số trực quan hóa:", METRICS)

# Áp dụng bộ lọc cho file Dashboard (2000–2019)
filtered_df = df_dash[df_dash["year"] == selected_year]
if selected_region != "Tất cả":
    filtered_df = filtered_df[filtered_df["region"] == selected_region]
if selected_sub_region != "Tất cả":
    filtered_df = filtered_df[filtered_df["sub-region"] == selected_sub_region]


# ==========================================
# 5. TIÊU ĐỀ ỨNG DỤNG CHÍNH
# ==========================================
st.title("🌍 Trực quan hóa Chuyển dịch Năng lượng & Phát thải CO2")
st.markdown(
    f"*Giai đoạn Dashboard: **2000–2019** | Năm đang xem: **{selected_year}** | Khu vực: **{selected_region}** ({selected_sub_region})*"
)


# ==========================================
# 6. PHÂN CHIA 3 TABS (THEO USER STORIES)
# ==========================================
tab1, tab2, tab3 = st.tabs(
    [
        "🗺️ Tab 1: Bản đồ & Chiến lược (User Story 1)",
        "📈 Tab 2: Chuỗi thời gian & Tương quan (2000–2019)",
        "🔍 Tab 3: Độ tin cậy & Dữ liệu thiếu (User Story 2)",
    ]
)


# -----------------------------------------------------------------------------
# TAB 1: USER STORY 1 (DÀNH CHO NHÀ HOẠCH ĐỊNH CHIẾN LƯỢC)
# -----------------------------------------------------------------------------
with tab1:
    st.subheader(f"Bản đồ Phân bố Toàn cầu năm {selected_year} — [{selected_metric}]")
    st.info("💡 So sánh mức độ xanh hóa năng lượng và xác định các quốc gia/khu vực trọng điểm theo User Story 1.")

    if filtered_df.empty:
        st.warning("⚠️ Không có dữ liệu phù hợp với bộ lọc hiện tại.")
    else:
        # Bản đồ Choropleth thế giới
        fig_map = px.choropleth(
            filtered_df,
            locations="alpha-3",
            color=selected_metric,
            hover_name="name",
            hover_data=["region", "sub-region", "Population", "GDP"],
            color_continuous_scale="Viridis",
            title=f"Phân bố [{selected_metric}] toàn cầu năm {selected_year}",
        )
        st.plotly_chart(fig_map, use_container_width=True)

        # Biểu đồ cột Top 10 quốc gia cao nhất
        st.subheader(f"Top 10 Quốc gia có [{selected_metric}] cao nhất năm {selected_year}")
        top10 = filtered_df.nlargest(10, selected_metric)
        fig_top10 = px.bar(
            top10,
            x=selected_metric,
            y="name",
            orientation="h",
            color=selected_metric,
            color_continuous_scale="Viridis",
            title=f"Top 10 quốc gia ({selected_year})",
        )
        fig_top10.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_top10, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 2: CHUỖI THỜI GIAN & TƯƠNG QUAN ĐA BIẾN (2000–2019)
# -----------------------------------------------------------------------------
with tab2:
    st.subheader(f"1. Xu hướng chuỗi thời gian của [{selected_metric}] (2000–2019)")
    
    # Lọc dữ liệu chuỗi thời gian theo khu vực/tiểu khu vực
    ts_df = df_dash.copy()
    if selected_region != "Tất cả":
        ts_df = ts_df[ts_df["region"] == selected_region]
    if selected_sub_region != "Tất cả":
        ts_df = ts_df[ts_df["sub-region"] == selected_sub_region]

    ts_grouped = ts_df.groupby(["year", "region"], as_index=False)[selected_metric].mean()

    fig_line = px.line(
        ts_grouped,
        x="year",
        y=selected_metric,
        color="region",
        markers=True,
        title=f"Biểu đồ xu hướng trung bình {selected_metric} qua các năm",
    )
    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("---")

    # Biểu đồ phân tán (Scatter Plot) Tương quan đa biến (User Story 2)
    st.subheader(f"2. Tương quan kinh tế & phát thải (GDP vs CO2 - Năm {selected_year})")
    
    if not filtered_df.empty and "GDP" in filtered_df.columns and "CO2" in filtered_df.columns:
        fig_scatter = px.scatter(
            filtered_df,
            x="GDP",
            y="CO2",
            size="Population",
            color="region",
            hover_name="name",
            log_x=True,
            log_y=True,
            title=f"Tương quan GDP và CO2 theo quốc gia (Thang đo Log, kích thước theo Dân số)",
        )
        st.plotly_chart(fig_scatter, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 3: USER STORY 2 (KIỂM ĐỊNH ĐỘ TIN CẬY & DỮ LIỆU THIẾU 1960–2019)
# -----------------------------------------------------------------------------
with tab3:
    st.subheader("1. Phân tích Dữ liệu Khuyết thiếu (Missing Values toàn dải 1960–2019)")
    st.warning("⚠️ **Lưu ý quan trọng:** Các chỉ số năng lượng bị thiếu hoàn toàn trong giai đoạn 1960–1999.")

    # Thống kê tỷ lệ dữ liệu thiếu trên toàn bộ file full
    missing_pct = (df_full.isnull().mean() * 100).round(2).reset_index()
    missing_pct.columns = ["Tên biến dữ liệu", "Tỷ lệ khuyết thiếu (%)"]

    col1, col2 = st.columns([1, 1])

    with col1:
        st.write("**Bảng tỷ lệ dữ liệu thiếu:**")
        st.dataframe(missing_pct, use_container_width=True)

    with col2:
        fig_miss_bar = px.bar(
            missing_pct,
            x="Tên biến dữ liệu",
            y="Tỷ lệ khuyết thiếu (%)",
            title="Tỷ lệ khuyết thiếu dữ liệu toàn giai đoạn",
            range_y=[0, 100],
        )
        st.plotly_chart(fig_miss_bar, use_container_width=True)

    # Trực quan hóa sự đứt gãy dữ liệu qua thời gian
    st.subheader("2. Biến thiên dữ liệu thiếu qua từng năm")
    yearly_missing = df_full.groupby("year")[["total_electricity", "renewable", "CO2"]].apply(
        lambda x: x.isnull().mean() * 100
    ).reset_index()

    fig_miss_time = px.line(
        yearly_missing,
        x="year",
        y=["total_electricity", "renewable", "CO2"],
        title="Tỷ lệ thiếu dữ liệu của các biến chính qua từng năm (1960–2019)",
        labels={"value": "Tỷ lệ thiếu (%)", "variable": "Biến dữ liệu"},
    )
    st.plotly_chart(fig_miss_time, use_container_width=True)