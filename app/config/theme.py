import streamlit as st

# DANH MỤC CHỈ SỐ
METRIC_LABELS = {
    "CO2": "Tổng phát thải CO2 (triệu tấn)",
    "co2_per_capita": "Phát thải CO2 bình quân đầu người (tấn/người)",
    "renewable": "Tỷ trọng năng lượng tái tạo (%)",
    "no_renewable": "Tỷ trọng năng lượng hóa thạch (%)",
    "total_electricity": "Tổng sản lượng điện (TWh)",
    "electricity_per_capita_kwh": "Mức tiêu thụ điện (kWh/người)",
    "gdp_per_capita": "GDP bình quân đầu người (USD)",
}

# DẢI MÀU GRADIENT TỰ NHIÊN
CUSTOM_COLOR_SCALE = [
    [0.0, "#2ecc71"],   # Xanh lá
    [0.2, "#a3e4d7"],   # Xanh nhạt
    [0.4, "#f1c40f"],   # Vàng
    [0.6, "#f39c12"],   # Hơi cam
    [0.75, "#e67e22"],  # Cam
    [0.9, "#e74c3c"],   # Hơi đỏ
    [1.0, "#c0392b"],   # Đỏ đậm
]

COLORS = {
    "primary": "#1493dd",
    "ink_light": "#ffffff",
    "hairline": "rgba(255, 255, 255, 0.2)",
}

# Nền gradient 3-5 màu mờ ảo cho toàn trang
APP_BACKGROUND = """
    radial-gradient(circle at 15% 20%, rgba(20, 147, 221, 0.35) 0%, transparent 45%),
    radial-gradient(circle at 85% 15%, rgba(46, 204, 113, 0.30) 0%, transparent 45%),
    radial-gradient(circle at 75% 85%, rgba(241, 196, 15, 0.25) 0%, transparent 45%),
    radial-gradient(circle at 25% 80%, rgba(231, 76, 60, 0.25) 0%, transparent 45%),
    linear-gradient(135deg, #0e1117 0%, #1a1f2e 50%, #0e1117 100%)
"""

# Gradient tối dùng chung cho control (ô chọn, nút)
DARK_GRADIENT = "linear-gradient(135deg, #1a1f2e 0%, #0e1117 100%)"

_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');

    :root {{
        --primary: {COLORS['primary']};
        --ink: {COLORS['ink_light']};
        --hairline: {COLORS['hairline']};
        --dark-gradient: {DARK_GRADIENT};
    }}

    /* Giao diện chung: font Inter + nền gradient mờ */
    .stApp {{
        font-family: "Inter", sans-serif;
        background: {APP_BACKGROUND};
        background-attachment: fixed !important;
    }}

    /* Trong suốt để gradient hiển thị xuyên qua */
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stToolbar"] button {{
        background-color: transparent !important;
    }}

    /* Buộc chữ trắng cho toàn bộ nội dung (kể cả chế độ sáng) */
    [data-testid="stAppViewContainer"] * {{ color: var(--ink) !important; }}

    /* Ô chọn/điều khiển: nền gradient tối */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stSelectbox"] [data-baseweb="select"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {{
        background: var(--dark-gradient) !important;
        color: var(--ink) !important;
    }}
    [data-testid="stSelectbox"] [data-baseweb="popover"],
    [data-testid="stSelectbox"] [data-baseweb="menu"] {{
        background-color: #1a1f2e !important;
        color: var(--ink) !important;
    }}

    /* Control panel (sidebar) nền gradient mờ, trong suốt */
    [data-testid="stSidebar"] {{
        background:
            linear-gradient(135deg, rgba(20, 147, 221, 0.15) 0%, rgba(14, 17, 23, 0.35) 60%),
            radial-gradient(circle at 20% 10%, rgba(46, 204, 113, 0.12) 0%, transparent 50%) !important;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-right: 1px solid var(--hairline) !important;
    }}
    [data-testid="stSidebar"] button {{
        background: var(--dark-gradient) !important;
        color: var(--ink) !important;
        border: 1px solid var(--hairline) !important;
    }}
    [data-testid="stSidebar"] button:hover {{
        background: linear-gradient(135deg, var(--primary) 0%, #0e1117 100%) !important;
    }}

    /* Thanh tiêu đề (chứa nút deploy) */
    header[data-testid="stHeader"] {{
        border-bottom: 1px solid var(--hairline) !important;
    }}

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 12px;
        border-bottom: 2px solid var(--hairline) !important;
    }}
    .stTabs [data-baseweb="tab"] {{
        padding: 10px 28px;
        font-weight: 600;
        background: transparent;
        border: none;
        color: #a0aec0;
        font-size: 15px;
        transition: all 0.3s ease;
    }}
    .stTabs [data-baseweb="tab"]:hover {{ color: var(--primary) !important; }}
    .stTabs [aria-selected="true"] {{
        color: var(--ink) !important;
        background-color: var(--primary) !important;
        border-radius: 16px 16px 0 0;
    }}

    /* KPI Card - nền gradient + viền phát sáng mờ */
    [data-testid="stMetric"] {{
        background: linear-gradient(135deg, rgba(20,147,221,0.18) 0%, rgba(46,204,113,0.14) 50%, rgba(241,196,15,0.12) 100%) !important;
        border: 2px solid var(--hairline) !important;
        border-radius: 16px;
        padding: 16px 20px;
        box-shadow: 0 0 18px rgba(20,147,221,0.45), 0 0 30px rgba(46,204,113,0.25);
        transition: box-shadow 0.3s ease, transform 0.3s ease;
    }}
    [data-testid="stMetric"]:hover {{
        box-shadow: 0 0 26px rgba(20,147,221,0.65), 0 0 42px rgba(46,204,113,0.35);
        transform: translateY(-2px);
    }}

    /* Khung bảng dữ liệu */
    [data-testid="stDataFrame"] {{
        background-color: rgba(255, 255, 255, 0.02) !important;
        border: 1px solid var(--hairline) !important;
        border-radius: 12px;
    }}

    /* Cuộn mượt + nút về đầu trang */
    html, body, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {{ scroll-behavior: smooth !important; }}
    .back-to-top {{
        position: fixed;
        bottom: 24px;
        right: 24px;
        width: 48px;
        height: 48px;
        border-radius: 50%;
        background-color: rgba(128, 128, 128, 0.85);
        color: var(--ink);
        border: none;
        font-size: 22px;
        line-height: 48px;
        text-align: center;
        text-decoration: none;
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
        transition: background-color 0.3s ease, transform 0.3s ease;
        z-index: 9999;
    }}
    .back-to-top:hover {{
        background-color: rgba(160, 160, 160, 0.95);
        transform: translateY(-3px);
    }}
</style>
"""


def apply_theme():
    st.markdown(_CSS, unsafe_allow_html=True)


def get_plotly_theme():
    # Chữ sáng màu cho mọi nhãn/chú thích biểu đồ, không bị ẩn ở chế độ tối
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=35, b=20),
        font=dict(family="Inter, sans-serif", color=COLORS["ink_light"]),
        legend=dict(
            font=dict(color="#e2e8f0", size=12),
            title=dict(font=dict(color=COLORS["ink_light"], size=13)),
        ),
        xaxis=dict(
            tickfont=dict(color="#cbd5e1"),
            title=dict(font=dict(color=COLORS["ink_light"])),
        ),
        yaxis=dict(
            tickfont=dict(color="#cbd5e1"),
            title=dict(font=dict(color=COLORS["ink_light"])),
        ),
    )