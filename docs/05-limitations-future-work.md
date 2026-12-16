# Hạn chế, bài học rút ra và định hướng tiếp theo

## 1. Hạn chế của dự án

### 1.1. Hạn chế về dữ liệu

| Hạn chế | Mô tả | Ảnh hưởng đến phân tích |
|---|---|---|
| Thiếu dữ liệu 1960–1999 | `total_electricity`, `renewable` và `no_renewable` được ghi nhận thiếu 100% trong 40 năm đầu | Không thể phân tích xu hướng dài hạn của các biến này trước năm 2000 |
| Không có dữ liệu sau 2019 | Bộ dữ liệu kết thúc ở năm 2019 | Không phản ánh các thay đổi trong giai đoạn 2020 trở đi |
| Thiếu mã alpha-3 hợp lệ | Một số quốc gia/vùng lãnh thổ không thể ánh xạ lên bản đồ | Bản đồ không thể hiển thị đầy đủ mọi dòng dữ liệu; dashboard tập trung vào các quốc gia có mã phù hợp |
| Dữ liệu tổng hợp theo quốc gia/năm | Không có dữ liệu cấp tỉnh/tháng trong phạm vi hiện tại | Không phân tích được biến động nội địa hoặc mùa vụ |
| Độ phủ không đồng đều | Số quan sát hợp lệ thay đổi theo biến và năm | Các thống kê giữa nhóm/năm có thể dựa trên cỡ mẫu khác nhau |

### 1.2. Hạn chế về phương pháp

| Hạn chế | Mô tả | Ảnh hưởng |
|---|---|---|
| Chưa có mô hình forecast trong ứng dụng | Dashboard mô tả dữ liệu lịch sử; `prediction_interval_95` chỉ là hàm trong module thống kê và chưa được tích hợp thành biểu đồ dự báo | Không đưa ra dự báo CO₂ hoặc renewable cho các năm tương lai |
| Kiểm định thống kê chưa bao quát mọi giả thuyết | Có CI 95%, tương quan Pearson/Spearman và một số phép phân tích mô tả; chưa có hệ thống kiểm định đa biến/ANOVA toàn diện | Kết quả chỉ hỗ trợ mô tả và khám phá trong phạm vi đã xây dựng |
| Tương quan không đồng nghĩa nhân quả | GDP, dân số, điện năng và CO₂ có thể đồng biến do nhiều yếu tố | Không thể kết luận biến này gây ra biến kia chỉ từ scatter/correlation |
| Giá trị cực đại làm lệch thang màu | Một số quốc gia có quy mô phát thải rất lớn | Các quốc gia có giá trị nhỏ có thể khó phân biệt trên thang tuyến tính |
| Phụ thuộc vào đơn vị dữ liệu nguồn | `co2_per_capita` hiện tính bằng `CO2 * 1e3 / Population`, giả định CO₂ là nghìn tấn và dân số là người | Nếu đơn vị hoặc quy ước của dữ liệu nguồn thay đổi, cần cập nhật hệ số chuyển đổi và kiểm tra lại kết quả |

### 1.3. Hạn chế về kỹ thuật và trải nghiệm

| Hạn chế | Mô tả | Ảnh hưởng |
|---|---|---|
| Phụ thuộc vào Streamlit rerun/state | Tương tác widget làm ứng dụng chạy lại script và phụ thuộc vào `session_state` | Luồng trạng thái phức tạp cần được quản lý cẩn thận khi mở rộng |
| Chưa có xác thực người dùng | Ứng dụng hiện được thiết kế như dashboard học phần/demo | Không phù hợp để quản lý dữ liệu hoặc phân quyền nhạy cảm |
| Tải biểu đồ ở trình duyệt | Plotly thực hiện phần lớn việc hiển thị tương tác phía client | Thiết bị cấu hình thấp có thể gặp độ trễ với biểu đồ nặng |
| Accessibility chưa được kiểm chứng đầy đủ | Có 5 chế độ màu, kiểu nét/marker bổ sung và theme Sáng/Tối; chưa hoàn thành bộ ảnh QA CVD và đo tương phản toàn diện | Chưa đủ cơ sở khẳng định đạt một chuẩn accessibility cụ thể |
| Chưa có benchmark chuẩn hóa | Thời gian tải và mức dùng tài nguyên mới là số liệu tham khảo | Khó so sánh hiệu năng giữa các môi trường |

## 2. Bài học rút ra

### 2.1. Về xử lý dữ liệu

- Kiểm tra missing pattern trước khi chọn phạm vi phân tích; tình trạng thiếu 100% ở một số biến trong giai đoạn 1960–1999 ảnh hưởng trực tiếp đến phạm vi biểu đồ.
- Biến dẫn xuất phải được kiểm tra cả công thức lẫn đơn vị. Trong mã hiện tại, `co2_per_capita` dùng `CO2 * 1e3 / Population` để chuyển nghìn tấn thành tấn trước khi chia cho dân số.
- Mã định danh không gian như `alpha-3` cần được xác thực theo chuẩn trước khi sử dụng cho bản đồ; pipeline preprocessing hiện tại mới kiểm tra sự hiện diện của cột này, chưa xác minh từng mã.
- Nên giữ missing values trong phân tích độ tin cậy thay vì tự động điền khuyết mà không giải thích.

### 2.2. Về thiết kế trực quan

- Chọn loại biểu đồ theo câu hỏi: bản đồ cho phân bố không gian, line chart cho xu hướng, scatter cho mối liên hệ, histogram/boxplot cho phân phối và biểu đồ riêng cho missingness.
- Màu sắc nên được dùng có chủ đích và nhất quán; ánh xạ màu theo tên nhóm giúp tránh đổi màu ngoài ý muốn khi bộ lọc thay đổi.
- Không nên mã hóa thông tin chỉ bằng màu; marker, line dash, nhãn và tooltip có thể bổ sung cách đọc.
- Theme giao diện và color mode của biểu đồ là hai chức năng khác nhau, cần được quản lý độc lập.
- Kiểm thử trên cả Sáng/Tối và các chế độ màu giúp phát hiện vấn đề tương phản mà chỉ nhìn một trạng thái có thể bỏ sót.

### 2.3. Về kiến trúc phần mềm

- Tách phần nạp dữ liệu, xử lý thống kê, bộ lọc, theme và từng khu vực biểu đồ giúp dễ bảo trì.
- Tập trung palette và nhãn chỉ số trong module cấu hình giúp hạn chế hard-code rải rác.
- Quản lý `session_state` rõ ràng để Reset bộ lọc không vô tình xóa các tùy chọn giao diện mà người dùng muốn giữ.
- Kiểm thử hàm tính toán độc lập giúp phát hiện lỗi thống kê trước khi kết quả được đưa lên giao diện.

## 3. Định hướng cải thiện và khả năng chuyển nền tảng

Dự án hiện tại được xem là phiên bản hoàn thiện trong phạm vi học phần. Không đặt mục tiêu mở rộng thêm nhiều tính năng trên ứng dụng Streamlit này. Nếu có một phiên bản tiếp theo được xây dựng bằng ngôn ngữ hoặc nền tảng khác, có thể cân nhắc các hướng sau:

1. **Cập nhật dữ liệu:** tìm nguồn dữ liệu mới hơn 2019 và thiết kế bước kiểm tra schema, đơn vị, missingness trước khi tích hợp.
2. **Mở rộng phân tích:** cân nhắc mô hình dự báo chuỗi thời gian, phân tích kịch bản hoặc kiểm định đa biến khi có dữ liệu và mục tiêu phù hợp.
3. **Tăng độ tin cậy thống kê:** chuẩn hóa cách báo cáo cỡ mẫu, CI/PI, p-value và điều kiện áp dụng của từng phép kiểm định.
4. **Hoàn thiện accessibility:** kiểm tra contrast bằng công cụ, mô phỏng các dạng CVD và đánh giá trên thiết bị thực tế.
5. **Tái sử dụng khi chuyển nền tảng:** giữ lại schema dữ liệu, công thức đã kiểm chứng, định nghĩa chỉ số, palette, mô tả biểu đồ và bộ test làm cơ sở đối chiếu cho ứng dụng mới.

Các mục trên là hướng tham khảo cho một phiên bản khác, không phải cam kết tiếp tục phát triển ứng dụng Streamlit hiện tại.

## 4. Kết luận

Dự án đã xây dựng được pipeline xử lý dữ liệu và dashboard tương tác cho hai nhóm nhu cầu: khám phá chuyển dịch năng lượng/phát thải theo địa lý và phân tích thống kê/độ tin cậy dữ liệu. Các thành phần chính được tách module; ứng dụng có ba khu vực phân tích, bộ lọc phân cấp, KPI, theme Sáng/Tối và hệ màu biểu đồ với các chế độ hỗ trợ CVD.

Khi diễn giải kết quả cần lưu ý phạm vi dữ liệu kết thúc năm 2019, missingness trong giai đoạn 1960–1999, sự khác nhau về cỡ mẫu, đơn vị của biến dẫn xuất và giới hạn của suy luận tương quan. Các tuyên bố về accessibility và hiệu năng cũng cần được giới hạn theo minh chứng thực tế hiện có.

Nếu chuyển sang một nền tảng khác, phần có giá trị tái sử dụng nhất là dữ liệu đã chuẩn hóa, quy tắc tính toán, định nghĩa các chỉ số, logic lọc, thiết kế biểu đồ và bộ kiểm thử – không nhất thiết phải giữ nguyên cách triển khai giao diện của Streamlit.
