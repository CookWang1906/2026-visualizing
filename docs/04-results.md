# **Kết quả đánh giá và triển khai**

## **1. Mức độ đáp ứng User Stories**

### **1.1. User Story 1 – Cấp hoạch định chiến lược**

| Yêu cầu | Triển khai | Trạng thái |
|---------|------------|------------|
| Bản đồ thế giới tương tác (mặc định 2019) | `px.choropleth` với `alpha-3`, projection natural earth | Hoàn thành |
| Bộ lọc Year (2000–2019) | Slider, mặc định 2019 | Hoàn thành |
| Bộ lọc Region/Sub-region | Cascading selectbox (5 regions → 17 sub-regions) | Hoàn thành |
| Chỉ số chuyển dịch năng lượng | 7 metrics: CO2, CO2_per_capita, renewable, no_renewable, total_electricity, electricity_per_capita_kwh, gdp_per_capita | Hoàn thành |
| So sánh mức độ xanh hóa | Sequential scale theo họ chỉ số (Viridis/Plasma cho renewable, Reds/Oranges/Plasma cho CO2, Cividis cho chỉ số còn lại — biến thể theo chế độ màu), hover chi tiết | Hoàn thành |
| Xác định quốc gia trọng điểm | Top 10 bar chart, country time series khi chọn 1 quốc gia | Hoàn thành |

**Minh chứng**: Tab 1 hiển thị bản đồ Choropleth năm 2019, bộ lọc động, Top 10, biểu đồ quốc gia đơn lẻ.

### **1.2. User Story 2 – Cấp chuyên viên phân tích**

| Yêu cầu | Triển khai | Trạng thái |
|---------|------------|------------|
| Phân phối & độ biến thiên | Tab 2: Histogram và Boxplot theo bộ lọc năm/khu vực/quốc gia | Hoàn thành |
| Khoảng tin cậy thống kê | Tab 2: error bar + dải CI 95% cho mean theo năm–khu vực (không vẽ khi n ≤ 1), dải CI cho hồi quy log–log, tooltip mean/CI/n | Hoàn thành |
| Tương quan GDP-Population-CO2-Electricity | Tab 2: Scatter log-log GDP vs CO2, size=Population, color=region | Hoàn thành |
| Tỷ lệ dữ liệu thiếu 1960–2019 | Tab 3: 3 biểu đồ (bảng, bar, line time series) | Hoàn thành |
| Phát hiện điểm bất thường | Outlier detection qua scatter log-log, missing spike 1960–1999 | Hoàn thành |

**Minh chứng**: Tab 2 (Line + Scatter), Tab 3 (Missing analysis 3 views).

> Trạng thái thống nhất: missing data, tương quan, histogram/boxplot và CI 95% đã có minh chứng trong app (Tab 2–3). Forecast chưa triển khai — `prediction_interval_95` chỉ là hàm thống kê trong `src/statistics.py`, chưa dùng trong biểu đồ app — nên không ghi “Hoàn thành” cho forecast. Hover chi tiết/log scale không thay thế CI.

## **2. Kết quả kỹ thuật**

### **2.1. Dashboard chạy thành công**

- **URL**: `http://localhost:8501`.
- **Khởi động**: `streamlit run app/main.py`.
- **Thời gian load**: ~2-3 giây (cached data).
- **Responsive**: Desktop, tablet, mobile (sidebar collapse).

### **2.2. Kiểm thử tự động** (`tests/`)

| Test Case | Kết quả |
|-----------|---------|
| Data loading (df_dash, df_full not None) | Pass |
| Schema validation (columns, dtypes) | Pass |
| Missing data analysis (1960-1999 = 100% missing) | Pass |
| Derived variables calculation | Pass |
| Filter cascading logic | Pass |
| KPI delta calculation (year > 2000) | Pass |
| Year 2000 no delta | Pass |
| Statistics module (CI 95%, prediction interval, correlation, formatting) | Pass (27 tests) |

### **2.3. Kiểm thử thủ công (Manual QA)**

| Scenario | Kết quả |
|----------|---------|
| Light mode trên mobile (Android) | Dark theme giữ nguyên |
| Dark mode trên desktop | Đúng thiết kế |
| Chuyển tab mượt mà | Không lag |
| Hover tooltip bản đồ | Hiển thị đầy đủ 5 fields |
| Reset filters | Về default 2019, "Tất cả", metric đầu tiên; giữ nguyên chế độ màu đã chọn |
| Chọn 1 quốc gia → ẩn Top 10, hiện country chart | Logic đúng |
| Back-to-top button | Smooth scroll to #top |
| Selectbox chế độ màu (sau Reset) | Cập nhật màu biểu đồ ở cả 3 tab ngay lập tức (KPI giữ màu trung tính) |
| Hướng dẫn đọc dữ liệu (st.caption) | Hiển thị rõ ngay dưới tiêu đề Dashboard |

## **3. Đánh giá chất lượng trực quan**

| Tiêu chí | Ghi chú |
|----------|---------|
| **Data-Ink Ratio** | Loại bỏ chart junk, grid tối thiểu |
| **Color Accessibility** | Đã thiết kế palette theo miền CVD và có selector 4 chế độ; chưa đo contrast/chưa chụp ảnh QA theo mode nên chưa ghi “Tested/OK” (xem checklist 3.1) |
| **Pre-attentive Attributes** | Màu, size, position dùng đúng mục đích |
| **Gestalt Principles** | Proximity, similarity, closure, continuity |
| **Typography (Inter font)** | Đọc dễ, hierarchy rõ ràng |
| **Responsive Layout** | Sidebar collapse mobile, charts stretch |

## **3.1. Danh sách QA mở cho việc trình bày báo cáo**

Kết quả có thể được ghi vào báo cáo sau khi thực hiện:

- [ ] So sánh các bức ảnh ứng dụng ở chế độ chuẩn và chế độ dành cho người mù màu.
- [ ] Ghi rõ loại lỗi CVD đã mô phỏng: Protanopia, Deuteranopia, Tritanopia và Achromatopsia.
- [ ] Ghi tỉ lệ/lộ trình kiểm tra: bao nhiêu bức hình, từng tab, từng loại biểu đồ và phiên bản thiết bị.
- [ ] Chụp màn hình US1 với bản đồ, US2 với line/scatter và Tab missing.
- [ ] Chụp màn hình khi mở Histogram/Boxplot, CI và forecast nếu tính năng được triển khai.
- [ ] Ghi nhận số lượng test pass/fail và các vấn đề còn mở.
- [ ] Trình bày sự khác biệt giữa "đã kiểm tra" và "đã triển khai" để không phóng đại kết quả.

## **4. Hiệu suất và tài nguyên**

| Metric | Giá trị |
|--------|---------|
| RAM usage (idle) | ~150 MB |
| RAM usage (loaded) | ~300 MB |
| CPU (idle) | < 5% |
| Load time (cold) | ~3s |
| Load time (cached) | ~1s |
| CSV data size | 1.9 MB (cleaned) |