from pathlib import Path

# File này nằm ở app/config/settings.py. Ứng dụng có thể nằm ở gốc dự án hoặc trong app/data,
# nên thử lần lượt các vị trí và lấy vị trí đầu tiên tồn tại.
_HERE = Path(__file__).resolve()
_CANDIDATES = [
    _HERE.parents[2] / "data" / "cleaned-data",   # gốc dự án/data/cleaned-data (đúng với preprocessing.py)
    _HERE.parents[1] / "data" / "cleaned-data",   # app/data/cleaned-data
]

CLEANED_DIR = next((path for path in _CANDIDATES if path.is_dir()), _CANDIDATES[0])

DASH_PATH = str(CLEANED_DIR / "energy-dashboard-2000-2019.csv")
FULL_PATH = str(CLEANED_DIR / "energy-full-1960-2019.csv")
