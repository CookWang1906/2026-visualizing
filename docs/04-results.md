# Kết quả đánh giá và triển khai

## 1. Mức độ đáp ứng User Stories

### 1.1. User Story 1 – Hoạch định chiến lược

| Yêu cầu | Cách triển khai | Trạng thái |
|---|---|---|
| Bản đồ thế giới tương tác, mặc định năm 2019 | Choropleth theo mã `alpha-3`, projection Natural Earth và tooltip | Đã triển khai |
| Bộ lọc năm 2000–2019 | Slider, mặc định 2019 | Đã triển khai |
| Bộ lọc Region/Sub-region/Country | Selectbox phân cấp | Đã triển khai |
| Chọn chỉ số phân tích | Các chỉ số được khai báo trong `METRIC_LABELS` | Đã triển khai |
| So sánh theo khu vực/quốc gia | Thang màu theo họ chỉ số và chế độ màu; biểu đồ xếp hạng | Đã triển khai |
| Xem nhóm quốc gia nổi bật | Top 10 và biểu đồ theo năm khi chọn một quốc gia | Đã triển khai |

**Minh chứng chức năng:** Tab Bản đồ và chiến lược có bản đồ, bộ lọc động, xếp hạng tiểu khu vực, Top 10 và nhánh hiển thị biểu đồ quốc gia.

### 1.2. User Story 2 – Phân tích và kiểm định thống kê

| Yêu cầu | Cách triển khai | Trạng thái |
|---|---|---|
| Phân phối và độ biến thiên | Histogram, boxplot và bảng tóm tắt | Đã triển khai |
| Khoảng tin cậy thống kê | CI 95% cho trung bình theo nhóm phù hợp; dải CI cho hồi quy | Đã triển khai trong các biểu đồ được cấu hình |
| Tương quan GDP – Population – CO₂ – Electricity | Scatter và bảng Pearson/Spearman với p-value, n | Đã triển khai theo các cặp biến có đủ dữ liệu |
| Tỷ lệ dữ liệu thiếu 1960–2019 | Bảng, bar chart và chuỗi thời gian missingness | Đã triển khai |
| Nhận diện điểm bất thường | Scatter và boxplot hỗ trợ quan sát outlier; missing time series chỉ ra giai đoạn thiếu tập trung | Có hỗ trợ khám phá; không phải hệ thống phát hiện bất thường tự động |

> **Phạm vi cần phân biệt:** `prediction_interval_95` là hàm thống kê trong `src/statistics.py`, chưa phải tính năng dự báo được hiển thị trên dashboard. Không xem khoảng dự báo của một quan sát là mô hình forecast chuỗi thời gian.

## 2. Kết quả kỹ thuật và kiểm thử

### 2.1. Vận hành ứng dụng

- Lệnh chạy: `streamlit run app/main.py`.
- Địa chỉ local mặc định: `http://localhost:8501`.
- Ứng dụng được cấu hình triển khai qua Streamlit Community Cloud từ GitHub branch `main`.
- Dashboard nạp hai tập dữ liệu đã làm sạch: giai đoạn 2000–2019 cho các phân tích chính và 1960–2019 cho phân tích missingness.

Thời gian tải và mức dùng tài nguyên thay đổi theo máy chạy, trạng thái cache, trình duyệt và kết nối. Các số liệu quan sát trước đây được ghi ở mục 4 chỉ mang tính tham khảo, không phải benchmark chuẩn hóa.

### 2.2. Kiểm thử tự động

| Hạng mục | Kết quả được ghi nhận |
|---|---|
| Module thống kê | `tests/test_statistics.py`: 27 tests được ghi nhận pass trong lần chạy được mô tả |
| Khoảng tin cậy 95% | Có test trong module thống kê |
| Prediction interval | Có test cho hàm tính; chưa được đưa vào biểu đồ forecast của app |
| Correlation và formatting | Có test trong module thống kê |
| Preprocessing | Tài liệu trước ghi nhận `tests/test_preprocessing.py` pass; cần chạy lại để xác nhận với commit hiện tại |
| AppTest và luồng giao diện | Có các kiểm tra render/filter được mô tả trong tài liệu; số lượng và kết quả cần ghi theo log của lần chạy gần nhất |

Không coi các kết quả test ở một phiên bản mã nguồn là kết quả tự động áp dụng cho các commit sau. Trước khi nộp hoặc phát hành, nên chạy lại toàn bộ test trên đúng commit cần bàn giao.

### 2.3. Kiểm thử thủ công và giao diện

| Kịch bản | Kết quả/ghi chú hiện tại |
|---|---|
| Chọn Sáng/Tối trong sidebar | Có hai lựa chọn giao diện do ứng dụng quản lý |
| Segmented Control điều hướng ba chương | Đã tùy chỉnh nền, màu chữ, trạng thái chọn và bo góc theo theme |
| Chuyển chương | Có hiệu ứng chuyển nội dung theo hướng điều hướng |
| Hover bản đồ | Tooltip cung cấp các trường dữ liệu được cấu hình |
| Reset filters | Đưa bộ lọc dữ liệu về mặc định; giữ chế độ màu và chế độ hiển thị |
| Chọn một quốc gia | Ẩn phần xếp hạng tổng hợp và hiển thị biểu đồ riêng của quốc gia theo logic tab |
| Chọn bảng màu | Có 5 chế độ trong selectbox: Standard, Universal, Deuteranopia/Protanopia Safe, Tritanopia Safe và thang xám |
| Responsive | Bố cục có xử lý màn hình hẹp và khả năng thu gọn sidebar; cần kiểm tra thêm trên thiết bị thực tế trước khi khẳng định hỗ trợ toàn diện |

## 3. Đánh giá chất lượng trực quan và accessibility

| Tiêu chí | Kết quả đánh giá |
|---|---|
| Data-Ink Ratio | Thiết kế giảm chi tiết trang trí và grid không cần thiết; chưa đo tỷ lệ định lượng |
| Pre-attentive Attributes | Dùng màu, vị trí, độ dài, kích thước và marker theo ngữ cảnh biểu đồ |
| Gestalt Principles | Có nhóm các bộ lọc, KPI và nội dung theo chương; giữ tính nhất quán giữa thành phần cùng vai trò |
| Color Accessibility | Đã triển khai 5 chế độ màu, bao gồm các palette CVD và thang xám; chưa có đủ ảnh QA/số đo tương phản để kết luận đạt chuẩn |
| Typography | Dùng Be Vietnam Pro cho nội dung và Source Serif 4 cho tiêu đề theo theme hiện tại |
| Responsive Layout | Có CSS cho màn hình hẹp và biểu đồ co giãn; chưa thay thế kiểm thử trên nhiều thiết bị thực tế |

## 4. Hiệu suất và tài nguyên

Các số liệu dưới đây là ước lượng đã được ghi nhận trong quá trình phát triển, không phải kết quả benchmark có kiểm soát:

| Metric | Giá trị tham khảo |
|---|---:|
| RAM khi idle | ~150 MB |
| RAM khi đã tải dashboard | ~300 MB |
| CPU khi idle | < 5% |
| Load time cold | ~3 giây |
| Load time cached | ~1 giây |
| Dung lượng CSV đã làm sạch | ~1,9 MB |

Các giá trị có thể thay đổi theo máy, phiên bản thư viện, dữ liệu, cache và môi trường triển khai.

## 5. Kết luận

Dashboard đã triển khai được hai nhóm nhu cầu chính: khám phá địa lý và so sánh chỉ số năng lượng/phát thải; phân tích chuỗi thời gian, phân phối, tương quan, khoảng tin cậy và dữ liệu thiếu. Ứng dụng có cấu trúc module, pipeline dữ liệu, cơ chế cache, theme Sáng/Tối và hệ thống bảng màu biểu đồ có thể lựa chọn.

Các điểm cần trình bày thận trọng trong báo cáo là: dữ liệu chỉ đến năm 2019; một số biến thiếu hoàn toàn trong giai đoạn 1960–1999; tương quan không chứng minh nhân quả; prediction interval chưa được dùng làm tính năng dự báo; kiểm thử accessibility chưa có đầy đủ minh chứng định lượng.
