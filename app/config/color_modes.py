"""HSL-based color modes for colorblind accessibility."""

COLOR_MODES = ["Standard", "Colorblind-Safe Universal", "Deuteranopia/Protanopia Safe", "Tritanopia Safe", "High-Contrast Greyscale"]

# Palettes defined in HSL (converted to hex for Plotly). Each mode provides region colors + continuous/diverging scales.
OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]

REGION_COLORS = {
    "Standard": {"Africa": "hsl(200, 70%, 50%)", "Asia": "hsl(120, 60%, 45%)", "Europe": "hsl(280, 60%, 55%)", "Americas": "hsl(30, 80%, 55%)", "Oceania": "hsl(60, 70%, 50%)"},
    "Colorblind-Safe Universal": {"Africa": "hsl(30, 90%, 55%)", "Asia": "hsl(210, 90%, 55%)", "Europe": "hsl(120, 70%, 40%)", "Americas": "hsl(270, 70%, 60%)", "Oceania": "hsl(0, 0%, 40%)"},
    "Deuteranopia/Protanopia Safe": {"Africa": "hsl(210, 90%, 55%)", "Asia": "hsl(30, 90%, 55%)", "Europe": "hsl(270, 70%, 60%)", "Americas": "hsl(60, 80%, 50%)", "Oceania": "hsl(0, 0%, 30%)"},
    "Tritanopia Safe": {"Africa": "hsl(0, 80%, 55%)", "Asia": "hsl(120, 70%, 40%)", "Europe": "hsl(240, 80%, 55%)", "Americas": "hsl(60, 80%, 50%)", "Oceania": "hsl(0, 0%, 30%)"},
    "High-Contrast Greyscale": {"Africa": "hsl(0, 0%, 20%)", "Asia": "hsl(0, 0%, 40%)", "Europe": "hsl(0, 0%, 60%)", "Americas": "hsl(0, 0%, 75%)", "Oceania": "hsl(0, 0%, 90%)"},
}


def get_color_mode():
    return st_session_state_color_mode()


def st_session_state_color_mode():
    import streamlit as st
    st.session_state.setdefault("color_mode", "Standard")
    return st.session_state["color_mode"]


def color_for_region(region, mode=None):
    import streamlit as st
    if mode is None:
        mode = st.session_state.get("color_mode", "Standard")
    return REGION_COLORS.get(mode, REGION_COLORS["Standard"]).get(region, "hsl(0, 0%, 50%)")
