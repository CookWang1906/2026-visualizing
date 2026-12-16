"""Bảng màu theo chế độ.

- Standard: HSL tự thiết kế cho năm khu vực.
- Ba chế độ người mù màu: bộ Okabe–Ito (đã kiểm chứng cho nhiều dạng mù màu), quy đổi sang HSL.
- Thang xám: mô phỏng khi in đen trắng, năm khu vực chỉ khác nhau về độ sáng.

Mọi chế độ đều mã hóa khu vực thêm bằng kiểu nét và ký hiệu điểm (mã hóa dư thừa),
nên người xem không cần phân biệt màu vẫn đọc được biểu đồ.
Lưu ý: luôn dùng ánh xạ theo TÊN khu vực (color_discrete_map), không dùng danh sách màu
theo thứ tự xuất hiện, vì thứ tự đó thay đổi theo bộ lọc và làm sai màu giữa các biểu đồ.
"""

import colorsys
from functools import lru_cache

import streamlit as st

GRAYSCALE_MODE = "Thang xám (in đen trắng)"
COLOR_MODES = [
    "Standard",
    "Colorblind-Safe Universal",
    "Deuteranopia/Protanopia Safe",
    "Tritanopia Safe",
    GRAYSCALE_MODE,
]
REGIONS = ["Africa", "Americas", "Asia", "Europe", "Oceania"]

OKABE = {
    "orange": "#E69F00",
    "sky": "#56B4E9",
    "green": "#009E73",
    "yellow": "#F0E442",
    "blue": "#0072B2",
    "vermillion": "#D55E00",
    "purple": "#CC79A7",
    "gray": "#8A9199",
}

_STANDARD_HSL = {
    "Africa": "hsl(200, 70%, 50%)",
    "Asia": "hsl(120, 60%, 45%)",
    "Europe": "hsl(280, 60%, 55%)",
    "Americas": "hsl(30, 80%, 55%)",
    "Oceania": "hsl(60, 70%, 50%)",
}

_OKABE_MAPS = {
    "Colorblind-Safe Universal": {
        "Africa": OKABE["orange"],
        "Americas": OKABE["vermillion"],
        "Asia": OKABE["sky"],
        "Europe": OKABE["green"],
        "Oceania": OKABE["purple"],
    },
    "Deuteranopia/Protanopia Safe": {
        "Africa": OKABE["blue"],
        "Americas": OKABE["yellow"],
        "Asia": OKABE["orange"],
        "Europe": OKABE["sky"],
        "Oceania": OKABE["gray"],
    },
    "Tritanopia Safe": {
        "Africa": OKABE["vermillion"],
        "Americas": OKABE["orange"],
        "Asia": OKABE["purple"],
        "Europe": OKABE["green"],
        "Oceania": OKABE["gray"],
    },
}

# Độ sáng HSL tăng dần để năm khu vực tách biệt khi in đen trắng.
_GRAY_LIGHTNESS = {"Africa": 34, "Americas": 50, "Asia": 66, "Europe": 80, "Oceania": 94}


def _hex_to_hsl(hex_color: str) -> str:
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return f"hsl({h * 360:.0f}, {s * 100:.0f}%, {l * 100:.0f}%)"


def _hsl_to_hex(hsl: str) -> str:
    inside = hsl[hsl.index("(") + 1: hsl.index(")")]
    h_deg, s_pct, l_pct = (float(part.strip(" %")) for part in inside.split(","))
    r, g, b = colorsys.hls_to_rgb(h_deg / 360, l_pct / 100, s_pct / 100)
    return f"#{round(r * 255):02x}{round(g * 255):02x}{round(b * 255):02x}"


REGION_COLORS_HSL = {"Standard": _STANDARD_HSL}
for _mode, _mapping in _OKABE_MAPS.items():
    REGION_COLORS_HSL[_mode] = {region: _hex_to_hsl(hx) for region, hx in _mapping.items()}
REGION_COLORS_HSL[GRAYSCALE_MODE] = {
    region: f"hsl(0, 0%, {lightness}%)" for region, lightness in _GRAY_LIGHTNESS.items()
}

_SCALES = {
    "renewable": {
        "Standard": "Viridis",
        "Colorblind-Safe Universal": "Viridis",
        "Deuteranopia/Protanopia Safe": "Viridis",
        "Tritanopia Safe": "Plasma",
        GRAYSCALE_MODE: "Greys",
    },
    "CO2": {
        "Standard": "Reds",
        "Colorblind-Safe Universal": "Reds",
        "Deuteranopia/Protanopia Safe": "Oranges",
        "Tritanopia Safe": "Plasma",
        GRAYSCALE_MODE: "Greys",
    },
    "default": {
        "Standard": "Cividis",
        "Colorblind-Safe Universal": "Cividis",
        "Deuteranopia/Protanopia Safe": "Cividis",
        "Tritanopia Safe": "Cividis",
        GRAYSCALE_MODE: "Greys",
    },
}

_REGION_DASH = {"Africa": "solid", "Americas": "longdash", "Asia": "dot", "Europe": "dash", "Oceania": "dashdot"}
_REGION_MARKER = {
    "Africa": "circle",
    "Americas": "triangle-up",
    "Asia": "square",
    "Europe": "diamond",
    "Oceania": "triangle-down",
}


def get_color_mode() -> str:
    st.session_state.setdefault("color_mode", "Standard")
    return st.session_state["color_mode"]


def _resolve_mode(mode):
    if mode is None:
        mode = get_color_mode()
    return mode if mode in REGION_COLORS_HSL else "Standard"


@lru_cache(maxsize=None)
def _hex_palette(mode: str) -> dict:
    return {region: _hsl_to_hex(hsl) for region, hsl in REGION_COLORS_HSL[mode].items()}


def get_region_hex_colors(mode=None) -> dict:
    """{khu vực: mã hex} cho chế độ đang chọn. Dùng với color_discrete_map."""
    return dict(_hex_palette(_resolve_mode(mode)))


def get_region_hsl_colors(mode=None) -> dict:
    return dict(REGION_COLORS_HSL[_resolve_mode(mode)])


def get_metric_family(metric_key) -> str:
    if metric_key == "renewable":
        return "renewable"
    if metric_key in {"CO2", "no_renewable"}:
        return "CO2"
    return "default"


def get_continuous_scale(metric_family: str, mode=None) -> str:
    scales = _SCALES.get(metric_family, _SCALES["default"])
    return scales.get(_resolve_mode(mode), "Cividis")


def get_region_dash(mode=None) -> dict:
    return dict(_REGION_DASH)


def get_region_marker(mode=None) -> dict:
    return dict(_REGION_MARKER)
