# Phương pháp xử lý và triển khai

## 1. Quy trình tổng quát

```text
Dữ liệu thô
 data/raw-data/energy.csv
        │
        ▼
Tiền xử lý – src/preprocessing.py
 - Kiểm tra các cột bắt buộc và kiểu dữ liệu
 - Loại bỏ cột index thừa, chuẩn hóa khoảng trắng
 - Chuyển đổi cột số; giữ giá trị không hợp lệ dưới dạng NaN
 - Tạo biến dẫn xuất với phép chia an toàn
        │
        ▼
Hai tập dữ liệu đã làm sạch
 - energy-full-1960-2019.csv
 - energy-dashboard-2000-2019.csv
        │
        ├──────────────► EDA và báo cáo
        │                 notebooks / eda / docs
        ▼
Nạp dữ liệu – app/data/loader.py
 - @st.cache_data
        │
        ▼
Ứng dụng Streamlit – app/main.py
 - Sidebar và cascading filters
 - KPI
 - Ba khu vực phân tích
 - Theme và color modes
        │
        ▼
Kiểm thử
 - Unit tests cho statistics/preprocessing
 - Kiểm tra tương tác và hiển thị thủ công
```

## 2. Hệ thống màu và giao diện

### 2.1. Phân biệt hai hệ màu

Ứng dụng có hai lớp màu riêng:

1. **Theme giao diện (Light/Dark):** điều khiển nền, surface, chữ, đường kẻ và màu nhấn của giao diện.
2. **Color mode của dữ liệu:** điều khiển màu các khu vực và thang màu trong biểu đồ, phục vụ phân biệt nhóm dữ liệu và hỗ trợ các dạng khiếm khuyết nhận biết màu.

Hai lựa chọn này độc lập với nhau. Người dùng chọn chế độ hiển thị Sáng/Tối và bảng màu biểu đồ riêng trong sidebar.

### 2.2. Theme giao diện Sáng/Tối

`app/config/theme.py` định nghĩa hai palette tập trung:

| Thành phần | Dark | Light |
|---|---|---|
| Nền chính (`bg`) | `#1E2127` | `#FFFFFF` |
| Nền phụ (`surface`) | `#262A32` | `#F0F2F6` |
| Đường kẻ (`rule`) | `#3A404B` | `#D6DCE5` |
| Chữ chính (`text`) | `#FFFFFF` | `#31333F` |
| Chữ phụ (`muted`) | `#A3ABB8` | `#5B6472` |
| Accent | `#34D399` | `#059669` trong palette gốc; màu nút điều hướng có thể được tùy chỉnh riêng bằng CSS |

Chế độ được lưu trong `st.session_state["app_theme"]`, qua radio **Sáng/Tối** ở sidebar. `apply_theme()` đọc lựa chọn hiện tại và áp dụng CSS tương ứng. File `.streamlit/config.toml` khai báo theme nền mặc định của Streamlit; giao diện hai chế độ của ứng dụng được điều khiển bởi lựa chọn trong app, không phải bằng cách khóa toàn bộ ứng dụng ở Dark Mode.

Thanh điều hướng ba chương được tạo bằng `st.segmented_control` trong `app/main.py`. CSS trong `theme.py` tùy chỉnh nền, màu chữ, trạng thái được chọn, trạng thái hover và bo góc để phù hợp với hai palette. Đây là một thành phần điều hướng ngang trong nội dung trang, không phải thanh điều hướng ghim bên phải.

### 2.3. Bảng màu cho biểu đồ

`app/config/color_modes.py` cung cấp năm lựa chọn:

| Chế độ | Cách xây dựng | Mục đích |
|---|---|---|
| `Standard` | Màu HSL tự thiết kế cho năm khu vực | Chế độ màu mặc định |
| `Colorblind-Safe Universal` | Màu Okabe–Ito được quy đổi sang HSL | Tăng khả năng phân biệt với nhiều dạng CVD |
| `Deuteranopia/Protanopia Safe` | Ánh xạ Okabe–Ito được lựa chọn riêng | Giảm phụ thuộc vào phân biệt đỏ – xanh lá |
| `Tritanopia Safe` | Ánh xạ màu riêng, quy đổi sang HSL | Hỗ trợ phân biệt trong trường hợp tritanopia |
| `Thang xám (in đen trắng)` | Các mức lightness khác nhau | Kiểm tra khả năng phân biệt khi hiển thị/in đơn sắc |

Màu rời rạc được ánh xạ cố định theo tên khu vực (`color_discrete_map`) thay vì phụ thuộc thứ tự xuất hiện của dữ liệu. Cách này giúp một khu vực giữ cùng màu giữa các biểu đồ và khi bộ lọc thay đổi.

Các kiểu nét và marker theo khu vực cũng được định nghĩa để bổ sung mã hóa ngoài màu sắc:

- Africa: solid / circle
- Americas: longdash / triangle-up
- Asia: dot / square
- Europe: dash / diamond
- Oceania: dashdot / triangle-down

Thang liên tục được chọn theo họ chỉ số và color mode:

| Họ chỉ số | Standard / Universal | Deuteranopia / Protanopia | Tritanopia | Thang xám |
|---|---|---|---|---|
| Renewable | Viridis | Viridis | Plasma | Greys |
| CO₂ | Reds | Oranges | Plasma | Greys |
| Chỉ số khác | Cividis | Cividis | Cividis | Greys |

Không nên mặc định rằng mọi biểu đồ, KPI hoặc thành phần giao diện đều đổi màu theo color mode. KPI giữ cách trình bày trung tính; color mode chủ yếu phục vụ mã hóa dữ liệu trong biểu đồ.

### 2.4. Accessibility và giới hạn kiểm chứng

Các nguyên tắc được áp dụng:

- Không truyền tải thông tin chỉ bằng màu khi có thể bổ sung nhãn, marker hoặc line dash.
- Dùng sequential scales như Viridis, Cividis, Plasma và Greys theo ngữ cảnh thay vì rainbow/jet.
- Dùng mũi tên và nội dung text cho delta KPI, không chỉ dùng màu xanh/đỏ.
- Duy trì màu khu vực nhất quán giữa các biểu đồ bằng ánh xạ theo tên.

Các chế độ màu đã được triển khai trong ứng dụng, nhưng không đồng nghĩa toàn bộ khả năng tiếp cận đã được chứng nhận. Việc mô phỏng Protanopia, Deuteranopia, Tritanopia, Achromatopsia và đo contrast ratio theo WCAG cần có minh chứng riêng. Không ghi nhận các ngưỡng tương phản hoặc kết quả mô phỏng là đã đạt nếu chưa đo thực tế.

## 3. Nguyên lý thiết kế trực quan

### 3.1. Thuộc tính tiền chú ý (Pre-attentive Attributes)

| Thuộc tính | Cách sử dụng |
|---|---|
| Màu sắc | Phân biệt khu vực hoặc thể hiện mức độ của một chỉ số trên thang liên tục |
| Kích thước | Thể hiện quy mô dân số trong scatter plot khi cấu hình biểu đồ sử dụng size |
| Vị trí | So sánh giá trị trên trục của bar/line/scatter; thể hiện vị trí quốc gia trên bản đồ |
| Hình dạng | Marker khác nhau để bổ sung phân biệt khu vực trong biểu đồ đường |
| Độ dài | So sánh giá trị trong các biểu đồ cột |

### 3.2. Nguyên lý Gestalt

| Nguyên lý | Ứng dụng trong dashboard |
|---|---|
| Gần gũi (Proximity) | Gom bộ lọc trong sidebar, KPI cùng hàng và nội dung theo từng chương |
| Tương đồng (Similarity) | Dùng nhất quán màu, kiểu chữ và cấu trúc cho các thành phần cùng vai trò |
| Khép kín (Closure) | Dùng nhóm/container và đường phân cách để xác định khu vực nội dung |
| Liên tục (Continuity) | Line chart thể hiện xu hướng theo thời gian; thang màu liên tục thể hiện độ lớn của chỉ số |

### 3.3. Data-Ink Ratio

Thiết kế hướng đến giảm thành phần trang trí không hỗ trợ đọc dữ liệu: hạn chế grid line, viền nặng và legend dư thừa; ưu tiên data marks, nhãn, trục cần thiết và hover tooltip. Chưa có phép đo định lượng để khẳng định một giá trị Data-Ink Ratio cụ thể.

## 4. Kiến trúc thành phần và quản lý trạng thái

### 4.1. Phân tách trách nhiệm

- `sidebar.py`: thu thập giá trị bộ lọc, bảng màu và chế độ hiển thị.
- `main.py`: áp dụng bộ lọc dữ liệu, tạo KPI và gọi nội dung chương tương ứng.
- `tabs/`: chứa logic trình bày từng nhóm phân tích.
- `theme.py`: quản lý palette giao diện, CSS và theme cho Plotly.
- `color_modes.py`: quản lý ánh xạ màu và kiểu nét/marker theo khu vực.
- `loader.py`: nạp hai tập dữ liệu đã làm sạch và cache kết quả.
- `statistics.py`: gom các phép tính thống kê dùng bởi biểu đồ.

### 4.2. Cascading Filters

Thứ tự bộ lọc:

1. **Năm:** slider, phạm vi dashboard 2000–2019, mặc định 2019.
2. **Khu vực:** selectbox gồm các khu vực và lựa chọn “Tất cả”.
3. **Tiểu khu vực:** danh sách phụ thuộc khu vực.
4. **Quốc gia:** danh sách phụ thuộc khu vực/tiểu khu vực.
5. **Chỉ số:** lựa chọn từ `METRIC_LABELS`.

`render_sidebar()` trả về dictionary bộ lọc; `main.py` áp dụng các điều kiện lên DataFrame và truyền dữ liệu đã lọc tới các hàm render tab.

### 4.3. Session state và Reset

Các key trạng thái chính trong phần code đã cung cấp:

| Key | Mục đích |
|---|---|
| `year_slider` | Năm đang chọn |
| `region_select` | Khu vực |
| `subregion_select` | Tiểu khu vực |
| `country_select` | Quốc gia |
| `metric_select` | Chỉ số |
| `color_mode` | Chế độ màu biểu đồ |
| `app_theme` | Chế độ Sáng/Tối |
| `section` | Chương đang hiển thị |

Nút Reset đưa các bộ lọc dữ liệu về mặc định. Theo logic trong `sidebar.py`, Reset giữ nguyên `color_mode` và `app_theme` để không làm thay đổi tùy chọn giao diện của người dùng.

## 5. Các biểu đồ và phép phân tích

### 5.1. Tab 1 – Bản đồ và chiến lược

| Thành phần | Kỹ thuật chính | Mục đích |
|---|---|---|
| Choropleth | Plotly Express `px.choropleth`, `locations="alpha-3"`, projection Natural Earth | Thể hiện phân bố địa lý theo chỉ số |
| Xếp hạng tiểu khu vực | Bar chart ngang và bảng số liệu | So sánh giá trị trung bình giữa tiểu khu vực |
| Top 10 | Bar chart ngang, sắp xếp theo giá trị và nhãn trực tiếp | Xác định các quốc gia có giá trị cao/thấp theo chỉ số |
| Quốc gia được chọn | Bar chart theo năm và đường xu hướng nếu có | Xem diễn biến của một quốc gia trong giai đoạn dashboard |

### 5.2. Tab 2 – Chuỗi thời gian và tương quan

| Thành phần | Kỹ thuật chính | Mục đích |
|---|---|---|
| Line chart | Nhóm theo năm/khu vực, marker và màu rời rạc | Quan sát xu hướng theo thời gian |
| Scatter GDP – CO₂ | Scatter plot, log scale, size theo Population nếu cấu hình | Quan sát mối liên hệ giữa GDP và phát thải |
| Histogram | Phân phối tần suất/tỷ lệ, mean/median và tùy chọn log scale | Quan sát hình dạng phân phối |
| Boxplot | Median, IQR và outlier theo quy tắc 1,5 × IQR | So sánh độ phân tán và điểm ngoại lệ |
| Confidence interval | CI 95% cho trung bình theo nhóm; không vẽ khi cỡ mẫu không đủ | Thể hiện mức độ không chắc chắn của ước lượng trung bình |
| Correlation | Pearson/Spearman, p-value và số quan sát theo cặp | Định lượng mức độ tương quan, không suy diễn nhân quả |
| Regression band | Hồi quy log–log và dải tin cậy khi được cấu hình | Mô tả xu hướng quan hệ trong dữ liệu |

`prediction_interval_95` có trong module thống kê nhưng theo phạm vi ứng dụng được mô tả, chưa được dùng để hiển thị dự báo trong dashboard.

### 5.3. Tab 3 – Độ tin cậy và dữ liệu thiếu

| Thành phần | Kỹ thuật chính | Mục đích |
|---|---|---|
| Bảng missing | Tính tỷ lệ thiếu theo biến | Định lượng độ phủ dữ liệu |
| Missing bar chart | Bar chart với trục tỷ lệ 0–100% | So sánh mức độ thiếu giữa các biến |
| Missing time series | Tổng hợp tỷ lệ thiếu theo năm cho các biến trọng tâm | Nhận diện giai đoạn dữ liệu bị thiếu tập trung |

## 6. Xử lý sự cố, tối ưu và triển khai

### 6.1. Theme và cấu hình

Theme giao diện được áp dụng bằng CSS do ứng dụng quản lý, dựa trên lựa chọn Sáng/Tối trong sidebar. Không sử dụng mô tả “Dark Mode cố định” hoặc giả định rằng ứng dụng tự ép giao diện tối theo chế độ hệ điều hành.

`config.toml` cung cấp theme nền mặc định cho Streamlit; các màu tùy chỉnh riêng của ứng dụng được định nghĩa tập trung trong `theme.py`.

### 6.2. Hiệu năng

- Dùng `@st.cache_data` cho bước nạp dữ liệu để tránh đọc CSV lặp lại không cần thiết.
- Tách dữ liệu và hàm tính toán khỏi thành phần render để dễ bảo trì và kiểm thử.
- Dùng `width="stretch"` và cấu hình responsive của Plotly cho biểu đồ.
- KPI card được dựng bằng `components.html`; các số liệu được định dạng trước khi đưa vào template HTML/JavaScript.

### 6.3. Kiểm thử

- Unit tests tập trung vào các hàm thống kê như CI, khoảng dự báo, tương quan và định dạng.
- Pipeline preprocessing kiểm tra sự hiện diện của cột bắt buộc, tính hợp lệ của `year`, chuyển đổi các cột số và phép tính biến dẫn xuất.
- Trong `preprocessing.py` hiện tại, mã `alpha-3` chỉ được yêu cầu có mặt trong schema; chưa có bước xác thực giá trị theo ISO 3166-1 alpha-3.
- AppTest và kiểm thử thủ công được dùng để kiểm tra luồng filter, chuyển chương và render các thành phần.
- Kết quả kiểm thử cần được ghi theo số test thực tế của lần chạy; không suy rộng một lần chạy thành bảo đảm cho mọi thiết bị hoặc mọi trình duyệt.
