# **Tổng quan dự án: Trực quan hóa chuyển dịch năng lượng, phát thải CO₂ và độ tin cậy dữ liệu toàn cầu (1960–2019)**

## **1. Thông tin chung**

| Thuộc tính | Chi tiết |
|------------|----------|
| **Học phần** | Trực quan hóa dữ liệu (858018) |
| **Nền tảng triển khai** | Streamlit + Plotly |
| **Môi trường chạy** | Localhost, Streamlit Cloud |
| **Ngôn ngữ** | Python 3.11+ |
| **Deploy** | Streamlit Cloud (tự động từ GitHub main branch) |

## **2. Bối cảnh và mục tiêu**

Dự án xây dựng một Dashboard tương tác phục vụ hai đối tượng người dùng thông qua hai User Stories:

### User Story 1 – Cấp hoạch định chiến lược năng lượng và khí hậu

> *"Là Giám đốc hoạch định chiến lược năng lượng và khí hậu, tôi muốn tương tác với bản đồ thế giới (mặc định năm 2019), bộ lọc theo năm, khu vực (region/sub-region) và các chỉ số chuyển dịch năng lượng (renewable %, CO2, CO2_per_capita) để so sánh mức độ xanh hóa năng lượng và xác định các quốc gia/khu vực trọng điểm cần ưu tiên chính sách."*

### User Story 2 – Cấp chuyên viên phân tích dữ liệu và kiểm định thống kê

> *"Là Chuyên viên phân tích dữ liệu kinh tế - năng lượng, tôi muốn quan sát trực quan phân phối, độ biến thiên, khoảng tin cậy thống kê, mối tương quan giữa GDP - Population - CO2 - total_electricity cũng như tỷ lệ dữ liệu thiếu (Missing values) qua toàn bộ giai đoạn 1960–2019 để đánh giá độ tin cậy của dữ liệu và phát hiện các điểm bất thường trước khi ra quyết định."*

### Phạm vi phân tích

- Đơn vị quan sát là quốc gia hoặc vùng lãnh thổ trong từng năm.
- Phạm vi thời gian đầy đủ là 1960–2019; Dashboard chuyên sâu chủ yếu sử dụng 2000–2019.
- Các chỉ số chính bao gồm CO₂, GDP, dân số, sản lượng điện và tỷ trọng renewable/no-renewable.
- Sản phẩm nhắm tới hai vai trò: ban hoạch định chiến lược và chuyên viên phân tích dữ liệu.
- Phân tích không thay thế quyết định chính sách và không suy diễn quan hệ nhân quả chỉ từ tương quan.

### Cấu trúc báo cáo tổng kết

Các phần báo cáo có thể được tổ chức theo bố cục sau:

1. Giới thiệu, lý do chọn đề tài và mục tiêu.
2. Bối cảnh dữ liệu, nguồn dữ liệu, phạm vi và phân loại kiểu dữ liệu.
3. Quy trình thu thập, tiền xử lý, EDA và xây dựng Dashboard.
4. Hai User Stories và wireframe/giải pháp trực quan.
5. Nguyên lý thị giác, Gestalt, tỷ lệ dữ liệu-mực và hệ màu.
6. Kết quả từng tab, KPI, biểu đồ và thống kê.
7. Kiểm thử dữ liệu, User Acceptance Test và đánh giá chất lượng.
8. Hạn chế, nguyên nhân, giải pháp tạm thời và hướng phát triển.
9. Kết luận, trả lời hai User Stories và đề xuất chuyển giao.

## **3. Ánh xạ chuẩn đầu ra học phần (CLOs)**

| CLO | Mô tả | Trạng thái |
|-----|-------|------------|
| **CLO1** | Phân loại đúng kiểu dữ liệu (Định danh, Thứ tự, Tỉ lệ, Thời gian, Không gian) và chuẩn hóa quy trình xử lý dữ liệu từ thô đến trực quan hóa | Hoàn thành |
| **CLO2** | Áp dụng thuộc tính tiền chú ý (Pre-attentive attributes), nguyên lý Gestalt và tối ưu tỷ lệ dữ liệu – mực (Data-ink ratio) | Hoàn thành |
| **CLO3** | Thiết kế bảng màu dựa trên hệ màu HSL theo đúng ngữ cảnh dữ liệu, đảm bảo tính tiếp cận cho người mù màu theo từng nhóm khiếm thị (chưa kiểm chứng in trắng đen) | Hoàn thành |
| **CLO4** | Xây dựng biểu đồ chuyên biệt cho tương quan, phân tán, chuỗi thời gian (2000–2019) và dữ liệu không gian (bản đồ Choropleth theo mã alpha-3) | Hoàn thành |
| **CLO5** | Trực quan hóa phân phối, sự không chắc chắn/khoảng tin cậy thống kê và tỷ lệ dữ liệu thiếu (1960–2019) | Hoàn thành |
| **CLO6** | Hoàn thiện giải pháp Dashboard tương tác giải quyết bài toán thực tế cho 2 User Stories | Hoàn thành |

## **4. Công nghệ và kiến trúc**

```
app/
├── main.py                      # Orchestration: setup page, load data, sidebar, KPI, tabs
├── config/
│   ├── theme.py                 # CSS theme, Plotly theme, SVG icons, color system
│   ├── color_modes.py           # HSL palettes per accessibility mode (Standard, Colorblind-Safe Universal, Deuteranopia/Protanopia Safe, Tritanopia Safe)
│   └── settings.py              # Paths: DATA_DIR, DASH_PATH, FULL_PATH
├── data/
│   └── loader.py                # @st.cache_data load_data() -> (df_dash, df_full)
├── components/
│   ├── sidebar.py               # render_sidebar() -> dict filters + color mode selector (below Reset)
│   ├── kpi.py                   # render_kpi() + delta so sánh năm trước
│   └── tabs/
│       ├── tab_map.py           # Tab 1: Choropleth map + sub-region ranking bars + data table + Top 10 + country bars 2000-2019 with trend line
│       ├── tab_timeseries.py    # Tab 2: Line chart (2000-2019) + Scatter GDP vs CO2 + Histogram/Boxplot + CI/Correlation
│       └── tab_missing.py       # Tab 3: Missing data analysis (1960-2019)
src/
├── statistics.py                # clean_numeric_series, distribution_summary, prepare_distribution_frame,
│                               # group_distribution_summaries, confidence_interval_95, group_mean_ci,
│                               # regression_confidence_band, correlation_pair(s), prediction_interval_95,
│                               # format_ci_tooltip, format_metric_value
tests/
└── test_statistics.py           # Unit tests for statistics module (27 tests)
```

### Bảng ánh xạ chức năng — file code — minh chứng

| Chức năng | File code chính | Minh chứng |
|-----------|-----------------|------------|
| Nạp dữ liệu + cache | `app/data/loader.py`, `app/config/settings.py` | AppTest chạy `app/main.py` không exception |
| Bộ lọc cascading + Reset (giữ chế độ màu) | `app/components/sidebar.py` | AppTest chuyển chế độ màu/quốc gia không lỗi |
| KPI + delta dạng text, ẩn thẻ đếm khi chọn 1 quốc gia | `app/components/kpi.py`, `app/config/theme.py` | AppTest: 4 KPI ở "Tất cả", 3 KPI khi chọn Vietnam, delta thuần số |
| Bản đồ choropleth + thang màu theo họ chỉ số/mode | `app/components/tabs/tab_map.py`, `app/config/color_modes.py` | AppTest không exception ở cả 4 chế độ đã thử chuyển đổi |
| Xếp hạng tiểu khu vực (cột ngang) + bảng số liệu | `app/components/tabs/tab_map.py` | AppTest "Tất cả": bảng 17 dòng (Tiểu khu vực/Khu vực/Giá trị trung bình/Số quốc gia) |
| Top 10 quốc gia (nhãn số trực tiếp) | `app/components/tabs/tab_map.py` | AppTest nhánh "Tất cả" không lỗi |
| Biểu đồ quốc gia 2000–2019 (cột + số trên cột + đường xu hướng) | `app/components/tabs/tab_map.py` | AppTest Vietnam: hiện caption đường xu hướng, không exception |
| Line/Scatter/Histogram/Boxplot + CI 95% + tương quan | `app/components/tabs/tab_timeseries.py`, `src/statistics.py` | `tests/test_statistics.py` trong bộ 27 tests pass |
| Missing data (bảng, bar 0–100%, line theo năm) | `app/components/tabs/tab_missing.py` | AppTest render đủ 3 dạng; `tests/test_preprocessing.py` pass |
| Chế độ màu (4 mode, không còn Greyscale) | `app/config/color_modes.py`, `app/config/theme.py` | Chọn mode làm đổi màu biểu đồ các tab (đã kiểm chứng chuyển mode bằng AppTest) |

## **5. Tính năng nổi bật**

- **Dark theme cố định**: Giao diện tối nhất quán dù hệ điều hành bật Light mode.
- **Bộ lọc Cascading**: Year → Region → Sub-region → Country → Metric.
- **KPI có delta**: So sánh % thay đổi so với năm trước (năm 2000 không so sánh).
- **Bản đồ Choropleth tương tác**: Hover chi tiết, lọc không gian, color scale gradient.
- **Biểu đồ quốc gia đơn lẻ**: Khi chọn 1 quốc gia, hiển thị time series 2000–2019 thay vì Top 10.
- **Phân tích missing data**: Bảng %, bar chart, time series missingness 1960–2019.
- **Responsive**: Back-to-top button, smooth scroll, mobile-friendly sidebar.
- **Chế độ màu tuỳ chọn (màu đạm thị)**: Selectbox "Chế độ màu (tính năng đạm thị)" đặt sau nút Reset trong sidebar với 4 lựa chọn: Standard, Colorblind-Safe Universal (Okabe-Ito), Deuteranopia/Protanopia Safe, Tritanopia Safe; bảng màu HSL được lưu trong `st.session_state["color_mode"]` và truyền vào các biểu đồ ở cả 3 tab (thang liên tục theo họ chỉ số ở Tab 1; màu/dash/marker theo khu vực ở Tab 2–3), riêng KPI giữ màu trung tính kèm số delta dạng text.
- **Hướng dẫn đọc biểu đồ**: Trang hiển thị hướng dẫn đọc dữ liệu (hover vào biểu đồ để xem giá trị, điểm ngoài cục trong Boxplot là outlier theo 1.5×IQR, tooltip scatter hiển thị Mean/95% CI/n).
- **Unit tests cho statistics**: `tests/test_statistics.py` (27 tests) bao gồm CI 95%, prediction interval, correlation, formatting.

## **6. Triển khai (Deployment)**

- **Localhost**: `streamlit run app/main.py` → http://localhost:8501
- **Streamlit Cloud**: Tự động deploy từ nhánh `main` của GitHub repository. Mỗi push lên `main` sẽ trigger build mới. Cấu hình qua `.streamlit/config.toml` và `requirements.txt`. Dữ liệu CSV được include trong repo (dưới 100MB) nên không cần external storage.
