# Energy Transition & CO₂ Analytics Platform

Dashboard trực quan hóa và phân tích sự chuyển dịch năng lượng, phát thải CO₂ và độ tin cậy dữ liệu toàn cầu.

<div align="center">
  <a href="https://visualizing-energy-2026.streamlit.app/">
    <img src="assets/app_v2/hero.png" alt="Energy Transition & CO₂ Analytics Platform" width="100%">
  </a>
</div>

## Demo

<div align="center">
  <img src="assets/app_v2/demo.gif" alt="Demo ứng dụng" width="100%">
</div>

---

## Mục lục

- [Cấu trúc dự án](#cấu-trúc-dự-án)
- [Tổng quan](#tổng-quan)
- [Tính năng chính](#tính-năng-chính)
- [Các kỹ thuật sử dụng](#các-kỹ-thuật-sử-dụng)
- [Cài đặt và chạy](#cài-đặt-và-chạy)
- [Công nghệ](#công-nghệ)
- [Giới hạn và lưu ý khi diễn giải](#giới-hạn-và-lưu-ý-khi-diễn-giải)
- [Báo cáo và tài liệu](#báo-cáo-và-tài-liệu)

---

## Cấu trúc dự án

```text
project/
├── app/
│   ├── components/
│   │   ├── kpi.py                  # Các thẻ KPI và hiệu ứng số chạy
│   │   ├── sidebar.py              # Bộ lọc, bảng màu và chế độ Sáng/Tối
│   │   └── tabs/
│   │       ├── tab_map.py          # Bản đồ và phân tích xếp hạng
│   │       ├── tab_timeseries.py   # Chuỗi thời gian, tương quan và phân phối
│   │       └── tab_missing.py      # Phân tích dữ liệu thiếu
│   ├── config/
│   │   ├── theme.py                # Bảng màu giao diện, CSS và cấu hình biểu đồ
│   │   ├── color_modes.py          # Bảng màu khu vực và continuous scales
│   │   └── settings.py             # Đường dẫn dữ liệu
│   ├── data/
│   │   └── loader.py               # Đọc dữ liệu và caching
│   └── main.py                     # Entry point của ứng dụng
├── assets/                         # Hình ảnh của app
├── data/
│   ├── raw-data/                   # Dữ liệu đầu vào
│   └── cleaned-data/               # Dữ liệu sau tiền xử lý
├── docs/                           # Báo cáo và tài liệu dự án
├── eda/                            # Kết quả khám phá dữ liệu
├── src/
│   ├── notebooks/                  # Jupyter notebooks
│   ├── preprocessing.py            # Pipeline tiền xử lý
│   └── statistics.py               # Các phép tính thống kê
├── tests/                          # Unit tests
├── .streamlit/
│   └── config.toml                 # Cấu hình theme nền của Streamlit
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Tổng quan

Dự án cung cấp dashboard tương tác để khám phá dữ liệu năng lượng, phát thải CO₂ và mức độ thiếu dữ liệu của các quốc gia trên thế giới. Ứng dụng tập trung vào hai nhóm nhu cầu phân tích:

| User Story | Đối tượng | Nhu cầu phân tích |
|---|---|---|
| **US1 – Hoạch định chiến lược** | Người làm công tác hoạch định năng lượng và khí hậu | Quan sát phân bố địa lý, so sánh quốc gia/khu vực theo năm và chỉ số, xác định các khu vực đáng chú ý. |
| **US2 – Phân tích và kiểm định dữ liệu** | Chuyên viên phân tích dữ liệu kinh tế – năng lượng | Khám phá xu hướng, phân phối, tương quan, khoảng tin cậy và tình trạng dữ liệu thiếu. |

Dữ liệu bao phủ giai đoạn **1960–2019**. Các phân tích dashboard chính tập trung vào giai đoạn **2000–2019**, trong khi phần đánh giá dữ liệu thiếu xem xét chuỗi dữ liệu dài hơn.

### Điểm nổi bật

- **Bộ lọc liên kết:** Lọc theo năm, khu vực, tiểu khu vực, quốc gia và chỉ số trọng tâm.
- **Ba khu vực phân tích:** Bản đồ và chiến lược; chuỗi thời gian và tương quan; độ tin cậy và dữ liệu thiếu.
- **Chuyển đổi giao diện Sáng/Tối:** Người dùng chọn trực tiếp trong sidebar; màu nền, chữ, widget và biểu đồ được điều chỉnh theo chế độ.
- **Nhiều bảng màu dữ liệu:** Standard, các bảng màu hỗ trợ người mù màu và thang xám.
- **Điều hướng dạng Segmented Control:** Chuyển giữa ba khu vực phân tích mà không cần tải sang trang khác.
- **Biểu đồ tương tác:** Hỗ trợ tooltip, chú giải, phóng to/thu nhỏ và khám phá dữ liệu trực tiếp trên biểu đồ.

---

## Tính năng chính

### 1. Sidebar – Bộ lọc và tùy chỉnh giao diện

Các bộ lọc được tổ chức theo thứ tự:

```text
Năm (2000–2019)
  → Khu vực
    → Tiểu khu vực
      → Quốc gia
        → Chỉ số trọng tâm
```

- Các lựa chọn địa lý có quan hệ phụ thuộc: thay đổi khu vực sẽ cập nhật danh sách tiểu khu vực và quốc gia; thay đổi tiểu khu vực sẽ cập nhật danh sách quốc gia.
- **Đặt lại bộ lọc** đưa các bộ lọc phân tích về trạng thái mặc định: năm mới nhất, tất cả khu vực/tiểu khu vực/quốc gia và chỉ số mặc định.
- Lựa chọn bảng màu và chế độ Sáng/Tối được quản lý riêng với bộ lọc phân tích.

### 2. KPI Cards – Chỉ số tổng quan

Các thẻ KPI thay đổi theo bộ lọc hiện tại, gồm:

- Số quốc gia đang được theo dõi (ẩn khi lọc đến một quốc gia cụ thể).
- Phát thải CO₂ trung bình.
- Tỷ trọng năng lượng tái tạo trung bình.
- GDP bình quân đầu người.

Các chỉ số có thể hiển thị mức thay đổi so với năm liền trước. Năm đầu tiên trong phạm vi phân tích không có delta do không có năm trước để đối chiếu. Giá trị trung bình trong dashboard là trung bình giản đơn giữa các quốc gia đang được lọc.

### 3. Khu vực 1 – Bản đồ và chiến lược (US1)

- **Bản đồ Choropleth:** Thể hiện phân bố địa lý của chỉ số được chọn theo quốc gia và năm; hỗ trợ rê chuột để xem thông tin chi tiết.
- **Xếp hạng tiểu khu vực:** So sánh giá trị trung bình theo tiểu khu vực, sử dụng màu sắc gắn với khu vực địa lý; bảng số liệu đi kèm giúp tra cứu giá trị.
- **Top 10 quốc gia:** Biểu đồ cột ngang, sắp xếp theo giá trị chỉ số và hiển thị nhãn số trực tiếp.
- **Phân tích một quốc gia:** Khi chọn một quốc gia, dashboard chuyển sang biểu đồ diễn biến theo năm thay cho phần xếp hạng tổng hợp.
- **Tương tác bản đồ:** Có thể cuộn để phóng to, kéo để di chuyển và nhấp đúp để khôi phục khung nhìn.

### 4. Khu vực 2 – Chuỗi thời gian và tương quan (US2)

- **Biểu đồ đường:** Theo dõi xu hướng chỉ số theo thời gian và so sánh giữa các khu vực.
- **Biểu đồ phân tán GDP – CO₂:** Dùng thang logarit để quan sát mối quan hệ giữa GDP và phát thải; kích thước điểm biểu diễn quy mô dân số, màu biểu diễn khu vực.
- **Khoảng tin cậy 95%:** Hiển thị sai số hoặc dải tin cậy cho giá trị trung bình theo năm và khu vực. Không tính khoảng tin cậy khi số quan sát không đủ.
- **Hồi quy log–log:** Bổ sung đường hồi quy và dải tin cậy để hỗ trợ quan sát xu hướng; kết quả chỉ thể hiện mối liên hệ thống kê, không chứng minh quan hệ nhân quả.
- **Phân tích tương quan:** Bảng hệ số Pearson và Spearman, p-value và số lượng quan sát cho các cặp biến.
- **Phân tích phân phối:** Histogram và boxplot; hỗ trợ quan sát mean, median, IQR, outlier và tùy chọn thang logarit cho histogram.

### 5. Khu vực 3 – Độ tin cậy và dữ liệu thiếu (US2)

- Thống kê tỷ lệ dữ liệu thiếu theo biến trong giai đoạn 1960–2019.
- Biểu đồ so sánh tỷ lệ missing theo biến, có nhãn phần trăm và trục giá trị từ 0% đến 100%.
- Theo dõi diễn biến dữ liệu thiếu của các biến chính theo thời gian.
- Hỗ trợ đánh giá mức độ đầy đủ của dữ liệu trước khi diễn giải kết quả phân tích.

---

## Các kỹ thuật sử dụng

### 1. Tiền xử lý và quản lý dữ liệu

- **Data cleaning:** Đọc dữ liệu CSV, chuẩn hóa và kiểm tra kiểu dữ liệu trước khi đưa vào dashboard.
- **Derived features:** Tạo các biến dẫn xuất phục vụ phân tích, chẳng hạn CO₂ bình quân đầu người.
- **Safe division:** Tính tỷ số có kiểm tra mẫu số bằng 0 hoặc giá trị không hợp lệ để hạn chế phát sinh `inf` và lỗi tính toán.
- **Missing-data profiling:** Thống kê tỷ lệ và mô hình thiếu dữ liệu theo biến và theo năm; không tự động điền khuyết cho các biểu đồ mô tả.
- **Filtering và aggregation:** Lọc dữ liệu theo nhiều cấp địa lý, năm và chỉ số; tổng hợp bằng các phép tính thống kê phù hợp.
- **Caching:** Sử dụng `@st.cache_data` cho bước tải dữ liệu để hạn chế đọc CSV lặp lại trong quá trình tương tác.

### 2. Trực quan hóa dữ liệu

- **Choropleth map:** Mã hóa giá trị định lượng bằng sắc độ trên bản đồ địa lý.
- **Time-series visualization:** Biểu đồ đường và biểu đồ cột theo năm để nhận diện xu hướng và biến động.
- **Ranking chart:** Biểu đồ cột ngang để so sánh và xếp hạng quốc gia/tiểu khu vực.
- **Scatter plot:** Quan sát quan hệ giữa hai biến định lượng; dùng kích thước và màu điểm để mã hóa thêm biến thứ ba và nhóm địa lý.
- **Histogram và boxplot:** Khám phá hình dạng phân phối, trung tâm, độ phân tán và ngoại lệ.
- **Interactive tooltip:** Hiển thị thông tin bổ sung khi rê chuột; hỗ trợ zoom, pan và thao tác với chú giải.
- **Multiple visual encodings:** Kết hợp màu sắc, kiểu đường và ký hiệu điểm để phân biệt khu vực.

### 3. Thống kê và phân tích

- **Descriptive statistics:** Mean, median, IQR và thống kê số lượng quan sát.
- **Pearson correlation:** Đánh giá tương quan tuyến tính giữa các biến định lượng.
- **Spearman rank correlation:** Đánh giá tương quan đơn điệu dựa trên thứ hạng, không yêu cầu quan hệ tuyến tính.
- **Hypothesis testing:** Hiển thị p-value cùng hệ số tương quan để hỗ trợ đánh giá ý nghĩa thống kê.
- **Confidence interval:** Tính khoảng tin cậy 95% cho trung bình theo công thức dựa trên phân phối t và sai số chuẩn; không hiển thị khi cỡ mẫu không đủ.
- **Log transformation / log scale:** Sử dụng thang logarit trong biểu đồ phân tán và hồi quy để quan sát dữ liệu có phạm vi giá trị rộng.
- **Outlier inspection:** Dùng boxplot và IQR để hỗ trợ nhận diện các quan sát ngoại lệ.

### 4. Thiết kế giao diện và tương tác

- **Session State:** Dùng `st.session_state` để duy trì lựa chọn bộ lọc, bảng màu, chế độ hiển thị và tab/chương hiện tại qua các lần rerun.
- **Callbacks:** Dùng callback cho thao tác đặt lại bộ lọc và cập nhật các lựa chọn địa lý phụ thuộc.
- **Custom theming:** Kết hợp `.streamlit/config.toml` và CSS tùy chỉnh để kiểm soát màu nền, màu chữ, sidebar, input, nút và Segmented Control.
- **Light/Dark palettes:** Dùng hai bảng màu riêng trong `theme.py`; người dùng chuyển đổi Sáng/Tối trực tiếp ở sidebar.
- **Typography:** Sử dụng Be Vietnam Pro và Source Serif 4 để phân cấp nội dung và hỗ trợ hiển thị tiếng Việt.
- **Micro-interactions:** Dùng CSS animation cho chuyển cảnh nội dung và hiệu ứng giao diện; KPI có hiệu ứng đếm số bằng JavaScript.
- **Responsive layout:** Điều chỉnh padding, kích thước tiêu đề và cách hiển thị thành phần theo chiều rộng màn hình.

### 5. Hệ thống màu và hỗ trợ người mù màu

Bảng màu được quản lý tập trung trong `app/config/color_modes.py`:

| Chế độ | Mục đích |
|---|---|
| **Standard** | Bảng màu HSL tự thiết kế cho năm khu vực. |
| **Colorblind-Safe Universal** | Bảng màu dựa trên Okabe–Ito. |
| **Deuteranopia/Protanopia Safe** | Bảng màu hướng đến người gặp khó khăn khi phân biệt nhóm màu xanh lá/đỏ. |
| **Tritanopia Safe** | Bảng màu thay thế cho trường hợp khó phân biệt xanh dương/vàng. |
| **Thang xám** | Kiểm tra khả năng phân biệt khi hiển thị hoặc in đen trắng. |

Các màu được ánh xạ theo **tên khu vực** thay vì thứ tự xuất hiện trong dữ liệu, giúp màu của một khu vực nhất quán giữa các biểu đồ và khi thay đổi bộ lọc. Kiểu nét và ký hiệu điểm được dùng bổ sung để biểu đồ không phụ thuộc hoàn toàn vào khả năng phân biệt màu.

---

## Cài đặt và chạy

### Yêu cầu

- Python 3.11 trở lên.
- Git.

### 1. Clone repository

```bash
git clone <repository-url>
cd final-project
```

### 2. Tạo và kích hoạt virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Cài đặt dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Tiền xử lý dữ liệu (khi cần)

Nếu thay đổi dữ liệu thô hoặc cần tạo lại dữ liệu đã làm sạch, chạy:

```bash
python src/preprocessing.py
```

Pipeline tạo các tệp CSV trong `data/cleaned-data/`, là nguồn dữ liệu đầu vào cho ứng dụng. Nếu các tệp đã có sẵn và không thay đổi dữ liệu thô, có thể bỏ qua bước này.

### 5. Chạy ứng dụng

Từ thư mục gốc dự án:

```bash
streamlit run app/main.py
```

Mở <http://localhost:8501> trong trình duyệt.

---

## Công nghệ

| Nhóm | Công nghệ / kỹ thuật | Vai trò |
|---|---|---|
| Ngôn ngữ | Python | Xử lý dữ liệu và xây dựng ứng dụng. |
| Dashboard | Streamlit 1.52.2 | Giao diện web, widgets, session state và caching. |
| Trực quan hóa | Plotly | Bản đồ, biểu đồ tương tác và tooltip. |
| Xử lý dữ liệu | Pandas, NumPy | Đọc, làm sạch, lọc và tổng hợp dữ liệu. |
| Thống kê | SciPy | Các phép tính thống kê, tương quan, hồi quy và khoảng tin cậy. |
| Giao diện | CSS3, HTML, JavaScript | Theme Sáng/Tối, responsive layout và animation. |
| Typography | Be Vietnam Pro, Source Serif 4 | Hiển thị nội dung và phân cấp tiêu đề. |
| Triển khai | GitHub, Streamlit Community Cloud | Quản lý mã nguồn và hosting dashboard. |

---

## Giới hạn và lưu ý khi diễn giải

- Dữ liệu hiện có kết thúc ở **năm 2019**; dashboard không phản ánh các biến động sau giai đoạn này.
- KPI trung bình là **trung bình giản đơn giữa các quốc gia**, không phải trung bình có trọng số theo dân số hoặc sản lượng. Đặc biệt, tỷ trọng năng lượng tái tạo trung bình giản đơn không tương đương tỷ trọng của toàn bộ năng lượng được tổng hợp.
- Tương quan và hồi quy mô tả mối liên hệ trong dữ liệu, **không chứng minh quan hệ nhân quả**.
- Dữ liệu thiếu được phân tích như một đặc tính của bộ dữ liệu; không mặc định rằng các giá trị thiếu đã được điền khuyết trong những biểu đồ mô tả.
- Khi diễn giải CO₂ bình quân đầu người, cần thống nhất đơn vị: trong bộ dữ liệu hiện tại, CO₂ được lưu theo nghìn tấn và dân số theo người. Khi tính CO₂ bình quân đầu người, cần quy đổi CO₂ sang tấn trước khi chia cho dân số để thu được đơn vị tấn/người.
- Các bảng màu hỗ trợ phân biệt dữ liệu bằng nhiều cách mã hóa, nhưng không thay thế việc kiểm tra độ tương phản và khả năng tiếp cận trên thiết bị thực tế.

---

## Báo cáo và tài liệu

Các tài liệu chi tiết nằm trong thư mục `docs/`:

| Tài liệu | Nội dung |
|---|---|
| `01-project-overview.md` | Tổng quan, mục tiêu, user stories, kiến trúc và triển khai. |
| `02-data-description.md` | Mô tả dữ liệu, schema, missing patterns và biến dẫn xuất. |
| `03-methodology.md` | Phương pháp trực quan hóa, hệ màu, nguyên tắc thiết kế và biểu đồ. |
| `04-results.md` | Kết quả, kiểm thử và đánh giá chất lượng. |
| `05-limitations-future-work.md` | Hạn chế, bài học và hướng phát triển tiếp theo. |
