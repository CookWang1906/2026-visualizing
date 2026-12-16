import html
import json

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from config.theme import palette

CARD_HEIGHT = 116

_PAGE = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500&display=swap');
html, body { margin: 0; padding: 0; background: transparent; overflow: hidden; }
body { font-family: 'Be Vietnam Pro', system-ui, sans-serif; color: __TEXT__; }
.card { padding: 4px 2px 2px; opacity: 0; transform: translateY(6px); animation: rise .6s ease-out forwards; }
@keyframes rise { to { opacity: 1; transform: none; } }
.label { font-family: sans-serif; font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: __MUTED__; font-weight: 600; }
.value {
  font-size: clamp(1.25rem, 2.4vw, 1.7rem); font-weight: 500; line-height: 1.15;
  margin: 6px 0 4px; font-variant-numeric: tabular-nums; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.delta { font-size: 13px; color: __MUTED__; font-variant-numeric: tabular-nums; min-height: 18px; }
@media (max-width: 640px) { .value { font-size: 24px; } }
@media (prefers-reduced-motion: reduce) { .card { animation: none; opacity: 1; transform: none; } }
</style></head>
<body>
<div class="card">
  <div class="label">__LABEL__</div>
  <div class="value" id="v">__INITIAL__</div>
  <div class="delta">__DELTA__</div>
</div>
<script>
const cfg = __CFG__;
const el = document.getElementById('v');
if (cfg.target === null) {
  el.textContent = cfg.na;
} else {
  const fmt = n => n.toLocaleString('vi-VN', { minimumFractionDigits: cfg.dec, maximumFractionDigits: cfg.dec });
  const show = n => { el.textContent = cfg.prefix + fmt(n) + cfg.suffix; };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    show(cfg.target);
  } else {
    const dur = 900, t0 = performance.now();
    const step = t => {
      const p = Math.min(1, (t - t0) / dur);
      show(cfg.target * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
}
</script>
</body></html>"""


def _format_vi(value, decimals, prefix, suffix):
    """Định dạng số theo kiểu Việt Nam (1.234,5), khớp với hiệu ứng JS phía trình duyệt."""
    text = f"{value:,.{decimals}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return f"{prefix}{text}{suffix}"


def _kpi_card(label, value, decimals=2, prefix="", suffix="", delta=None):
    p = palette()
    target = None if value is None or pd.isna(value) else float(value)
    initial = "N/A" if target is None else _format_vi(target, decimals, prefix, suffix)
    cfg = {"target": target, "dec": decimals, "prefix": prefix, "suffix": suffix, "na": "N/A"}

    page = (
        _PAGE.replace("__TEXT__", p["text"])
        .replace("__MUTED__", p["muted"])
        .replace("__LABEL__", html.escape(label))
        .replace("__INITIAL__", html.escape(initial))
        .replace("__DELTA__", html.escape(delta) if delta else "&nbsp;")
        .replace("__CFG__", json.dumps(cfg, ensure_ascii=True))
    )
    components.html(page, height=CARD_HEIGHT)


def render_kpi(
    df_dash,
    filtered_df,
    selected_year,
    selected_region,
    selected_sub_region,
    selected_country,
):
    avg_co2 = filtered_df["CO2"].mean() if "CO2" in filtered_df.columns else float("nan")
    avg_renew = filtered_df["renewable"].mean() if "renewable" in filtered_df.columns else float("nan")
    avg_gdp = filtered_df["gdp_per_capita"].mean() if "gdp_per_capita" in filtered_df.columns else float("nan")

    prev_df = df_dash[df_dash["year"] == selected_year - 1]
    if selected_region != "Tất cả":
        prev_df = prev_df[prev_df["region"] == selected_region]
    if selected_sub_region != "Tất cả":
        prev_df = prev_df[prev_df["sub-region"] == selected_sub_region]
    if selected_country != "Tất cả":
        prev_df = prev_df[prev_df["name"] == selected_country]
    has_prev = selected_year > 2000 and not prev_df.empty

    def _delta(curr, prev):
        if not has_prev or pd.isna(curr) or pd.isna(prev) or prev == 0:
            return None
        pct = (curr - prev) / prev * 100
        arrow = "▲" if pct > 0 else "▼" if pct < 0 else "–"
        return f"{arrow} {abs(pct):.1f}% so với {selected_year - 1}"

    prev_co2 = prev_df["CO2"].mean() if "CO2" in prev_df.columns else float("nan")
    prev_renew = prev_df["renewable"].mean() if "renewable" in prev_df.columns else float("nan")
    prev_gdp = prev_df["gdp_per_capita"].mean() if "gdp_per_capita" in prev_df.columns else float("nan")

    cards = []
    if selected_country == "Tất cả":
        cards.append(
            dict(label="Số quốc gia đang theo dõi", value=filtered_df["name"].nunique(), decimals=0)
        )
    cards += [
        dict(label="Phát thải CO2 trung bình", value=avg_co2, decimals=1,
             suffix=" nghìn tấn", delta=_delta(avg_co2, prev_co2)),
        dict(label="Tỷ trọng tái tạo trung bình", value=avg_renew, decimals=1,
             suffix="%", delta=_delta(avg_renew, prev_renew)),
        dict(label="GDP bình quân đầu người", value=avg_gdp, decimals=0,
             prefix="$", delta=_delta(avg_gdp, prev_gdp)),
    ]

    cols = st.columns(len(cards), gap="medium")
    for col, card in zip(cols, cards):
        with col:
            _kpi_card(**card)