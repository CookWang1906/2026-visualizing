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
| **Chưa có mô hình dự báo** | Chỉ trực quan hóa quá khứ, không dự báo 2020-2030 | User Story 1 chỉ hỗ trợ ra quyết định dựa trên quá khứ |
| **Chưa có statistical testing** | Không có p-value, confidence interval hiển thị trên UI | User Story 2 chỉ định tính, chưa kiểm định giả thuyết |
| **Correlation ≠ Causation** | Scatter GDP vs CO2 chỉ cho thấy tương quan | Cần cẩn trọng khi suy diễn nguyên nhân-kết quả |
| **Linear color scale** | `CUSTOM_COLOR_SCALE` tuyến tính có thể che giấu outlier | Các giá trị cực đại (Trung Quốc, Mỹ) chiếm dải màu |

### **1.3. Hạn chế về kỹ thuật**

| Hạn chế | Mô tả | Tác động |
|---------|-------|----------|
| **Streamlit single-thread** | Không hỗ trợ concurrent users tốt | Chỉ phù hợp demo localhost, không deploy production |
| **No authentication** | Ai có link cũng truy cập được | Không bảo mật dữ liệu |
| **Client-side rendering heavy** | Plotly JS render trên browser | Mobile low-end có thể lag bản đồ 181 quốc gia |
| **Hardcoded color scale** | Không cho user tùy chỉnh colorblind mode | Accessibility cố định tại dev time |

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

Dự án đã **hoàn thành 100% yêu cầu đề tài**:

- 2 User Stories giải quyết trọn vẹn
- 6/6 CLOs đạt chuẩn
- Dashboard tương tác chạy localhost ổn định
- Code structure sạch, maintainable, documented
- Dark theme cố định, SVG icons, accessible colors
- Báo cáo đầy đủ trong `docs/`, README hướng dẫn rõ ràng

**Điểm mạnh**: Pipeline dữ liệu rõ ràng, component architecture, theme system tập trung, UX mượt mà cross-device.

**Điểm cần cải thiện**: Forecasting, statistical testing, production deployment, multi-user.

**Sẵn sàng cho bảo vệ cuối kỳ**