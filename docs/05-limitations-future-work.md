# **Hạn chế, bài học rút ra và hướng phát triển tiếp theo
**
## **1. Hạn chế của dự án**

### **1.1. Hạn chế về dữ liệu**

| Hạn chế | Mô tả | Tác động | Giải pháp tạm thời |
|---------|-------|----------|-------------------|
| **Missing 100% 1960–1999** | 3 biến `total_electricity`, `renewable`, `no_renewable` hoàn toàn thiếu 40 năm đầu | Không thể phân tích xu hướng dài hạn cho renewable/electricity trước 2000 | Chỉ phân tích 2000–2019 cho các biến này; Tab 3 minh họa rõ missing gap |
| **Không có dữ liệu 2020+** | Dataset dừng năm 2019 | Không phản ánh xu hướng mới (COVID, năng lượng tái tạo bùng nổ 2020-2024) | Ghi chú rõ phạm vi 1960–2019 trong UI |
| **Quốc gia thiếu mã alpha-3** | Một số vùng lãnh thổ nhỏ không có mã ISO | Không hiển thị trên bản đồ Choropleth | Chỉ map 181/198 quốc gia có alpha-3 hợp lệ |
| **Aggregation level** | Dữ liệu cấp quốc gia/năm, không có cấp tỉnh/tháng | Không phân tích được biến thiên mùa vụ, vùng trong nước | Out of scope cho đề tài toàn cầu |

### **1.2. Hạn chế về phương pháp**

| Hạn chế | Mô tả | Tác động |
|---------|-------|----------|
| **Chưa có model dự báo đầy đủ** | App chỉ trực quan hóa quá khứ; CI 95% cho mean đã vẽ ở Tab 2, còn `prediction_interval_95` trong `src/statistics.py` chỉ là hàm thống kê cho quan sát mới, chưa dùng trong biểu đồ app | Cần mô hình forecast chuỗi thời gian nếu mở rộng |
| **Còn hạn chế về statistical testing đầy đủ** | Đã có CI 95%, PI 95%, Pearson/Spearman correlation với p-value và n (Tab 2); chưa có ANOVA/regression đa biến toàn diện | Mở rộng kiểm định giả thuyết khi có dữ liệu phù hợp |
| **Correlation ≠ Causation** | Scatter GDP vs CO2 và bảng correlation chỉ cho thấy tương quan; đã ghi chú rõ trên UI | Cần cẩn trọng khi suy diễn nguyên nhân-kết quả |
| **Thang màu miền giá trị lớn** | `CUSTOM_COLOR_SCALE` xanh→đỏ cũ không còn được dùng; bản đồ dùng sequential theo họ chỉ số nhưng vẫn là thang tuyến tính | Các giá trị cực đại (Trung Quốc, Mỹ) chiếm dải màu, cần cân nhắc log/quantile nếu mở rộng |

### **1.3. Hạn chế về kỹ thuật**

| Hạn chế | Mô tả | Tác động |
|---------|-------|----------|
| **Streamlit single-thread** | Không hỗ trợ concurrent users tốt | Chỉ phù hợp demo localhost, không deploy production |
| **No authentication** | Ai có link cũng truy cập được | Không bảo mật dữ liệu |
| **Client-side rendering heavy** | Plotly JS render trên browser | Mobile low-end có thể lag bản đồ 181 quốc gia |
| **Color mode phủ chưa hết** | `app/config/color_modes.py` định nghĩa 4 chế độ (đã bỏ High-Contrast Greyscale); selector đã nối vào cả 3 tab, còn KPI và histogram tổng màu cố định ở Tab 2 chưa theo mode | Đồng bộ nốt KPI/histogram và chuẩn hóa `color_discrete_map` theo tên region ở Tab 2 |
| **Thiếu minh chứng QA accessibility** | Đã có selector 4 chế độ CVD nhưng chưa chụp ảnh QA từng mode/tab và chưa đo contrast bằng công cụ | Bổ sung ảnh QA + số đo contrast theo từng mode (P0.6 trong `tech_fix.md`) |

## **2. Bài học rút ra**

### **2.1. Về xử lý dữ liệu**

- **Luôn kiểm tra missing pattern trước khi EDA**: Missing 100% ở 1960–1999 là finding quan trọng nhất, định hình toàn bộ scope phân tích.
- **Derived variables cần validation**: `CO2_per_capita` có outlier cực lớn (Qatar, Trinidad) do dân số nhỏ → cần winsorize hoặc log transform khi modeling.
- **Alpha-3 mapping là bottleneck**: 17 quốc gia/vùng không map được → cần fallback strategy (ISO 2 → 3, hoặc manual mapping).

### **2.2. Về thiết kế trực quan**

- **Dark mode lock là bắt buộc cho data viz**: Light mode của Streamlit phá vỡ color encoding → `@media (prefers-color-scheme: light)` override cứu vãn.
- **SVG icons > Emoji**: Emoji render khác nhau trên Windows/macOS/Android/iOS → SVG inline nhất quán 100%.
- **Cascading filters cần UX rõ ràng**: User dễ nhầm "Tất cả" ở sub-region khi region đã chọn → thêm placeholder text, disable khi không applicable.

### **2.3. Về kiến trúc code**

- **Component-based architecture tiết kiệm debug time**: Tách `components/tabs/` cho phép test từng tab độc lập.
- **Theme centralization**: Tất cả màu, icon, CSS trong `config/theme.py` → thay đổi 1 chỗ áp dụng toàn app.
- **State management đơn giản**: Dict filters từ sidebar → main.py filter → pass to tabs. Không cần session_state phức tạp.

## **3. Hướng nghiên cứu và phát triển tiếp theo**

### 3.1. Ngắn hạn (1-3 tháng) – Cải tiến sản phẩm hiện tại

| Mục tiêu | Chi tiết | Ưu tiên |
|----------|----------|---------|
| **Thêm Statistical Annotations** | Hiển thị 95% CI trên line chart, p-value trên scatter | Cao |
| **Outlier Handling Toggle** | User bật/tắt log scale, winsorize, remove outliers | Cao |
| **Country Comparison Mode** | Chọn 2-5 quốc gia so sánh side-by-side | Trung bình |
| **Export Functionality** | Download chart (PNG/SVG), data (CSV), report (PDF) | Trung bình |
| **Colorblind Mode Toggle** | 3 chế độ: Normal / Deuteranopia / Protanopia simulation | Cao |

### 3.2. Trung hạn (3-6 tháng) – Mở rộng chức năng

| Mục tiêu | Chi tiết | Ưu tiên |
|----------|----------|---------|
| **Forecasting Module** | ARIMA/Prophet cho CO2, renewable 2020-2030 per country | Cao |
| **Scenario Analysis** | What-if: "Nếu renewable tăng 5%/năm thì CO2 2030 bao nhiêu?" | Cao |
| **Sub-national Data** | Tích hợp dữ liệu cấp tỉnh (Việt Nam, Trung Quốc, Mỹ) | Trung bình |
| **Real-time API Integration** | Kết nối IEA, World Bank, Our World in Data API | Thấp |
| **Multi-language** | Tiếng Việt / English / French / Spanish | Thấp |

### 3.3. Dài hạn (6-12 tháng) – Platform hóa

| Mục tiêu | Chi tiết | Ưu tiên |
|----------|----------|---------|
| **Production Deployment** | Docker + Kubernetes, PostgreSQL, Redis cache, Auth0 | Cao |
| **Multi-user & Collaboration** | Workspace, sharing, comments, versioning | Trung bình |
| **ML-powered Insights** | Auto-detect anomalies, trend changes, policy impact | Cao |
| **Decision Support System** | Policy simulator: carbon tax, renewable subsidy, efficiency standards | Cao |
| **Academic Publication** | Viết paper: "Interactive Visual Analytics for Energy Transition Policy" | Trung bình |

## 4. Kết luận

Dự án đã hoàn thiện nền tảng dữ liệu, dashboard tương tác và tài liệu cho hai User Stories. Tuy nhiên, phần phân phối thống kê, confidence interval, statistical testing và forecasting nên được hoàn thiện trước khi kết luận 100% CLO5/CLO6.

- Có 2 User Stories và pipeline dữ liệu rõ ràng.
- Dashboard tương tác chạy localhost/Streamlit ổn định.
- Code tách components, dữ liệu được cache và báo cáo được tổ chức trong `docs/`.
- Dark theme và SVG icons đã được triển khai.
- Bảng màu cần có mode chuyên biệt cho CVD và redundant encoding mới đủ cho yêu cầu tiếp cận cao.

**Điểm mạnh**: Pipeline dữ liệu rõ ràng, component architecture, theme system tập trung, UX mượt mà cross-device.

**Điểm cần cải thiện**: Forecasting, statistical testing, production deployment, multi-user.

**Sẵn sàng cho bảo vệ cuối kỳ**