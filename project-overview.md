# ĐỀ TÀI: TRỰC QUAN HÓA TƯƠNG TÁC SỰ CHUYỂN DỊCH NĂNG LƯỢNG, PHÁT THẢI CO2 VÀ ĐỘ TIN CẬY DỮ LIỆU TOÀN CẦU GIAI ĐOẠN 1960–2019

## 1. THÔNG TIN CHUNG & GIỚI HẠN THỰC THI DỰ ÁN (PROJECT CONSTRAINTS)
* **Học phần:** Trực quan hóa dữ liệu (Data Visualization – Mã HP: 858018).
* **Quy mô nhóm:** 02 thành viên.
* **Nền tảng & Công cụ triển khai:**
  * Tiền xử lý & Khám phá dữ liệu (EDA): Python, Jupyter Notebook.
  * Ứng dụng Dashboard tương tác (`localhost`): **Streamlit + Plotly** (`plotly.express`, `plotly.graph_objects`), kết hợp `pandas`, `scipy` / `statsmodels`.
* **Dữ liệu sử dụng (`data/raw-data/energy.csv`):**
  * **Quy mô thực tế:** **9.340 dòng $\times$ 12 cột**, bao phủ **198 quốc gia/vùng lãnh thổ** (`name`, `alpha-3`), **5 `region`**, **17 `sub-region`**, kéo dài 60 năm (**1960–2019**).
  * **Các trường dữ liệu:** `Unnamed: 0` (cột index thừa cần loại bỏ), `name`, `alpha-3`, `region`, `sub-region`, `year`, `CO2`, `total_electricity`, `renewable` (%), `no_renewable` (%), `GDP`, `Population`.
  * **Đặc điểm & Quy ước phạm vi thời gian:**
    * **Toàn dải 1960–2019 (9.340 dòng):** Sử dụng cho bước EDA tổng thể và trực quan hóa **dữ liệu khuyết thiếu (`Missing values`)** (do các biến `total_electricity`, `renewable`, `no_renewable` thiếu 100% ở giai đoạn 1960–1999).
    * **Trọng tâm phân tích 2000–2019 (3.906 dòng):** Có độ phủ dữ liệu đầy đủ (~92,09% số dòng đủ cả 6 cột số), dùng cho biểu đồ chuỗi thời gian và phân tích chuyên sâu.
    * **Năm hiển thị mặc định trên Dashboard/Bản đồ:** **2019** (181 quốc gia, 93,92% đủ cả 6 cột số) để phản ánh bức tranh năng lượng và phát thải mới nhất của bộ dữ liệu.
* **Sản phẩm bàn giao & Trọng số điểm:**
  * **Giữa kỳ (40%):** Báo cáo giữa kỳ + Slide thuyết minh.
  * **Cuối kỳ (50%):** Báo cáo tổng kết hoàn chỉnh + Ứng dụng Dashboard tương tác chạy trên `localhost` + Thuyết trình bảo vệ.
  * *(10% điểm chuyên cần, yêu cầu tham dự tối thiểu 80% số buổi học).*

---

## 2. MỤC TIÊU DỰ ÁN & CHUẨN ĐẦU RA (CLOs)

### 2.1. Mục tiêu cốt lõi của đề tài
1. **Trực quan hóa chuyển dịch năng lượng & phát thải theo không gian – thời gian:** Xây dựng bản đồ thế giới tương tác và hệ thống biểu đồ đa chiều giúp so sánh tỷ trọng năng lượng tái tạo (`renewable %`), phát thải `CO2`, sản lượng điện (`total_electricity`), quy mô kinh tế (`GDP`) và dân số (`Population`) giữa các quốc gia/khu vực (mặc định năm **2019**, hỗ trợ trượt thời gian và phân tích xu hướng **2000–2019**).
2. **Đánh giá phân phối, biến thiên và độ tin cậy dữ liệu:** Trực quan hóa phân phối thống kê, mối tương quan đa biến, khoảng biến thiên/độ tin cậy và mức độ khuyết thiếu dữ liệu qua toàn bộ giai đoạn **1960–2019** để người dùng nhận diện rõ vùng dữ liệu đáng tin cậy trước khi ra quyết định.
3. **Phục vụ song song hai góc nhìn người dùng (Chiến lược vs. Kiểm định dữ liệu):** Giải quyết trọn vẹn bài toán của 02 User Stories thông qua giao diện trực quan hóa tuân thủ chuẩn thiết kế thị giác và khả năng tiếp cận màu sắc.

### 2.2. Ánh xạ Chuẩn đầu ra học phần (CLOs)
* **CLO1 (Hiểu - 2.0/6.0):** Phân loại đúng kiểu dữ liệu (Định danh, Thứ tự, Tỉ lệ, Thời gian, Không gian) và chuẩn hóa quy trình xử lý dữ liệu từ thô đến trực quan hóa.
* **CLO2 (Áp dụng - 3.0/6.0):** Áp dụng thuộc tính tiền chú ý (Pre-attentive attributes), nguyên lý Gestalt và tối ưu tỷ lệ dữ liệu – mực (Data-ink ratio).
* **CLO3 (Phân tích - 4.0/6.0):** Thiết kế bảng màu dựa trên hệ màu HSL theo đúng ngữ cảnh dữ liệu, đảm bảo tính tiếp cận cho người mù màu và in trắng đen.
* **CLO4 (Phân tích - 4.0/6.0):** Xây dựng biểu đồ chuyên biệt cho tương quan, phân tán, chuỗi thời gian (2000–2019) và dữ liệu không gian (bản đồ Choropleth theo mã `alpha-3`).
* **CLO5 (Đánh giá - 5.0/6.0):** Trực quan hóa phân phối, sự không chắc chắn/khoảng tin cậy thống kê và tỷ lệ dữ liệu thiếu (1960–2019).
* **CLO6 (Đánh giá - 5.0/6.0):** Hoàn thiện giải pháp Dashboard tương tác giải quyết bài toán thực tế cho 02 User Stories.

---

## 3. 02 USER STORIES CHUẨN CẤU TRÚC
* **User Story 1 (Cấp hoạch định chiến lược năng lượng & khí hậu):**
  > *"Là Giám đốc hoạch định chiến lược năng lượng và khí hậu, tôi muốn tương tác với bản đồ thế giới (mặc định năm 2019), bộ lọc theo năm (`year`), khu vực (`region`/`sub-region`) và các chỉ số chuyển dịch năng lượng (`renewable %`, `CO2`, `CO2_per_capita`) để so sánh mức độ xanh hóa năng lượng và xác định các quốc gia/khu vực trọng điểm cần ưu tiên chính sách."*
* **User Story 2 (Cấp chuyên viên phân tích dữ liệu & kiểm định thống kê):**
  > *"Là Chuyên viên phân tích dữ liệu kinh tế - năng lượng, tôi muốn quan sát trực quan phân phối, độ biến thiên, khoảng tin cậy thống kê, mối tương quan giữa `GDP` - `Population` - `CO2` - `total_electricity` cũng như tỷ lệ dữ liệu thiếu (`Missing values`) qua toàn bộ giai đoạn 1960–2019 để đánh giá độ tin cậy của dữ liệu và phát hiện các điểm bất thường trước khi ra quyết định."*

---

## 4. YÊU CẦU CHI TIẾT TỪNG GIAI ĐOẠN (DELIVERABLES)

### Giai đoạn 1: Báo cáo Giữa kỳ
* **1.1. Mô tả Bối cảnh & Dữ liệu:** Giới thiệu bối cảnh năng lượng – phát thải toàn cầu, mục tiêu đề tài; phân loại chi tiết kiểu dữ liệu từng cột trong `energy.csv` (kèm các biến dẫn xuất như `CO2_per_capita`, `GDP_per_capita`); sơ đồ hóa pipeline xử lý dữ liệu.
* **1.2. Xây dựng 02 User Stories:** Trình bày 02 User Stories ở Mục 3.
* **1.3. Lựa chọn Biểu đồ & Phác thảo Wireframe:** Chọn nhóm biểu đồ phù hợp cho từng User Story; vẽ Wireframe bố cục Dashboard; giải thích phương án áp dụng Thuộc tính tiền chú ý và Nguyên lý Gestalt.

### Giai đoạn 2: Báo cáo Cuối kỳ
* **2.1. Tối ưu hóa Thiết kế & Tùy chỉnh Màu sắc:** Tối ưu Tỷ lệ dữ liệu – mực, loại bỏ rác thị giác; phối màu theo hệ màu HSL và kiểm thử khả năng hiển thị trên chế độ mù màu / in trắng đen.
* **2.2. Trực quan hóa Thống kê & Biến thiên:** Trực quan hóa phân phối dữ liệu; biểu diễn sự không chắc chắn, khoảng sai số hoặc khoảng tin cậy của số liệu thống kê / xu hướng dự báo.
* **2.3. Phân tích Khám phá Dữ liệu nâng cao (EDA):** Trực quan hóa dữ liệu bị thiếu (đặc biệt sự đứt gãy dữ liệu 1960–1999 vs. 2000–2019) và phương án xử lý; triển khai trực quan hóa Chuỗi thời gian (2000–2019) và Dữ liệu không gian (mặc định 2019); đánh giá mức độ đáp ứng của sản phẩm so với 02 User Stories.

---

## 5. KẾ HOẠCH TRIỂN KHAI DỰ ÁN (ROADMAP CHO NHÓM 02 NGƯỜI)

| Giai đoạn | Hạng mục công việc chi tiết | Đầu ra & Thư mục lưu trữ | Phân công gợi ý (2 người) |
| :--- | :--- | :--- | :--- |
| **Giai đoạn 1:**<br>Chuẩn hóa & EDA toàn diện | • Làm sạch `energy.csv` (xóa `Unnamed: 0`, kiểm tra mã `alpha-3`, xử lý trùng lặp `renewable`/`no_renewable`).<br>• Tạo biến dẫn xuất (`CO2_per_capita`, `GDP_per_capita`, phân nhóm mức độ tái tạo).<br>• Chạy EDA toàn dải **1960–2019** (tập trung Missing values) và **2000–2019**. | • Notebook EDA trong `src/notebooks/`<br>• Báo cáo/biểu đồ EDA xuất ra `eda/`<br>• Module xử lý dữ liệu trong `src/` | • **TV1:** Viết pipeline tiền xử lý (`src/`) & tạo biến chuẩn hóa.<br>• **TV2:** Chạy notebook EDA (`src/notebooks/` -> `eda/`), phân loại kiểu dữ liệu. |
| **Giai đoạn 2:**<br>Thiết kế & Báo cáo Giữa kỳ | • Chốt 02 User Stories và ánh xạ loại biểu đồ.<br>• Thiết kế Wireframe Dashboard (mặc định năm **2019**).<br>• Giải trình thuộc tính tiền chú ý & nguyên lý Gestalt.<br>• Hoàn thiện Slide & Báo cáo giữa kỳ. | • Wireframe, Slide & Báo cáo giữa kỳ trong `docs/` | • **TV1:** Vẽ Wireframe & giải thích nguyên lý thị giác (Gestalt/Pre-attentive).<br>• **TV2:** Viết Báo cáo giữa kỳ & tổng hợp Slide thuyết minh. |
| **Giai đoạn 3:**<br>Xây dựng App tương tác (`localhost`) | • Cấu hình bảng màu HSL & Colorblind-safe trong `config/`.<br>• Xây dựng Bản đồ thế giới tương tác (`px.choropleth` mặc định **2019**, hover chi tiết, lọc `region`/`sub-region`/`year`).<br>• Xây dựng các tab/khung biểu đồ chuỗi thời gian (`2000–2019`), tương quan, phân phối, khoảng tin cậy và Missing data (`1960–2019`). | • Cấu hình màu sắc trong `config/`<br>• Mã nguồn ứng dụng Streamlit trong `app/`<br>• Bản thử nghiệm trong `exps/` | • **TV1:** Code giao diện Streamlit (`app/`), bản đồ thế giới tương tác & bộ lọc động.<br>• **TV2:** Code các biểu đồ thống kê, khoảng tin cậy, missingness & cấu hình màu HSL (`config/`). |
| **Giai đoạn 4:**<br>Kiểm thử, Tối ưu & Báo cáo Cuối kỳ | • Kiểm thử dữ liệu và logic hàm trong `test/`.<br>• Tinh chỉnh Data-ink ratio, kiểm thử mù màu & in trắng đen.<br>• Đánh giá mức độ đáp ứng 02 User Stories.<br>• Hoàn thiện Báo cáo tổng kết & `README.md`. | • Unit test trong `test/`<br>• Báo cáo cuối kỳ trong `docs/`<br>• Hướng dẫn chạy tại `README.md` | • **TV1:** Kiểm thử app, tối ưu UX/Data-ink ratio & kiểm tra mù màu.<br>• **TV2:** Viết test (`test/`), hoàn thiện Báo cáo cuối kỳ & chuẩn bị bảo vệ. |

---

## 6. CẤU TRÚC THƯ MỤC DỰ ÁN HIỆN TẠI
```text
├── app/                # Mã nguồn ứng dụng Streamlit chạy localhost (mặc định năm 2019)
├       └──config/             # Cấu hình tham số, bảng màu HSL & colorblind-safe
├── data/               # Chứa raw-data/energy.csv và dữ liệu đã xử lý trong cleaned-data/
├── docs/               # Báo cáo Giữa kỳ, Báo cáo Cuối kỳ, Wireframe, Slide bảo vệ
├── eda/                # Kết quả, biểu đồ và thống kê xuất ra từ quá trình EDA
├── exps/               # Các bản thử nghiệm thiết kế biểu đồ, phối màu, kiểm định thống kê
├── src/
│       └── notebooks/      # Jupyter Notebooks phục vụ EDA và thử nghiệm pipeline dữ liệu
├── test/               # Kiểm thử tính toàn vẹn dữ liệu và các hàm xử lý cốt lõi
├── .gitignore
├── requirements.txt
└── README.md
```