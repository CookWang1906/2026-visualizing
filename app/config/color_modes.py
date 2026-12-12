"""HSL-based color modes for colorblind accessibility."""

import colorsys
import streamlit as st

COLOR_MODES = ["Standard", "Colorblind-Safe Universal", "Deuteranopia/Protanopia Safe", "Tritanopia Safe"]

OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]

REGION_COLORS = {
    "Standard": {"Africa": "hsl(200, 70%, 50%)", "Asia": "hsl(120, 60%, 45%)", "Europe": "hsl(280, 60%, 55%)", "Americas": "hsl(30, 80%, 55%)", "Oceania": "hsl(60, 70%, 50%)"},
    "Colorblind-Safe Universal": {"Africa": "hsl(30, 90%, 55%)", "Asia": "hsl(210, 90%, 55%)", "Europe": "hsl(120, 70%, 40%)", "Americas": "hsl(270, 70%, 60%)", "Oceania": "hsl(0, 0%, 40%)"},
    "Deuteranopia/Protanopia Safe": {"Africa": "hsl(210, 90%, 55%)", "Asia": "hsl(30, 90%, 55%)", "Europe": "hsl(270, 70%, 60%)", "Americas": "hsl(60, 80%, 50%)", "Oceania": "hsl(0, 0%, 30%)"},
    "Tritanopia Safe": {"Africa": "hsl(0, 80%, 55%)", "Asia": "hsl(120, 70%, 40%)", "Europe": "hsl(240, 80%, 55%)", "Americas": "hsl(60, 80%, 50%)", "Oceania": "hsl(0, 0%, 30%)"},
}

# ---- Continuous color scales per metric family and mode ----

# Sequential scales (low-to-high): Cividis/Greys/Blues for neutral metrics
# Each mode uses a distinct continuous scale so Tab 1 map color changes per mode.
SEQUENTIAL_SCALES = {
    "renewable": {
        "Standard": "Viridis",
        "Colorblind-Safe Universal": "Viridis",
        "Deuteranopia/Protanopia Safe": "Viridis",
        "Tritanopia Safe": "Plasma",
    },
    "CO2": {
        "Standard": "Reds",
        "Colorblind-Safe Universal": "Reds",
        "Deuteranopia/Protanopia Safe": "Oranges",
        "Tritanopia Safe": "Plasma",
    },
    "default": {
        "Standard": "Cividis",
        "Colorblind-Safe Universal": "Cividis",
        "Deuteranopia/Protanopia Safe": "Cividis",
        "Tritanopia Safe": "Cividis",
    },
}

OKABE_ITO_HEX = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]

# Per-mode line dash patterns for redundancy in line charts
REGION_LINE_DASH = {
    "Standard": {"Africa": "solid", "Asia": "solid", "Europe": "solid", "Americas": "solid", "Oceania": "solid"},
    "Colorblind-Safe Universal": {"Africa": "solid", "Asia": "dot", "Europe": "dash", "Americas": "longdash", "Oceania": "dashdot"},
    "Deuteranopia/Protanopia Safe": {"Africa": "solid", "Asia": "solid", "Europe": "dot", "Americas": "dash", "Oceania": "longdash"},
    "Tritanopia Safe": {"Africa": "dot", "Asia": "dash", "Europe": "longdash", "Americas": "dashdot", "Oceania": "solid"},
}

# Per-mode marker symbols for redundancy in line/scatter charts
# Using valid Plotly symbol names only: circle, square, diamond, triangle-up, triangle-down
REGION_MARKER = {
    "Standard": {"Africa": "circle", "Asia": "square", "Europe": "diamond", "Americas": "triangle-up", "Oceania": "triangle-down"},
    "Colorblind-Safe Universal": {"Africa": "circle", "Asia": "square", "Europe": "diamond", "Americas": "triangle-up", "Oceania": "triangle-down"},
    "Deuteranopia/Protanopia Safe": {"Africa": "circle", "Asia": "square", "Europe": "diamond", "Americas": "triangle-up", "Oceania": "triangle-down"},
    "Tritanopia Safe": {"Africa": "circle", "Asia": "square", "Europe": "diamond", "Americas": "triangle-up", "Oceania": "triangle-down"},
}


def get_color_mode():
    """Return the current color mode from session state."""
    st.session_state.setdefault("color_mode", "Standard")
    return st.session_state["color_mode"]


def st_session_state_color_mode():
    st.session_state.setdefault("color_mode", "Standard")
    return st.session_state["color_mode"]


def color_for_region(region, mode=None):
    """Return the HSL color for a region under the given mode."""
    if mode is None:
        mode = st.session_state.get("color_mode", "Standard")
    return REGION_COLORS.get(mode, REGION_COLORS["Standard"]).get(region, "hsl(0, 0%, 50%)")


def get_continuous_scale(metric_family: str, mode: str | None = None) -> str:
    """Return a Plotly continuous color scale name for the given metric family and mode."""
    if mode is None:
        mode = get_color_mode()
    family_map = {
        "renewable": SEQUENTIAL_SCALES["renewable"],
        "CO2": SEQUENTIAL_SCALES["CO2"],
    }
    scales = family_map.get(metric_family, SEQUENTIAL_SCALES["default"])
    return scales.get(mode, scales["Standard"])


def get_metric_family(metric_key: str | None) -> str:
    """Classify a metric key into a scale family for semantic color mapping."""
    if metric_key == "renewable":
        return "renewable"
    if metric_key in {"CO2", "no_renewable"}:
        return "CO2"
    return "default"


def get_region_hex_colors(mode: str | None = None) -> dict[str, str]:
    """Return a dict mapping region names to hex color strings for the given mode."""
    if mode is None:
        mode = get_color_mode()
    hex_colors = {}
    for region, hsl_str in REGION_COLORS.get(mode, REGION_COLORS["Standard"]).items():
        # Standard HSL->RGB conversion (H in [0,360], S in [0,1], L in [0,1])
        h_deg = float(hsl_str.lower().replace("hsl(", "").replace(")", "").split(",")[0])
        s = float(hsl_str.lower().replace("hsl(", "").replace(")", "").split(",")[1].strip(" %")) / 100.0
        l = float(hsl_str.lower().replace("hsl(", "").replace(")", "").split(",")[2].strip(" %")) / 100.0
        h = h_deg / 360.0
        if s == 0:
            r = g = b = l
        else:
            def hue2rgb(p, q, t):
                if t < 0:
                    t += 1
                if t > 1:
                    t -= 1
                if t < 1 / 6:
                    return p + (q - p) * 6 * t
                if t < 1 / 2:
                    return q
                if t < 2 / 3:
                    return p + (q - p) * (2 / 3 - t) * 6
                return p
            q = l * (1 + s) if l < 0.5 else l + s - l * s
            p = 2 * l - q
            r = hue2rgb(p, q, h + 1 / 3)
            g = hue2rgb(p, q, h)
            b = hue2rgb(p, q, h - 1 / 3)
        hex_colors[region] = f"#{int(round(r * 255)):02x}{int(round(g * 255)):02x}{int(round(b * 255)):02x}"
    return hex_colors


def get_region_dash(mode: str | None = None) -> dict:
    """Return line dash mapping per region for the given mode."""
    if mode is None:
        mode = get_color_mode()
    return REGION_LINE_DASH.get(mode, REGION_LINE_DASH["Standard"])


def get_region_marker(mode: str | None = None) -> dict:
    """Return marker symbol mapping per region for the given mode."""
    if mode is None:
        mode = get_color_mode()
    return REGION_MARKER.get(mode, REGION_MARKER["Standard"])