# Mô tả dữ liệu: Energy Dataset (1960–2019)

## 1. Nguồn dữ liệu và quy mô

| Thuộc tính | Giá trị |
|---|---|
| **File dữ liệu gốc** | `data/raw-data/energy.csv` |
| **Quy mô được ghi nhận** | 9.340 dòng × 12 cột |
| **Quốc gia/vùng lãnh thổ** | 198 |
| **Khu vực (Region)** | 5 |
| **Tiểu khu vực (Sub-region)** | 17 |
| **Phạm vi thời gian** | 1960–2019 (60 năm) |

## 2. Schema dữ liệu gốc

| Cột | Kiểu dữ liệu dự kiến | Mô tả |
|---|---|---|
| `Unnamed: 0` | Integer | Cột index thừa có thể xuất hiện khi lưu CSV; loại bỏ trong tiền xử lý |
| `name` | String | Tên quốc gia/vùng lãnh thổ |
| `alpha-3` | String | Mã quốc gia ISO 3166-1 alpha-3, dùng cho bản đồ |
| `region` | String | Khu vực lớn (5 nhóm) |
| `sub-region` | String | Tiểu khu vực (17 nhóm) |
| `year` | Integer | Năm quan sát (1960–2019) |
| `CO2` | Float | Tổng phát thải CO₂, đơn vị nghìn tấn theo mô tả dữ liệu |
| `total_electricity` | Float | Tổng sản lượng điện, TWh theo mô tả dữ liệu |
| `renewable` | Float | Tỷ trọng năng lượng tái tạo (%) |
| `no_renewable` | Float | Tỷ trọng năng lượng không tái tạo (%) |
| `GDP` | Float | Tổng GDP |
| `Population` | Float | Dân số |

### 2.1. Phân loại kiểu dữ liệu

| Nhóm | Ví dụ | Cách sử dụng trực quan |
|---|---|---|
| Định danh (Nominal) | `name`, `alpha-3`, `region`, `sub-region` | Nhãn, bộ lọc, nhóm và màu rời rạc |
| Thứ tự (Ordinal) | Nhóm mức thấp/trung bình/cao nếu được tạo trong bước phân tích | Thứ tự logic hoặc thang màu tuần tự; không phải cột gốc bắt buộc |
| Tỷ lệ (Ratio) | CO₂, GDP, Population, electricity và các biến dẫn xuất | Bar, scatter, histogram, boxplot; có thể dùng log scale khi phù hợp |
| Thời gian (Time) | `year` | Line chart và phân tích missing theo năm |
| Không gian (Spatial) | `alpha-3`, quốc gia, region/sub-region | Choropleth và phân tích theo khu vực |

## 3. Đặc điểm và vấn đề dữ liệu

### 3.1. Dữ liệu khuyết thiếu

- Trong giai đoạn **1960–1999**, các biến `total_electricity`, `renewable` và `no_renewable` được ghi nhận thiếu 100%.
- Trong giai đoạn **2000–2019**, độ phủ dữ liệu được mô tả khoảng 92,09% số dòng có đủ sáu cột số được theo dõi.
- Năm **2019**, dashboard có 181 quốc gia; tỷ lệ dòng đủ sáu cột số được ghi nhận khoảng 93,92%.
- Không tự động điền mean/median vào các giá trị thiếu trong dữ liệu dùng cho các biểu đồ mô tả. Missingness được giữ lại để người dùng có thể đánh giá độ phủ dữ liệu.

### 3.2. Cột index thừa

`Unnamed: 0` là cột index phát sinh khi xuất CSV. Pipeline loại bỏ cột này nếu tồn tại trước khi thực hiện các bước phân tích tiếp theo.

### 3.3. Các biến dẫn xuất

Các biến dẫn xuất được tạo trong `src/preprocessing.py`. Tên biến dưới đây theo quy ước snake_case được dùng trong ứng dụng.

| Biến | Công thức/định nghĩa | Đơn vị và lưu ý |
|---|---|---|
| `co2_per_capita` | `_safe_ratio(CO2 * 1e3, Population)` | Tấn CO₂/người, với điều kiện `CO2` được lưu bằng nghìn tấn và `Population` bằng người |
| `gdp_per_capita` | `_safe_ratio(GDP, Population)` | USD/người nếu GDP là USD và Population là người |
| `electricity_per_capita_kwh` | `_safe_ratio(total_electricity * 1e9, Population)` | kWh/người nếu `total_electricity` là TWh |

**Công thức CO₂ bình quân đầu người đã được xác nhận từ mã nguồn hiện tại** (`src/preprocessing.py`):

```python
data["co2_per_capita"] = _safe_ratio(
    data["CO2"] * 1e3,
    data["Population"],
)
```

Hệ số `1e3` chuyển CO₂ từ nghìn tấn sang tấn trước khi chia cho dân số tính theo người. Vì vậy, đơn vị kết quả là **tấn CO₂/người**. Hàm `_safe_ratio()` chỉ thực hiện phép chia khi tử số và mẫu số là số hữu hạn, mẫu số khác 0; kết quả không hữu hạn được chuyển thành `NaN`. Do đó, mẫu số bằng 0, thiếu hoặc không hợp lệ không tạo ra giá trị vô cực trong biến dẫn xuất.

## 4. Phân chia dữ liệu theo mục đích

| Tập dữ liệu | File | Số dòng được ghi nhận | Mục đích |
|---|---|---:|---|
| Toàn dải 1960–2019 | `data/cleaned-data/energy-full-1960-2019.csv` | 9.340 | EDA tổng thể, phân tích missing values và độ tin cậy dữ liệu |
| Dashboard 2000–2019 | `data/cleaned-data/energy-dashboard-2000-2019.csv` | 3.906 | Dashboard, chuỗi thời gian, so sánh và bản đồ năm 2019 |

## 5. Thống kê tóm tắt (năm 2019 – 181 quốc gia)

Các thống kê dưới đây được tính từ tập dữ liệu dashboard năm 2019 (energy-dashboard-2000-2019.csv). Số lượng quan sát hợp lệ có thể khác nhau giữa các biến do dữ liệu thiếu.

| Chỉ số | Trung bình | Trung vị | Min | Max |
|---|---:|---:|---:|---:|
| CO₂ (nghìn tấn) | 187114.25 | 16520 | 60.00 | 10707219.73 |
| Renewable (%) | 40.76 | 35.01 | 0 | 100 |
| GDP/người (USD) | 14494.52 | 6179.85 | 261.25 | 114685.17 |
| CO₂/người (tấn) | 4.183 | 2.896 | 0.037 | 32.474 |

## 6. Pipeline tiền xử lý

Pipeline được triển khai trong `src/preprocessing.py` qua các hàm `load_raw_data()`, `clean_data()`, `save_cleaned_data()` và `preprocess_data()`.

Các bước thực tế trong mã nguồn:

1. Tìm file `data/raw-data/energy.csv` (hoặc dùng đường dẫn được truyền vào hàm). Đọc CSV bằng UTF-8; nếu lỗi giải mã UTF-8 thì thử lại bằng Latin-1.
2. Kiểm tra sự hiện diện của các cột bắt buộc (`name`, `alpha-3`, `region`, `sub-region`, `year` và sáu cột số). Đây là kiểm tra schema/cột; hàm hiện tại **chưa xác minh từng giá trị `alpha-3` có đúng chuẩn ISO hay không**.
3. Loại bỏ `Unnamed: 0` nếu cột này tồn tại.
4. Loại khoảng trắng ở đầu/cuối của các giá trị chuỗi.
5. Chuyển `year` sang số, báo lỗi nếu có giá trị thiếu hoặc không phải số nguyên, sau đó ép kiểu `int64`. Sáu cột định lượng được chuyển bằng `pd.to_numeric(errors="coerce")` sang `float64`; giá trị không chuyển đổi được trở thành `NaN`.
6. Tạo ba biến dẫn xuất bằng `_safe_ratio()`:

```python
data["co2_per_capita"] = _safe_ratio(data["CO2"] * 1e3, data["Population"])
data["gdp_per_capita"] = _safe_ratio(data["GDP"], data["Population"])

electricity_kwh = data["total_electricity"] * 1e9
data["electricity_per_capita_kwh"] = _safe_ratio(
    electricity_kwh, data["Population"]
)
```

7. Lưu toàn bộ DataFrame đã làm sạch vào `energy-full-1960-2019.csv`. Tạo tập dashboard bằng cách lọc `year` trong khoảng 2000–2019 (bao gồm hai đầu mút), rồi lưu thành `energy-dashboard-2000-2019.csv`.

**Phạm vi kiểm tra cần mô tả chính xác:** mã nguồn hiện tại kiểm tra các cột bắt buộc và kiểu/giá trị của `year`; nó không có bước kiểm tra mã ISO alpha-3, không kiểm tra quan hệ tổng `renewable + no_renewable`, và không loại bản ghi trùng lặp. Các bước này không nên được ghi là đã thực hiện trong pipeline nếu chưa có mã ở module khác chứng minh.

Pipeline không điền giá trị thiếu. Với sáu cột định lượng, dữ liệu không chuyển đổi được được giữ dưới dạng `NaN`; các phép chia trong biến dẫn xuất trả về `NaN` khi tử/mẫu không hữu hạn hoặc mẫu số bằng 0.

## 7. Lưu ý khi phân tích

1. Không diễn giải các biến `total_electricity`, `renewable` và `no_renewable` trong giai đoạn 1960–1999 vì chúng thiếu toàn bộ theo mô tả dữ liệu.
2. Phân tích xu hướng các biến năng lượng này tập trung vào giai đoạn 2000–2019.
3. Bản đồ cần mã `alpha-3` hợp lệ và được Plotly hỗ trợ. `preprocessing.py` hiện tại chỉ kiểm tra cột `alpha-3` có tồn tại; việc xác thực từng mã cần được thực hiện riêng nếu muốn bảo đảm toàn bộ mã đều hợp lệ.
4. Khi so sánh quy mô giữa các quốc gia có dân số rất khác nhau, cần cân nhắc dùng chỉ số bình quân đầu người song song với giá trị tuyệt đối.
5. `prediction_interval_95` trong `src/statistics.py` là hàm tính khoảng dự báo cho một quan sát mới; theo phạm vi hiện tại, hàm này chưa được sử dụng để tạo dự báo trong giao diện ứng dụng. Không diễn giải nó như một mô hình forecast.
6. KPI trung bình là trung bình giản đơn theo các quan sát trong tập đang lọc, không phải tổng thể có trọng số dân số.

## 8. Chất lượng dữ liệu và trách nhiệm khi diễn giải

- Loại bỏ cột index thừa và chuẩn hóa dữ liệu trước khi phân tích.
- Không tự động điền khuyết dữ liệu cho các biểu đồ mô tả missingness.
- `_safe_ratio()` kiểm soát phép chia trong các biến dẫn xuất: chỉ chia với tử/mẫu hữu hạn và mẫu số khác 0; kết quả không hữu hạn được chuyển thành `NaN`.
- Ghi rõ phạm vi năm, đơn vị, bộ lọc và số quan sát khi diễn giải kết quả.
- Không so sánh trực tiếp các thống kê có độ phủ dữ liệu rất khác nhau mà không nêu hạn chế.
- Tương quan GDP – CO₂ chỉ mô tả mức độ đồng biến trong dữ liệu; không chứng minh quan hệ nhân quả.
