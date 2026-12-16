"""Hệ thống thiết kế: bảng màu sáng và tối, theo lựa chọn Sáng/Tối trong app (không theo trình duyệt).

Nền xanh-đen (chế độ tối) gợi cảm giác dữ liệu, thay cho đen thuần. Xanh lục là năng lượng tái tạo,
hổ phách là phát thải và điểm cần chú ý. Hai màu này mang nghĩa, không dùng để trang trí.
"""

import streamlit as st

METRIC_LABELS = {
    "CO2": "Tổng phát thải CO2 (nghìn tấn)",
    "co2_per_capita": "Phát thải CO2 bình quân đầu người (tấn/người)",
    "renewable": "Tỷ trọng năng lượng tái tạo (%)",
    "no_renewable": "Tỷ trọng năng lượng hóa thạch (%)",
    "total_electricity": "Tổng sản lượng điện (TWh)",
    "electricity_per_capita_kwh": "Mức tiêu thụ điện (kWh/người)",
    "gdp_per_capita": "GDP bình quân đầu người (USD)",
}

PALETTES = {
    "dark": {
        "bg": "#1E2127",
        "surface": "#262A32",   # sidebar, ô nhập, tooltip
        "rule": "#3A404B",      # đường kẻ
        "text": "#FFFFFF",
        "muted": "#A3ABB8",
        "accent": "#34D399",
        "grid": "rgba(255, 255, 255, 0.08)",
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F0F2F6",
        "rule": "#D6DCE5",
        "text": "#31333F",
        "muted": "#5B6472",
        "accent": "#047857",
        "grid": "rgba(49, 51, 63, 0.10)",
    },
}

# Dãy màu phân nhóm khi không có ánh xạ riêng; đủ tương phản trên cả hai nền.
CATEGORICAL = ["#34D399", "#60A5FA", "#FBBF24", "#F472B6", "#A78BFA", "#22D3EE", "#94A3B8"]

SERIF = "'Source Serif 4', Georgia, serif"
SANS = "'Be Vietnam Pro', 'Segoe UI', sans-serif"

def current_theme() -> str:
    """Chế độ do người dùng chọn trong app (mặc định Sáng)."""
    return "dark" if st.session_state.get("app_theme") == "Tối" else "light"

def palette() -> dict:
    return PALETTES[current_theme()]

def ink() -> str:
    """Màu chữ cho trục, legend, số trên cột: trắng ở chế độ tối, đen ở chế độ sáng."""
    return "#FFFFFF" if current_theme() == "dark" else "#000000"

def value_font() -> dict:
    """Font cho nhãn số đặt trên/ngoài cột, dùng với textfont= trong update_traces."""
    return dict(color=ink(), size=12)

class _LazyColors:
    """Truy cập màu theo tên ngữ nghĩa, luôn lấy theo chế độ hiện tại."""

    _KEYS = {"primary": "accent", "ink_light": "text", "hairline": "rule", "muted": "muted"}

    def __getitem__(self, key):
        return palette()[self._KEYS[key]]

COLORS = _LazyColors()

def chart_height(desktop, *_args, **_kwargs):
    return desktop

def _css(p: dict, mode: str) -> str:
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@300;400;500;600&family=Source+Serif+4:wght@500;600&display=swap');

html {{ scroll-behavior: smooth; color-scheme: {mode}; }}

/* Nền và chữ chung */
.stApp {{ background: {p['bg']}; color: {p['text']}; font-family: {SANS}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stWidgetLabel"] p,
[data-testid="stMarkdownContainer"] p,
[data-testid="stRadio"] label p {{ color: {p['text']}; }}
[data-testid="stCaptionContainer"] p {{ color: {p['muted']} !important; font-size: 0.85rem; line-height: 1.65; }}

.block-container {{ max-width: 1280px; padding: 2.4rem 2.5rem 4rem; }}

/* Tiêu đề */
h1, h2, h3 {{ font-family: {SERIF}; color: {p['text']}; letter-spacing: -0.015em; }}
h1 {{ font-weight: 600; font-size: 2.6rem; line-height: 1.1; margin: 0.2rem 0 0.6rem; }}
h2 {{ font-weight: 500; font-size: 1.5rem; margin-top: 2.6rem; padding-top: 1rem; border-top: 1px solid {p['rule']}; }}
h3 {{ font-weight: 500; font-size: 1.15rem; margin-top: 1.6rem; }}

.masthead {{ border-bottom: 1px solid {p['rule']}; padding-bottom: 1.4rem; margin-bottom: 1.4rem; animation: fade-up .6s ease-out both; }}
.lede {{ color: {p['muted']}; font-size: 1.02rem; max-width: 720px; line-height: 1.65; margin: 0; }}
.kicker {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.14em; color: {p['muted']}; font-weight: 500; }}

/* Sidebar, ô chọn, nút */
[data-testid="stSidebar"] {{ background: {p['surface']}; border-right: 1px solid {p['rule']}; }}
[data-testid="stSidebar"] h3 {{ font-size: 1.1rem; margin-top: 0.4rem; }}

[data-baseweb="select"] > div,
[data-testid="stNumberInput"] input {{
    background: {p['surface']} !important; border: 1px solid {p['rule']} !important;
    border-radius: 10px !important; color: {p['text']} !important;
}}
[data-baseweb="popover"] [data-baseweb="menu"] {{ background: {p['surface']} !important; }}
[data-testid="stSlider"] [role="slider"] {{ background: {p['accent']} !important; }}

.stButton > button {{
    background: {p['surface']}; color: {p['text']}; border: 1px solid {p['rule']};
    border-radius: 10px; font-weight: 500; transition: border-color .2s ease, color .2s ease;
}}
.stButton > button:hover {{ border-color: {p['accent']}; color: {p['accent']}; }}


/* Modern Clean Segmented Control */

.st-key-section [data-testid="stSegmentedControl"] {{
    background: {p['surface']} !important;
    background-image: none !important;
    border: 1px solid {p['rule']} !important;
    border-radius: 14px !important;
    padding: 4px !important;
    box-shadow: none !important;
    overflow: hidden !important;
    gap: 4px !important;
}}

/* Xóa hiệu ứng nền mặc định */
.st-key-section [data-testid="stSegmentedControl"] *,
.st-key-section [data-testid="stSegmentedControl"] *::before,
.st-key-section [data-testid="stSegmentedControl"] *::after {{
    background-image: none !important;
    box-shadow: none !important;
}}

/* Tất cả các nút */
.st-key-section [data-testid="stBaseButton-segmented_control"],
.st-key-section [data-testid="stBaseButton-segmented_controlActive"] {{
    border: none !important;
    border-radius: 9px !important;
    min-height: 36px !important;
    font-weight: 500 !important;
    transition: background-color 0.2s ease,
                color 0.2s ease !important;
}}

/* Nút chưa chọn */
.st-key-section [data-testid="stBaseButton-segmented_control"] {{
    background: {p['surface']} !important;
    color: {"#E5E7EB" if mode == "dark" else p['muted']} !important;
}}

/* Chữ nút chưa chọn */
.st-key-section [data-testid="stBaseButton-segmented_control"] *,
.st-key-section [data-testid="stBaseButton-segmented_control"] span {{
    color: {"#E5E7EB" if mode == "dark" else p['muted']} !important;
    -webkit-text-fill-color:
        {"#E5E7EB" if mode == "dark" else p['muted']} !important;
}}

/* Hover */
.st-key-section [data-testid="stBaseButton-segmented_control"]:hover {{
    background: {p['rule']} !important;
    color: {p['text']} !important;
}}

/* Nút đang chọn */
.st-key-section [data-testid="stBaseButton-segmented_controlActive"] {{
    background: {"#047857" if mode == "dark" else "#047857"} !important;
    color: #FFFFFF !important;
}}

/* Chữ nút đang chọn luôn sáng */
.st-key-section [data-testid="stBaseButton-segmented_controlActive"] *,
.st-key-section [data-testid="stBaseButton-segmented_controlActive"] span {{
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}}

/* Focus */
.st-key-section [data-testid="stBaseButton-segmented_control"]:focus-visible,
.st-key-section [data-testid="stBaseButton-segmented_controlActive"]:focus-visible {{
    outline: 2px solid {p['accent']} !important;
    outline-offset: 2px !important;
}}
    
/* Thông báo dạng vạch nhấn bên trái */
[data-testid="stAlert"] {{
    background: transparent !important; border: none !important;
    border-left: 2px solid {p['accent']} !important; border-radius: 0 !important;
    padding: 0.2rem 0 0.2rem 1rem !important;
}}
[data-testid="stAlert"] svg {{ display: none; }}
[data-testid="stAlert"] p {{ color: {p['muted']} !important; font-size: 0.92rem; line-height: 1.65; }}

.note {{
    border-left: 2px solid {p['accent']}; padding: 0.2rem 0 0.2rem 1rem;
    color: {p['muted']}; font-size: 0.92rem; line-height: 1.65; margin: 0.4rem 0 1rem;
}}
.note p {{ color: {p['muted']}; margin: 0; }}

[data-testid="stDataFrame"] {{ border: 1px solid {p['rule']}; border-radius: 10px; }}
hr {{ border: none; border-top: 1px solid {p['rule']}; margin: 2.4rem 0; }}

/* Hiệu ứng */
[data-testid="stPlotlyChart"] {{ animation: fade-up .5s ease-out both; }}

@keyframes fade-up {{
    from {{ opacity: 0; transform: translateY(6px); }}
    to {{ opacity: 1; transform: none; }}
}}
@keyframes slide-in-right {{
    from {{ opacity: 0; transform: translateX(56px); }}
    to {{ opacity: 1; transform: none; }}
}}
@keyframes slide-in-left {{
    from {{ opacity: 0; transform: translateX(-56px); }}
    to {{ opacity: 1; transform: none; }}
}}
[class*="st-key-slide-next"] {{
    animation: slide-in-right .6s cubic-bezier(.22, 1, .36, 1) both; overflow-x: clip;
}}
[class*="st-key-slide-prev"] {{
    animation: slide-in-left .6s cubic-bezier(.22, 1, .36, 1) both; overflow-x: clip;
}}

@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation: none !important; transition: none !important; }}
}}

/* Màn hình hẹp */
@media (max-width: 768px) {{
    .block-container {{ padding: 1rem 1rem 3rem; }}
    h1 {{ font-size: 1.85rem; }}
    h2 {{ font-size: 1.3rem; margin-top: 2rem; }}
    .lede {{ font-size: 0.95rem; }}
    [data-testid="stSegmentedControl"] {{ overflow-x: auto; flex-wrap: nowrap; }}
    [data-testid="stSegmentedControl"] button {{ white-space: nowrap; font-size: 0.85rem; }}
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
        transition: background-color 0.5s ease, transform 0.5s ease;
        z-index: 9999;
    }}
    .back-to-top:hover {{
        background-color: rgba(160, 160, 160, 0.95);
        transform: translateY(-3px);
    }}
</style>
"""

def apply_theme():
    mode = current_theme()
    st.markdown(
        _css(PALETTES[mode], mode),
        unsafe_allow_html=True
    )
        
def note(text: str):
    st.markdown(f"<div class='note'>\n\n{text}\n\n</div>", unsafe_allow_html=True)

def show_chart(fig, scroll_zoom=False):
    """Biểu đồ co theo chiều ngang; thanh công cụ hiện khi rê chuột."""
    st.plotly_chart(
        fig,
        width="stretch",
        config={
            "displayModeBar": "hover",
            "displaylogo": False,
            "responsive": True,
            "scrollZoom": scroll_zoom,
        },
    )

def get_plotly_theme() -> dict:
    p = palette()
    c = ink()
    axis = dict(
        gridcolor=p["grid"],
        zerolinecolor=p["grid"],
        linecolor=p["rule"],
        automargin=True,
        tickfont=dict(color=c, size=12),
        title=dict(font=dict(color=c, size=12)),
    )
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=48, b=8),
        font=dict(family=SANS, color=c, size=12),
        colorway=CATEGORICAL,
        hoverlabel=dict(bgcolor=p["surface"], bordercolor=p["rule"], font=dict(family=SANS, color=c)),
        # Chú thích nằm ngang phía trên, bên trái: dùng được trên màn hình hẹp.
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(color=c, size=12),
            title=dict(font=dict(color=c)),
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=axis,
        yaxis=axis,
    )