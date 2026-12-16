import os
import sys

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

import streamlit as st
import streamlit.components.v1 as components

from components.kpi import render_kpi
from components.sidebar import render_sidebar
from components.tabs.tab_map import render_tab_map
from components.tabs.tab_missing import render_tab_missing
from components.tabs.tab_timeseries import render_tab_timeseries
from config.theme import apply_theme
from data.loader import load_data

SECTIONS = [
    "Bản đồ và chiến lược",
    "Chuỗi thời gian và tương quan",
    "Độ tin cậy và dữ liệu thiếu",
]

# 1. CẤU HÌNH TRANG & GIAO DIỆN
st.set_page_config(
    page_title="Chuyển dịch năng lượng và phát thải CO2",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()

# Neo vị trí đầu trang + nút về đầu trang (góc dưới phải)
st.markdown('<a id="top"></a>', unsafe_allow_html=True)
st.markdown('<a href="#top" class="back-to-top" title="Về đầu trang">↑</a>', unsafe_allow_html=True)

_NAV_JS = """
<script>
(function () {
  const doc = window.parent.document;
  if (doc.__navFade) return;
  doc.__navFade = true;
  doc.addEventListener('click', function (e) {
    const btn = e.target.closest && e.target.closest('[data-testid="stSegmentedControl"] button');
    if (!btn || btn.getAttribute('aria-checked') === 'true') return;
    doc.querySelectorAll('[class*="st-key-slide"]').forEach(function (el) {
      el.style.transition = 'none';
      el.style.animation = 'none';
      el.style.opacity = '0';
    });
  }, true);
})();
</script>
"""
components.html(_NAV_JS, height=0)

# 2. TẢI DỮ LIỆU (đã cache trong loader)
df_dash, df_full = load_data()

if df_dash is None or df_full is None:
    st.error("Thiếu file dữ liệu trong thư mục `data/cleaned-data/`.")
    st.stop()

# 3. BỘ LỌC
filters = render_sidebar(df_dash)
selected_year = filters["year"]
selected_region = filters["region"]
selected_sub_region = filters["sub_region"]
selected_country = filters["country"]
selected_metric_key = filters["metric_key"]

filtered_df = df_dash[df_dash["year"] == selected_year]
if selected_region != "Tất cả":
    filtered_df = filtered_df[filtered_df["region"] == selected_region]
if selected_sub_region != "Tất cả":
    filtered_df = filtered_df[filtered_df["sub-region"] == selected_sub_region]
if selected_country != "Tất cả":
    filtered_df = filtered_df[filtered_df["name"] == selected_country]

# 4. MASTHEAD & KPI
st.markdown(
    """
<div class="masthead">
<div class="kicker">Phân tích chuyển dịch năng lượng giai đoạn 2000–2019</div>
<h1>Chuyển dịch năng lượng và phát thải CO2 toàn cầu</h1>
<p class="lede">Ba góc nhìn đi từ vị trí địa lý của phát thải, sang diễn biến theo thời gian và tương quan giữa kinh tế với khí thải, rồi đến mức độ tin cậy của chính dữ liệu.</p>
</div>
""",
    unsafe_allow_html=True,
)

render_kpi(
    df_dash,
    filtered_df,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
)

# 5. ĐIỀU HƯỚNG CHƯƠNG
section = st.segmented_control(
    "Chương",
    SECTIONS,
    default=SECTIONS[0],
    key="section",
    label_visibility="collapsed",
) or SECTIONS[0]

# Hướng trượt: đi tới tab sau thì nội dung trượt từ phải, quay lại tab trước thì trượt từ trái.
nav = st.session_state.get("_nav")
if nav is None:
    nav = {"section": section, "count": 0, "dir": "none"}
elif nav["section"] != section:
    step = "next" if SECTIONS.index(section) > SECTIONS.index(nav["section"]) else "prev"
    nav = {"section": section, "count": nav["count"] + 1, "dir": step}
st.session_state["_nav"] = nav
slide_key = f"slide-{nav['dir']}-{nav['count']}"

with st.container(key=slide_key):
    if section == SECTIONS[0]:
        render_tab_map(
            df_dash,
            filtered_df,
            selected_metric_key,
            selected_year,
            selected_region,
            selected_sub_region,
            selected_country,
        )
    elif section == SECTIONS[1]:
        render_tab_timeseries(
            df_dash,
            filtered_df,
            selected_metric_key,
            selected_year,
            selected_region,
            selected_sub_region,
            selected_country,
        )
    else:
        render_tab_missing(df_full)