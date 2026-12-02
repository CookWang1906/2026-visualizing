# Energy Transition & CO2 Analytics Platform

**Đề tài:** Trực quan hóa tương tác sự chuyển dịch năng lượng, phát thải CO₂ và độ tin cậy dữ liệu toàn cầu giai đoạn 1960–2019  
**Học phần:** Trực quan hóa dữ liệu (Data Visualization – Mã HP: 858018)  
**Nền tảng:** Streamlit + Plotly + Pandas  
**Chạy tại:** Localhost (`localhost:8501`) | Streamlit Cloud (tự động deploy từ GitHub main branch)

<!-- HERO IMAGE: click vào ảnh sẽ mở trang web deploy -->
<div align="center">
  <a href="https://visualizing-energy-2026.streamlit.app/">
    <img src="assets/hero.png" alt="Energy Transition & CO2 Analytics Platform" width="100%">
  </a>
</div>

---

## Mục lục

- [Tổng quan](#tổng-quan)
- [Cài đặt và chạy](#cài-đặt-và-chạy)
- [Triển khai Streamlit Cloud](#triển-khai-streamlit-cloud)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Tính năng chính](#tính-năng-chính)
- [User Stories](#user-stories)
- [Công nghệ sử dụng](#công-nghệ-sử-dụng)
- [Báo cáo và tài liệu](#báo-cáo-và-tài-liệu)

---

## Tổng quan

Dashboard tương tác phục vụ hai đối tượng người dùng qua hai User Stories:

| User Story | Đối tượng | Mục tiêu |
|------------|-----------|----------|
| **US1** | Giám đốc hoạch định chiến lược năng lượng & khí hậu | Tương tác bản đồ thế giới (mặc định 2019), lọc năm/khu vực/chỉ số để so sánh mức độ xanh hóa, xác định quốc gia trọng điểm |
| **US2** | Chuyên viên phân tích dữ liệu kinh tế - năng lượng | Quan sát phân phối, độ biến thiên, khoảng tin cậy, tương quan GDP-Population-CO₂-Electricity, tỷ lệ missing data 1960–2019 |

Điểm nổi bật:
- **Dark theme cố định** – Giao diện tối nhất quán dù OS bật Light mode
- **Hệ màu HSL colorblind-safe** – Tested Deuteranopia, Protanopia, Tritanopia
- **Responsive** – Desktop, tablet, mobile (sidebar collapse)
- **Accessibility** – SVG icons, contrast ratio ≥ 4.5:1, semantic HTML
- **Hiệu năng** – `@st.cache_data`, lazy load, khởi động nguội ~3s

---

## Cài đặt và chạy

### Yêu cầu
- Python 3.11+
- Git

### Các bước

```bash
# 1. Clone repository
git clone <repository-url>
cd final-project

# 2. Tạo virtual environment (khuyến nghị)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Cài dependencies
pip install -r requirements.txt

# 4. Chạy ứng dụng
streamlit run app/main.py
```

### Truy cập
Mở trình duyệt tại: **http://localhost:8501**

---

## Triển khai Streamlit Cloud

Ứng dụng được deploy tự động trên **Streamlit Cloud** từ nhánh `main` của GitHub repository.

**Cách setup:**
1. Push code lên GitHub (nhánh `main`)
2. Vào [share.streamlit.io](https://share.streamlit.io), đăng nhập GitHub
3. Chọn repository `final-project`, branch `main`, file entry point `app/main.py`
4. Streamlit Cloud sẽ tự động build từ `requirements.txt` và deploy
5. Mỗi push lên `main` trigger build mới tự động

**Lưu ý:**
- Dữ liệu CSV (~2MB) đã include trong repo (`data/cleaned-data/`) – dưới giới hạn 100MB của Streamlit Cloud
- Cấu hình theme qua `.streamlit/config.toml`
- Không cần external storage hay database

---

## Cấu trúc thư mục

```text
my-project/
├── eda/                    # Kết quả EDA: biểu đồ PNG, thống kê CSV
├── data/                   # Dữ liệu: raw-data/energy.csv, cleaned-data/
├── src/                    # Source code: preprocessing, notebooks
│   ├── notebooks/          # Jupyter Notebook EDA
│   └── preprocessing.py    # Pipeline tiền xử lý
├── tests/                  # Unit tests
├── docs/                   # Tài liệu markdown reports
│   ├── 01-project-overview.md
│   ├── 02-data-description.md
│   ├── 03-methodology.md
│   ├── 04-results.md
│   └── 05-limitations-future-work.md
├── app/                    # Ứng dụng Streamlit chính
│   ├── components/         # UI Components tái sử dụng
│   │   ├── sidebar.py      # Cascading filters, reset logic
│   │   ├── kpi.py          # 4 KPI cards + delta năm trước
│   │   └── tabs/           # 3 Tab components
│   ├── config/             # Cấu hình tập trung
│   │   ├── theme.py        # CSS, Plotly theme, SVG icons, color system
│   │   └── settings.py     # Paths constants
│   ├── data/               # Data loader
│   │   └── loader.py       # @st.cache_data load_data()
│   └── main.py             # Entry point: page config, tabs, state
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Tính năng chính

### Bộ lọc Cascading (Sidebar)
```
Year (2000–2019) → Region (5) → Sub-region (17) → Country (198) → Metric (7)
```
- **Reset một click** về mặc định: 2019, "Tất cả", metric đầu tiên
- Session state giữ nguyên khi chuyển tab

### 4 KPI Cards (Header)
| Chỉ số | Delta so sánh năm trước |
|--------|------------------------|
| Số quốc gia theo dõi | – |
| CO₂ trung bình (triệu tấn) | +X.X% so với 2018 |
| Tỷ trọng tái tạo trung bình (%) | +X.X% so với 2018 |
| GDP/người trung bình (USD) | +X.X% so với 2018 |

> Năm 2000 không hiển thị delta (không có năm trước)

### Tab 1: Bản đồ & Chiến lược (US1)
- **Choropleth Map**: 181 quốc gia, `alpha-3`, projection natural earth, hover 5 fields
- **Top 10 Bar Chart**: Ngang, gradient color, sort ascending (chỉ khi không chọn quốc gia)
- **Country Time Series**: Bar chart 2000–2019 của quốc gia chọn (thay thế Top 10)

### Tab 2: Chuỗi thời gian & Tương quan (US2)
- **Line Chart**: Xu hướng 2000–2019 theo region, markers, discrete colors
- **Scatter GDP vs CO₂**: Log-log scale, size=Population, color=region, hover=country

### Tab 3: Kiểm định dữ liệu thiếu (US2)
- **Bảng % Missing**: Tất cả biến, 1960–2019
- **Bar Chart**: Missing % theo biến, color scale gradient
- **Time Series Missing**: 3 biến chính theo năm

---

## User Stories

### User Story 1 – Hoạch định chiến lược
> *"Là Giám đốc hoạch định chiến lược năng lượng và khí hậu, tôi muốn tương tác với bản đồ thế giới (mặc định năm 2019), bộ lọc theo năm, khu vực và chỉ số chuyển dịch năng lượng để so sánh mức độ xanh hóa năng lượng và xác định quốc gia/khu vực trọng điểm."*

**Giải pháp**: Tab 1 – Choropleth map + cascading filters + Top 10 + Country drill-down

### User Story 2 – Kiểm định thống kê
> *"Là Chuyên viên phân tích dữ liệu kinh tế - năng lượng, tôi muốn quan sát phân phối, độ biến thiên, khoảng tin cậy, mối tương quan GDP-Population-CO2-Electricity và tỷ lệ missing data 1960–2019."*

**Giải pháp**: Tab 2 (Line + Scatter) + Tab 3 (Missing analysis 3 views)

---

## Công nghệ sử dụng

| Layer | Công nghệ | Phiên bản |
|-------|-----------|-----------|
| Frontend/Visualization | Streamlit, Plotly Express | 1.32+, 5.18+ |
| Data Processing | Pandas, NumPy | 2.1+, 1.24+ |
| Statistics | SciPy, Statsmodels | 1.11+, 0.14+ |
| Styling | CSS3 (Custom Properties), Google Fonts (Inter) | – |
| Icons | Inline SVG (không emoji) | – |
| Deployment | Localhost, Streamlit Cloud | – |

**Dependencies chính** (`requirements.txt`):
```text
streamlit>=1.32
plotly>=5.18
pandas>=2.1
numpy>=1.24
scipy>=1.11
statsmodels>=0.14
```

---

## Báo cáo và tài liệu

Tất cả báo cáo trong thư mục `docs/` (Markdown):

| File | Nội dung |
|------|----------|
| `01-project-overview.md` | Tổng quan, CLOs, user stories, architecture, deployment |
| `02-data-description.md` | Schema dữ liệu, missing patterns, derived variables, preprocessing |
| `03-methodology.md` | Color system (HSL), pre-attentive attributes, Gestalt, architecture, charts |
| `04-results.md` | UAT, manual QA, visual quality scores, performance |
| `05-limitations-future-work.md` | Hạn chế, bài học rút ra, roadmap phát triển |

---

> **Lưu ý**: Dữ liệu chỉ bao phủ đến năm 2019. Kết quả không phản ánh xu hướng 2020–2024. Xem `docs/05-limitations-future-work.md` để biết chi tiết hạn chế và roadmap.