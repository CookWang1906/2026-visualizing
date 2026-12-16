# Tổng quan dự án: Trực quan hóa chuyển dịch năng lượng, phát thải CO₂ và độ tin cậy dữ liệu toàn cầu (1960–2019)

## 1. Thông tin chung

| Thuộc tính | Chi tiết |
|---|---|
| **Học phần** | Trực quan hóa dữ liệu (858018) |
| **Nền tảng** | Streamlit, Plotly, Pandas và Python |
| **Môi trường chạy** | Localhost và Streamlit Community Cloud |
| **Phiên bản Python** | Python 3.11+ (theo cấu hình dự án) |
| **Điểm chạy ứng dụng** | `streamlit run app/main.py` |
| **Triển khai** | Streamlit Community Cloud, kết nối GitHub branch `main` |
| **Phạm vi dữ liệu** | 1960–2019; phần lớn phân tích tương tác tập trung vào 2000–2019 |

## 2. Bối cảnh và mục tiêu

Dự án xây dựng một dashboard tương tác để khám phá chuyển dịch năng lượng, phát thải CO₂ và chất lượng dữ liệu ở cấp quốc gia/vùng lãnh thổ. Dashboard phục vụ hai nhóm nhu cầu chính thông qua hai User Stories.

### User Story 1 – Hoạch định chiến lược năng lượng và khí hậu

> Là người phụ trách hoạch định chiến lược năng lượng và khí hậu, tôi muốn tương tác với bản đồ thế giới, lọc theo năm, khu vực và chỉ số để so sánh tình hình phát thải, mức độ sử dụng năng lượng tái tạo và xác định các quốc gia/khu vực cần được quan tâm.

**Giải pháp:** Tab **Bản đồ và chiến lược**, gồm bản đồ Choropleth, bộ lọc dạng phân cấp, xếp hạng tiểu khu vực, Top 10 quốc gia và biểu đồ theo thời gian khi chọn một quốc gia.

### User Story 2 – Phân tích dữ liệu và kiểm định thống kê

> Là chuyên viên phân tích dữ liệu kinh tế – năng lượng, tôi muốn quan sát phân phối, độ biến thiên, khoảng tin cậy, mối tương quan giữa GDP, dân số, CO₂ và sản lượng điện, đồng thời kiểm tra tỷ lệ dữ liệu thiếu để đánh giá mức độ phù hợp của dữ liệu cho phân tích.

**Giải pháp:** Tab **Chuỗi thời gian và tương quan** và tab **Độ tin cậy và dữ liệu thiếu**, kết hợp biểu đồ mô tả, thống kê tương quan, khoảng tin cậy và phân tích missing values.

### Phạm vi phân tích

- Đơn vị quan sát: quốc gia hoặc vùng lãnh thổ theo từng năm.
- Dữ liệu đầy đủ theo thiết kế: 1960–2019; dashboard phân tích chính chủ yếu dùng 2000–2019.
- Các biến gồm CO₂, GDP, dân số, sản lượng điện, tỷ trọng năng lượng tái tạo và không tái tạo cùng các biến bình quân đầu người.
- Dashboard hỗ trợ khám phá và mô tả dữ liệu; không thay thế quyết định chính sách và không suy diễn quan hệ nhân quả chỉ từ tương quan.

## 3. Ánh xạ chuẩn đầu ra học phần (CLOs)

| CLO | Nội dung áp dụng trong dự án | Trạng thái theo phạm vi hiện tại |
|---|---|---|
| **CLO1** | Phân loại dữ liệu định danh, thứ tự, tỷ lệ, thời gian và không gian; xây dựng quy trình từ dữ liệu thô đến dữ liệu trực quan hóa | Đã triển khai trong mô hình dữ liệu và pipeline; cần đối chiếu lại schema khi thay dữ liệu nguồn |
| **CLO2** | Áp dụng thuộc tính tiền chú ý, nguyên lý Gestalt và giảm chi tiết trang trí không phục vụ đọc dữ liệu | Đã áp dụng trong bố cục và lựa chọn mã hóa; chưa đo định lượng Data-Ink Ratio |
| **CLO3** | Thiết kế hệ màu theo HSL và cung cấp các lựa chọn hỗ trợ người có dạng khiếm khuyết nhận biết màu | Đã triển khai 5 chế độ màu; kiểm thử mô phỏng CVD và đo tương phản chưa có đầy đủ minh chứng |
| **CLO4** | Xây dựng biểu đồ không gian, chuỗi thời gian và tương quan | Đã triển khai Choropleth, line chart và scatter plot |
| **CLO5** | Trực quan hóa phân phối, khoảng tin cậy và dữ liệu thiếu | Đã triển khai histogram, boxplot, CI 95% và các góc nhìn missing data; prediction interval chưa được đưa vào biểu đồ ứng dụng |
| **CLO6** | Xây dựng dashboard tương tác đáp ứng hai User Stories | Đã xây dựng ứng dụng với ba khu vực phân tích và các bộ lọc tương tác |

## 4. Công nghệ và kiến trúc

### 4.1. Cấu trúc mã nguồn chính

```text
project/
├── app/
│   ├── main.py                         # Điểm chạy, điều phối dữ liệu, KPI và các tab
│   ├── components/
│   │   ├── kpi.py                      # Các thẻ KPI và mức thay đổi so với năm trước
│   │   ├── sidebar.py                  # Bộ lọc dữ liệu, bảng màu và lựa chọn Sáng/Tối
│   │   └── tabs/
│   │       ├── tab_map.py              # Bản đồ và phân tích theo quốc gia/khu vực
│   │       ├── tab_timeseries.py       # Chuỗi thời gian, tương quan và phân phối
│   │       └── tab_missing.py          # Phân tích dữ liệu thiếu
│   ├── config/
│   │   ├── theme.py                    # Palette giao diện, CSS và theme cho Plotly
│   │   ├── color_modes.py               # Bảng màu vùng và thang màu theo chế độ
│   │   └── settings.py                  # Đường dẫn tới dữ liệu đã làm sạch
│   └── data/
│       └── loader.py                   # Nạp dữ liệu và cache
├── src/
│   ├── preprocessing.py                # Tiền xử lý dữ liệu nguồn
│   └── statistics.py                   # Các hàm thống kê và khoảng tin cậy
├── tests/
│   ├── test_statistics.py              # Kiểm thử các hàm thống kê
│   └── test_preprocessing.py            # Kiểm thử pipeline tiền xử lý (nếu có trong bản hiện tại)
├── data/
│   ├── raw-data/
│   └── cleaned-data/
├── assets/
├── docs/
├── .streamlit/
│   └── config.toml                     # Theme nền mặc định của Streamlit
└── requirements.txt
```

### 4.2. Ánh xạ chức năng – mã nguồn – minh chứng

| Chức năng | File chính | Minh chứng/ghi chú |
|---|---|---|
| Nạp dữ liệu và cache | `app/data/loader.py`, `app/config/settings.py` | Nạp hai tập dữ liệu dashboard và toàn dải thời gian |
| Bộ lọc phân cấp và Reset | `app/components/sidebar.py` | Reset năm, khu vực, tiểu khu vực, quốc gia và chỉ số; giữ lựa chọn giao diện/bảng màu |
| KPI và delta | `app/components/kpi.py` | Hiển thị số quốc gia khi không chọn riêng một quốc gia; các KPI còn lại có delta so với năm trước khi đủ dữ liệu |
| Giao diện Sáng/Tối | `app/config/theme.py`, `app/components/sidebar.py` | Người dùng chọn chế độ hiển thị trong sidebar; màu được lấy từ `PALETTES` |
| Điều hướng ba chương | `app/main.py`, `app/config/theme.py` | `st.segmented_control` theo chiều ngang, có CSS tùy chỉnh theo theme |
| Bản đồ và xếp hạng | `app/components/tabs/tab_map.py`, `app/config/color_modes.py` | Choropleth, xếp hạng tiểu khu vực, Top 10 và biểu đồ quốc gia |
| Chuỗi thời gian và thống kê | `app/components/tabs/tab_timeseries.py`, `src/statistics.py` | Line, scatter, histogram, boxplot, CI và tương quan |
| Dữ liệu thiếu | `app/components/tabs/tab_missing.py` | Bảng tỷ lệ thiếu, bar chart và chuỗi thời gian missingness |
| Hệ màu | `app/config/color_modes.py` | 5 lựa chọn: Standard, 3 chế độ CVD và thang xám |

## 5. Tính năng chính

### 5.1. Bộ lọc phân cấp (Sidebar)

```text
Năm (2000–2019)
    → Khu vực (Region)
        → Tiểu khu vực (Sub-region)
            → Quốc gia (Country)
                → Chỉ số (Metric)
```

- Năm mặc định: 2019.
- Các bộ lọc khu vực, tiểu khu vực và quốc gia phụ thuộc lựa chọn ở cấp trước.
- Nút **Đặt lại bộ lọc** đưa các bộ lọc dữ liệu về mặc định; lựa chọn bảng màu và chế độ hiển thị được giữ nguyên.

### 5.2. KPI

- Số quốc gia đang được theo dõi (ẩn khi người dùng chọn một quốc gia cụ thể).
- Phát thải CO₂ trung bình.
- Tỷ trọng năng lượng tái tạo trung bình.
- GDP bình quân đầu người.
- Delta so với năm trước được hiển thị khi có dữ liệu so sánh; năm 2000 không có delta.

Các giá trị trung bình trong KPI là trung bình giản đơn theo các dòng quốc gia trong tập đang lọc, không mặc nhiên là trung bình có trọng số dân số.

### 5.3. Ba khu vực phân tích

**Tab 1 – Bản đồ và chiến lược**
- Bản đồ Choropleth theo mã `alpha-3`, có tooltip và thang màu theo chỉ số.
- Xếp hạng tiểu khu vực bằng biểu đồ cột ngang và bảng số liệu.
- Top 10 quốc gia theo chỉ số đang chọn.
- Khi chọn một quốc gia, thay phần xếp hạng bằng biểu đồ theo năm của quốc gia đó trong giai đoạn dashboard.

**Tab 2 – Chuỗi thời gian và tương quan**
- Line chart theo thời gian và khu vực.
- Scatter GDP – CO₂, có thể mã hóa kích thước điểm theo dân số và dùng thang log.
- Histogram và boxplot để xem phân phối, trung vị, độ phân tán và outlier.
- Khoảng tin cậy 95% cho trung bình theo nhóm phù hợp và dải tin cậy cho hồi quy khi đủ điều kiện.
- Bảng Pearson/Spearman có p-value và số quan sát theo cặp biến.

**Tab 3 – Độ tin cậy và dữ liệu thiếu**
- Bảng tỷ lệ missing theo biến.
- Biểu đồ tỷ lệ missing theo biến.
- Chuỗi thời gian thể hiện thay đổi missingness theo năm cho các biến trọng tâm.

### 5.4. Hệ màu và giao diện

- Có 5 lựa chọn bảng màu: `Standard`, `Colorblind-Safe Universal`, `Deuteranopia/Protanopia Safe`, `Tritanopia Safe` và `Thang xám (in đen trắng)`.
- Chế độ hiển thị `Sáng`/`Tối` được người dùng chọn trong sidebar; ứng dụng áp dụng palette giao diện riêng cho mỗi chế độ.
- Thanh điều hướng chương dùng Segmented Control nằm ngang, được tùy chỉnh bo góc, màu nền và màu chữ theo chế độ hiển thị.
- Giao diện sử dụng Be Vietnam Pro cho phần lớn nội dung và Source Serif 4 cho tiêu đề.

## 6. Triển khai

### Localhost

```bash
pip install -r requirements.txt
streamlit run app/main.py
```

Mặc định truy cập tại `http://localhost:8501`.

### Streamlit Community Cloud

Ứng dụng được cấu hình triển khai từ GitHub branch `main`, entry point `app/main.py`. Dependencies được cài từ `requirements.txt`; cấu hình theme nền của Streamlit nằm trong `.streamlit/config.toml`. Ứng dụng sử dụng các file CSV đã làm sạch được lưu trong repository, không yêu cầu database hoặc external storage theo thiết kế hiện tại.

---

> **Phạm vi dữ liệu:** Bộ dữ liệu kết thúc ở năm 2019. Các biểu đồ và kết luận không đại diện cho diễn biến sau năm 2019.
