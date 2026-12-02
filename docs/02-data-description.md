# **Mô tả dữ liệu: Energy Dataset (1960–2019)**

## **1. Nguồn dữ liệu gốc**

| Thuộc tính | Giá trị |
|------------|---------|
| **File gốc** | `data/raw-data/energy.csv` |
| **Quy mô** | 9.340 dòng × 12 cột |
| **Quốc gia/Vùng** | 198 |
| **Khu vực (Region)** | 5 |
| **Tiểu khu vực (Sub-region)** | 17 |
| **Phạm vi thời gian** | 1960–2019 (60 năm) |

## **2. Schema dữ liệu gốc**

| Cột | Kiểu | Mô tả |
|-----|------|-------|
| `Unnamed: 0` | int | Index thừa (cần loại bỏ) |
| `name` | string | Tên quốc gia/vùng lãnh thổ |
| `alpha-3` | string | Mã ISO 3 ký tự (dùng cho choropleth map) |
| `region` | string | Khu vực lớn (5 giá trị) |
| `sub-region` | string | Tiểu khu vực (17 giá trị) |
| `year` | int | Năm (1960–2019) |
| `CO2` | float | Tổng phát thải CO2 (triệu tấn) |
| `total_electricity` | float | Tổng sản lượng điện (TWh) |
| `renewable` | float | Tỷ trọng năng lượng tái tạo (%) |
| `no_renewable` | float | Tỷ trọng năng lượng hóa thạch (%) |
| `GDP` | float | Tổng GDP (USD) |
| `Population` | float | Dân số |

## **3. Đặc điểm và vấn đề dữ liệu**

### **3.1. Dữ liệu khuyết thiếu**

- **Giai đoạn 1960–1999**: Các biến `total_electricity`, `renewable`, `no_renewable` **thiếu 100%**
- **Giai đoạn 2000–2019**: Độ phủ dữ liệu ~92,09% số dòng đủ cả 6 cột số
- **Năm 2019**: 181 quốc gia, 93,92% đủ cả 6 cột số (mặc định cho Dashboard)

### **3.2. Cột index thừa**

- `Unnamed: 0` là cột index được xuất ra khi save CSV, cần `drop()`

### **3.3. Biến dẫn xuất**

Được tạo trong pipeline tiền xử lý (`src/preprocessing.py`):

| Biến | Công thức | Đơn vị | Mô tả |
|------|-----------|--------|-------|
| `CO2_per_capita` | `CO2 * 1e6 / Population` | tấn/người | Phát thải CO2 bình quân đầu người |
| `GDP_per_capita` | `GDP / Population` | USD/người | GDP bình quân đầu người |
| `electricity_per_capita_kwh` | `total_electricity * 1e9 / Population` | kWh/người | Mức tiêu thụ điện bình quân |
| `renewable_category` | Phân nhóm theo ngưỡng % | ordinal | Mức độ tái tạo (Thấp/Trung bình/Cao/Rất cao) |

## **4. Phân chia dữ liệu theo mục đích**

| Tập dữ liệu | File | Số dòng | Mục đích |
|-------------|------|---------|----------|
| **Toàn dải (1960–2019)** | `energy-full-1960-2019.csv` | 9.340 | EDA tổng thể, phân tích missing values, trực quan hóa độ tin cậy |
| **Trọng tâm (2000–2019)** | `energy-dashboard-2000-2019.csv` | 3.906 | Dashboard, biểu đồ chuỗi thời gian, phân tích chuyên sâu, bản đồ năm 2019 |

## **5. Thống kê tóm tắt (Năm 2019 – 181 quốc gia)**

| Chỉ số | Trung bình | Trung vị | Min | Max |
|--------|------------|----------|-----|-----|
| CO2 (triệu tấn) | ~128.4 | ~12.3 | 0.01 | ~10.000 |
| Renewable (%) | ~24.7% | ~18.5% | 0% | ~99% |
| GDP/người (USD) | ~15.240 | ~8.500 | ~200 | ~120.000 |
| CO2/người (tấn) | ~4.2 | ~2.1 | ~0.02 | ~40 |

## **6. Pipeline tiền xử lý** (`src/preprocessing.py`)

```python
def preprocess_energy_data(raw_path: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    # 1. Load raw
    df = pd.read_csv(raw_path)
    
    # 2. Drop cột index thừa
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])
    
    # 3. Kiểm tra mã alpha-3 (ISO 3166-1 alpha-3)
    # 4. Xử lý trùng lặp renewable/no_renewable (tổng = 100%)
    # 5. Tạo biến dẫn xuất
    df["CO2_per_capita"] = df["CO2"] * 1_000_000 / df["Population"]
    df["GDP_per_capita"] = df["GDP"] / df["Population"]
    df["electricity_per_capita_kwh"] = df["total_electricity"] * 1_000_000_000 / df["Population"]
    
    # 6. Phân chia dataset
    df_full = df.copy()                                    # 1960-2019
    df_dash = df[df["year"] >= 2000].copy()                # 2000-2019
    
    # 7. Lưu cleaned data
    df_dash.to_csv("data/cleaned-data/energy-dashboard-2000-2019.csv", index=False)
    df_full.to_csv("data/cleaned-data/energy-full-1960-2019.csv", index=False)
    
    return df_dash, df_full
```

## **7. Lưu ý khi sử dụng dữ liệu**

1. Không dùng dữ liệu 1960–1999 cho biến `total_electricity`, `renewable`, `no_renewable` vì dữ liệu hoàn toàn bị thiếu.
2. Phân tích chuỗi thời gian chỉ đáng tin cậy từ 2000 trở đi vì dữ liệu có độ phủ >90%.
3. Mã `alpha-3` cần chuẩn ISO để bản đồ Choropleth hiển thị đúng.
4. Khi so sánh quốc gia, cân nhắc dân số/GDP per capita thay vì giá trị tuyệt đối.
