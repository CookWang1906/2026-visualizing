# **Phương pháp xử lý và triển khai**

## **1. Quy trình tổng quát (Pipeline)**

```
Raw Data (energy.csv)
        │
        ▼
┌──────────────────┐
│  Tiền xử lý      │  src/preprocessing.py
│  - Drop Unnamed  │
│  - Check alpha-3 │
│  - Derived vars  │
│  - Split 1960/2000
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  EDA & Xuất báo cáo│  src/notebooks/01_EDA_1960-2019.ipynb
│  - Missing analysis│  → eda/*.csv, eda/*.png
│  - Distributions   │
│  - Correlations    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Thiết kế Theme  │  app/config/theme.py
│  - HSL color sys │
│  - Colorblind-safe│
│  - Dark mode lock│
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Xây dựng App    │  app/
│  - Components    │
│  - Tabs (3)      │
│  - State mgmt    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Kiểm thử        │  test/
│  - Data integrity│
│  - Function test │
└──────────────────┘
```

## **2. Thiết kế màu sắc (Color System)**

### **2.1. Hệ màu HSL tùy chỉnh**

```python
# Primary: Blue (#1493dd) - hành động, focus
# Success: Green (#2ecc71) - renewable, positive
# Warning: Yellow/Orange (#f1c40f, #f39c12) - transition
# Danger: Red (#e74c3c, #c0392b) - CO2, fossil, negative

CUSTOM_COLOR_SCALE = [
    [0.0, "#2ecc71"],   # Xanh lá - renewable cao
    [0.2, "#a3e4d7"],   # Xanh nhạt
    [0.4, "#f1c40f"],   # Vàng - trung bình
    [0.6, "#f39c12"],   # Cam
    [0.75, "#e67e22"],  # Cam đậm
    [0.9, "#e74c3c"],   # Đỏ - CO2 cao
    [1.0, "#c0392b"]    # Đỏ đậm - fossil fuel
]
```

Thang màu này được thiết kế để chuyển dần từ xanh lá (renewable cao, tích cực) qua vàng/cam (trung bình) đến đỏ (CO2 cao, tiêu cực). Mọi biểu đồ trong dashboard đều sử dụng thang màu này để đảm bảo tính nhất quán.

Các bảng màu được định nghĩa bằng hệ màu HSL trong `app/config/color_modes.py` (ví dụ `"hsl(30, 90%, 55%)"`) và được chuyển sang hex khi render Plotly. Các chế độ:

| Chế độ | Bảng màu | Mục đích |
|---|---|---|
| Standard | Hex hiện tại | Giao diện gốc |
| Colorblind-Safe Universal | Okabe-Ito HSL | Cân bằng nhiều dạng CVD |
| Deuteranopia/Protanopia Safe | Okabe-Ito HSL | Giảm nhầm đỏ-xanh |
| Tritanopia Safe | Palette Tritan-safe HSL | Giảm nhầm xanh-vàng |
| High-Contrast Greyscale | Mức xám HSL | Hỗ trợ achromatopsia và in trắng đen |

Chế độ màu được chọn qua selectbox trong sidebar (dưới nút Reset), lưu vào `st.session_state["color_mode"]` và áp dụng cho toàn bộ biểu đồ, legend, màu region và tooltip. Mọi chart render nhận chế độ qua tham số thay vì hard-code màu trong từng tab.

### **2.2. Kiểm thử khả năng tiếp cận**

- **Colorblind-safe**: Test với Deuteranopia, Protanopia, Tritanopia (Coblis simulator).
- **In trắng đen**: Contrast ratio ≥ 4.5:1 cho text, ≥ 3:1 cho UI elements.
- **Dark mode cố định**: `@media (prefers-color-scheme: light)` override để ép giao diện tối ngay cả khi OS bật Light mode.

### **2.3. Thiết kế cho người mù màu và Achromatopsia**

Các sai lầm phổ biến gồm green-red cho renewable/CO₂, rainbow scale, nhãn KPI chỉ dựa vào màu và legend chỉ dựa trên màu. Hướng dẫn triển khai trong `colorblind_accessibility_guide.md` đề xuất:

| Nhóm chế độ | Bảng màu/mẫu | Mục đích |
|---|---|---|
| Standard | Bảng màu hiện tại | Giữ giao diện gốc |
| Universal | Okabe-Ito | Cân bằng khả năng đọc với nhiều dạng CVD |
| Deuteranopia/Protanopia | Okabe-Ito + Cividis/PuOr | Giảm nhầm lẫn đỏ-xanh |
| Tritanopia | Palette Tritan-safe + Cividis/RdBu | Giảm nhầm lẫn xanh-vàng |
| Greyscale | Mức xám 111111–DCDCDC | Hỗ trợ achromatopsia và in trắng đen |

Quy tắc triển khai bắt buộc:

1. Toàn bộ Dashboard dùng một selector accessibility trong sidebar và lưu chế độ trong `st.session_state`.
2. Không cache figure đã render với một bảng màu; phải truyền theme mode hoặc cache dữ liệu thay vì chart object.
3. Không truyền ý nghĩa chỉ bằng màu. Line chart dùng line dash và marker; stacked/bar chart dùng pattern hoặc nhãn trực tiếp; scatter dùng shape.
4. KPI dùng text hướng như `▲`/`▼` thay vì chỉ dùng delta đỏ/xanh.
5. Categorical mapping phải cố định giữa các chart bằng `color_discrete_map`, không phụ thuộc thứ tự hàng dữ liệu.
6. Seqential scale dùng Cividis/Greys/Plasma thay jet/rainbow; diverging scale dùng PuOr/RdBu thay RdYlGn.
7. Text đạt ít nhất 4.5:1 contrast; graphical element đạt ít nhất 3:1 so với nền khi khả thi.

Kiểm tra cần thực hiện bằng Chrome DevTools emulation cho Protanopia, Deuteranopia, Tritanopia và Achromatopsia. Ứng dụng cũng cần kiểm tra trên desktop/mobile và cả chế độ OS sáng/tối.

## **3. Nguyên lý thiết kế trực quan (Visual Design Principles)**

### **3.1. Thuộc tính tiền chú ý (Pre-attentive Attributes)**

| Thuộc tính | Ứng dụng |
|------------|----------|
| **Màu sắc** | Phân biệt renewable (xanh) vs CO2 (đỏ) trên bản đồ |
| **Kích thước** | Bubble scatter: dân số → kích thước điểm |
| **Vị trí** | Choropleth map: giá trị → màu quốc gia; Scatter: GDP vs CO2 |
| **Hình dạng** | Markers trên line chart phân biệt region |

Các thuộc tính này giúp người dùng nắm bắt thông tin quan trọng trong vài mili-giây đầu tiên mà không cần đọc chi tiết.

### **3.2. Nguyên lý Gestalt**

| Định luật | Ứng dụng |
|-----------|----------|
| **Gần gũi** | Gom KPI cards cùng hàng, gom controls sidebar |
| **Tương đồng** | Cùng màu gradient cho controls, KPI, sidebar |
| **Khép kín** | Card containers cho KPI, charts, data tables |
| **Liên tục** | Line chart xu hướng 2000–2019, colorbar liên tục |

### **3.3. Tỷ lệ Data-Ink Ratio**

- Loại bỏ: grid lines dư thừa, background trắng, border dày, legend thừa.
- Giữ: data marks, axis ticks tối thiểu, hover tooltip chi tiết.
- Target: Data-ink ratio > 0.8.

## **4. Kiến trúc thành phần (Component Architecture)**

### **4.1. State Management**

```python
# Sidebar trả về dict filters
filters = render_sidebar(df_dash)
# keys: year, region, sub_region, country, metric_key

# Filtering tập trung ở main.py
filtered_df = df_dash[df_dash["year"] == selected_year].copy()
if selected_region != "Tất cả": ...
if selected_sub_region != "Tất cả": ...
if selected_country != "Tất cả": ...
```

Thiết kế này tách biệt việc thu thập input (sidebar) và áp dụng filter (main.py), giúp code dễ bảo trì và test.

### **4.2. Lọc ngang (Cascading Filters)**

1. **Year** → slider (2000–2019, mặc định 2019).
2. **Region** → selectbox (5 regions + "Tất cả").
3. **Sub-region** → selectbox (phụ thuộc region, 17 sub-regions + "Tất cả").
4. **Country** → selectbox (phụ thuộc sub-region, 198 countries + "Tất cả").
5. **Metric** → selectbox (7 chỉ số từ METRIC_LABELS).

Mỗi cấp lọc đều cập nhật danh sách tùy chọn của cấp tiếp theo, tạo trải nghiệm mượt mà.

### **4.3. Reset logic**

```python
def _reset_filters():
    st.session_state["year_slider"] = 2019
    st.session_state["region_select"] = "Tất cả"
    st.session_state["subregion_select"] = "Tất cả"
    st.session_state["country_select"] = "Tất cả"
    st.session_state["metric_select"] = list(METRIC_LABELS.keys())[0]
```

Một nút bấm đưa toàn bộ bộ lọc về trạng thái mặc định.

## **5. Các biểu đồ chuyên biệt**

### **5.1. Tab 1: Bản đồ và chiến lược**

| Biểu đồ | Thư viện | Cấu hình chính |
|---------|----------|----------------|
| **Choropleth Map** | `px.choropleth` | `locations="alpha-3"`, `color=metric`, `projection="natural earth"`, custom hover |
| **Top 10 Bar** | `px.bar` | Horizontal, `color_continuous_scale=CUSTOM_COLOR_SCALE`, sort ascending |
| **Country Time Series** | `px.bar` | Chỉ hiện khi chọn 1 quốc gia, x=year, y=metric |

### **5.2. Tab 2: Chuỗi thời gian và tương quan**

| Biểu đồ | Thư viện | Cấu hình chính |
|---------|----------|----------------|
| **Line Chart** | `px.line` | Group by year+region, mean(metric), markers=True, discrete color sequence |
| **Scatter GDP vs CO2** | `px.scatter` | log_x, log_y, size=Population, color=region, hover=name |

### **5.3. Tab 3: Kiểm định dữ liệu thiếu**

| Biểu đồ | Thư viện | Cấu hình chính |
|---------|----------|----------------|
| **Missing % Bar** | `px.bar` | x=variable name, y=missing %, color=missing %, range_y=[0,100] |
| **Missing Time Series** | `px.line` | Group by year, mean missing % cho 3 biến chính |

## **6. Xử lý sự cố và tối ưu**

### **6.1. Light Mode Fix**

```css
@media (prefers-color-scheme: light) {
    /* Force dark colors on all Streamlit components */
    [data-baseweb="select"] > div,
    [data-testid="stMetric"],
    [data-testid="stDataFrame"],
    .stTabs [data-baseweb="tab"] { ... }
}
```

Streamlit mặc định chuyển sang light mode khi OS bật light theme, phá vỡ color encoding. CSS override này ép buộc mọi component giữ giao diện tối.

### **6.2. Performance**

- `@st.cache_data` cho `load_data()` – chỉ đọc CSV 1 lần/session.
- `filtered_df` copy() tránh SettingWithCopyWarning.
- Plotly `width="stretch"` responsive.

### **6.3. Accessibility**

- **Selector chế độ màu**: Sidebar có selectbox "Chế độ màu (tính năng đạm thị)" (Standard / Colorblind-Safe Universal / Deuteranopia/Protanopia Safe / Tritanopia Safe / High-Contrast Greyscale), lưu trong `st.session_state["color_mode"]` và áp dụng cho toàn bộ chart, legend, màu region, tooltip. Không cache figure với màu cũ; dữ liệu được cache, figure render lại khi chế độ thay đổi.
- **Không chỉ bằng màu**: Line chart dùng line dash và marker; stacked/bar dùng pattern hoặc nhãn trực tiếp; scatter dùng shape cùng màu; KPI dùng `▲`/`▼` và text.
- **SVG icons thay emoji** (cross-platform, scalable).
- **Semantic HTML** cho back-to-top (`<a href="#top">`).
- **Focus visible states** cho interactive elements.
