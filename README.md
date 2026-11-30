# **Giới thiệu sơ lược về đề tài**

- Đề tài mang tên "Khám phá và trực quan hóa đặc trưng chất lượng cà phê toàn cầu", sử dụng bộ dữ liệu chuẩn từ Viện Chất lượng Cà phê (Coffee Quality Institute - CQI).

- Nguồn gốc của bộ dữ liệu:
    - Link chứa file data gốc (raw-data): https://github.com/jldbc/coffee-quality-database
    - Link chứa file data được kết hợp (final-data): https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-07-07
- Quy mô của bộ dữ liệu: 1.339 mẫu (1.311 Arabica, 28 Robusta) đến từ 37 quốc gia.

- Dưới đây là mô tả ngắn gọn về các trọng tâm của đề tài:
    - Mục tiêu cốt lõi: Khai thác, làm sạch và trực quan hóa các yếu tố kỹ thuật (như độ cao vùng trồng, phương pháp sơ chế, chủng loại hạt) để đánh giá mối liên hệ của chúng đối với tổng điểm chất lượng và hồ sơ hương vị hạt cà phê trên toàn thế giới.
    - Quy trình thực hiện:
        - Tiền xử lý dữ liệu thực tế (xử lý giá trị khuyết, lọc bỏ các giá trị dị biệt/bất hợp lý về độ cao và điểm số).
        - Ứng dụng khung phân tích What–Why–How của Munzner nhằm thiết kế các tác vụ khám phá, so sánh và lựa chọn kênh thị giác tối ưu.
        - Triển khai sản phẩm cuối cùng dưới dạng Web App tương tác bằng Python và Streamlit, phục vụ các nhóm người dùng chuyên môn như nhà quản lý chiến lược hay chuyên gia kiểm định (Q-Grader).

## **BẢN KẾ HOẠCH**

### **KHUNG TƯ DUY PHÂN TÍCH (WHAT – WHY – HOW)**

- Để đáp ứng chuẩn đầu ra khắt khe của môn học, đồ án triển khai ma trận What – Why – How cho bài toán trọng tâm: “Phương pháp sơ chế nào cho chất lượng điểm số cao và đồng đều nhất ở các vùng trồng cao trên 1.000m?”
    - WHAT (Dữ liệu trích xuất): Bảng dữ liệu đã làm sạch gồm các trường: country_of_origin, species, processing_method, altitude_mean_meters, aroma, flavor, acidity, body, và total_cup_points.
    - WHY (Tác vụ phân tích):
        - Explore: Khám phá phân phối điểm số của các phương pháp sơ chế ở độ cao $> 1000m$.
        - Compare: So sánh mức độ đồng đều và giá trị trung bình giữa các nhóm phương pháp sơ chế khác nhau.
    - HOW (Mã hóa trực quan):
        - Marks: Dùng điểm (Points) cho biểu đồ phân tán và hình chữ nhật (Bars) cho biểu đồ cột/box.
        - Channels: Sử dụng kênh vị trí (Spatial position) cho trục độ cao và điểm số, kết hợp kênh màu sắc (Color hue) để phân biệt các phương pháp sơ chế, áp dụng nguyên tắc tương phản nhằm tránh làm người xem ngộ nhận.

### **XÂY DỰNG 02 USER STORIES (DÙNG CHO BÁO CÁO GIỮA KỲ)**

Ứng dụng Web Streamlit được thiết kế phục vụ song song 02 đối tượng người dùng với mục tiêu khác nhau:

- User Story 1 (Dành cho Nhà quản lý chiến lược / Hiệp hội xuất khẩu):
    - Phát biểu: "Là một Giám đốc Chiến lược thị trường, tôi muốn nhìn thấy bản đồ phân bố tổng quan chất lượng cà phê toàn cầu và lọc nhanh các quốc gia đạt chuẩn, để đưa ra quyết định nhập khẩu và định hướng vùng nguyên liệu."
- User Story 2 (Dành cho Chuyên gia nông nghiệp / Kiểm định viên Q-Grader):
    - Phát biểu: "Là một Chuyên gia phân tích kỹ thuật, tôi muốn tương tác với các thanh trượt (sliders) để lọc riêng nhóm độ cao $> 1000m$ và so sánh chi tiết điểm số cảm quan (aroma, flavor, acidity) theo từng phương pháp sơ chế, để tìm ra quy trình chế biến tối ưu nhất."

### **THIẾT KẾ GIAO DIỆN VÀ NGUYÊN LÝ NHẬN THỨC (WIRE & VISUAL DESIGN)**

- Bố cục Wireframe (Dashboard Layout):
    - Vùng Header: Tiêu đề ứng dụng, mô tả ngắn và bộ thông số tổng quan dạng số liệu nổi bật (Metrics: Tổng số mẫu, Điểm trung bình toàn cầu, Số quốc gia đạt chuẩn).
    - Vùng Sidebar (Bên trái): Các widget tương tác (Bộ lọc quốc gia, thanh trượt khoảng độ cao, lựa chọn phương pháp sơ chế).
    - Vùng Main Content (Bên phải): Sắp xếp theo thứ tự ưu tiên thị giác:
        - Bản đồ Choropleth/Scatter Map thế giới (Overview first).
        - Biểu đồ phân tán (Scatter Plot) thể hiện tương quan độ cao và tổng điểm (Zoom and filter).
        - Biểu đồ cột/Boxplot so sánh chi tiết điểm hương vị theo phương pháp sơ chế.

- Áp dụng Nguyên lý Nhận thức Thị giác:
    - Thuộc tính tiền chú ý (Pre-attentive attributes): Sử dụng màu sắc đậm/nổi bật để thu hút ánh nhìn vào các nhóm cà phê đạt điểm số vượt trội (total_cup_points > 85).
    - Nguyên lý Gestalt (Luật Gần gũi & Tương đồng): Gom nhóm các biểu đồ cùng chủ đề cảm quan vào chung một khung (Container/Card) để người xem tự động liên kết chúng là một khối thông tin thống nhất.

### **LỘ TRÌNH THỰC THI CHI TIẾT (STEP-BY-STEP ROADMAP)**

Giai đoạn,Nội dung công việc cụ thể,Sản phẩm đầu ra bắt buộc
Giai đoạn 1: Chuẩn bị & Tài liệu Giữa kỳ,- Tải bộ dữ liệu gốc từ TidyTuesday.- Viết 02 User Stories chuẩn chỉnh.- Phác thảo sơ đồ Wireframe giao diện và giải trình lý thuyết nhận thức thị giác.,- Báo cáo Giữa kỳ hoàn thiện.- File phác thảo bố cục Dashboard.
Giai đoạn 2: Kỹ thuật Dữ liệu & EDA,"- Viết Notebook Python/R làm sạch dữ liệu (loại bỏ điểm 0, chuẩn hóa độ cao 200m–3000m, xử lý NA).- Lưu file thành cleaned_coffee.csv vào thư mục riêng.- Xây dựng Notebook EDA phân tích khám phá ban đầu.",- Thư mục chứa dữ liệu sạch.- Notebook EDA hoàn chỉnh.
Giai đoạn 3: Lập trình Web App (Streamlit),"- Khởi tạo cấu trúc dự án Streamlit local.- Lập trình tích hợp các widget tương tác (file uploader, sliders, selectbox).- Nhúng các biểu đồ tương tác cao cấp bằng Plotly (bản đồ hover thông tin, biểu đồ phân tán đa chiều).",- Mã nguồn ứng dụng Web (app.py).
Giai đoạn 4: Kiểm thử & Báo cáo Cuối kỳ,"- Chạy thử nghiệm ứng dụng, kiểm tra hiệu năng khi tương tác.- Viết nội dung kiểm chứng (Evaluation) đối chiếu kết quả thực tế trên Web App với 02 User Stories ở Giai đoạn 1.- Đóng gói toàn bộ source code và báo cáo nộp giảng viên.",- Sản phẩm Web App hoàn chỉnh.- Báo cáo Cuối kỳ đầy đủ minh chứng.