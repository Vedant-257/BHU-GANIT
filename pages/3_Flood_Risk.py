"""Flood risk — premium design with background."""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from shared.data import geocode
from shared.ui import inject_css, module_header, module_page_bg, form_card_css
from shared.constants import LEVEL_COLORS
from shared.hazards import flood_risk
from shared.translations import t, language_selector, translate_level
from shared import charts

st.set_page_config(page_title="Flood Risk", page_icon="🌊", layout="wide")
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"
inject_css()
language_selector()
module_page_bg("flood.jpg")
form_card_css()

module_header("🌊", t("flood_title"), t("flood_subtitle"), gradient="blue")


with st.container(border=True):
    with st.form("flood_form"):
        c1, c2 = st.columns([2, 1])
        with c1:
            location = st.text_input("📍 " + t("village_label"), value="Patna")
        with c2:
            horizon_pairs = [("Next 24 Hours", "opt_horizon_24h"),
                             ("Next 72 Hours", "opt_horizon_72h"),
                             ("Next 7 Days", "opt_horizon_7d")]
            h_vals = [p[0] for p in horizon_pairs]
            h_keys = {p[0]: p[1] for p in horizon_pairs}
            horizon = st.selectbox("⏳ " + t("horizon_label"), h_vals, index=1,
                                   format_func=lambda v: t(h_keys.get(v, v)))
        submitted = st.form_submit_button("🔍 " + t("assess_flood"),
                                          use_container_width=True)


if submitted:
    loc = geocode(location)
    if not loc:
        st.error(f"Location not found: {location}")
        st.stop()

    with st.spinner("Computing..."):
        result = flood_risk(loc["lat"], loc["lon"], horizon)

    if result.get("level") == "ERROR":
        st.error(f"Could not assess flood risk: {result.get('reasons', ['Unknown error'])[0]}")
        st.stop()

    st.success(f"📍 {loc['display']}")

    color = LEVEL_COLORS.get(result["level"], "#616161")
    st.markdown(
        f"<div style='padding:28px; border-radius:16px; "
        f"background:linear-gradient(135deg, {color} 0%, {color}dd 100%); "
        f"color:white; text-align:center; margin: 24px 0; "
        f"box-shadow:0 6px 20px {color}44;'>"
        f"<div style='font-size:11px; letter-spacing:0.15em; opacity:0.8; "
        f"text-transform:uppercase; margin-bottom:6px;'>Risk Level</div>"
        f"<div style='font-size:34px; font-weight:800;'>"
        f"{translate_level(result['level'])}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    label_map = {
        "Rainfall": t("m_rainfall"),
        "Return period": t("m_return_period"),
        "River discharge": t("m_discharge"),
        "Soil moisture": t("m_soil_moisture"),
    }
    if result.get("metrics"):
        cols = st.columns(len(result["metrics"]))
        for col, (k, v) in zip(cols, result["metrics"].items()):
            col.metric(label_map.get(k, k), v)

    raw = result.get("raw_data", {})
    if raw:
        st.markdown("---")
        st.subheader("📊 " + t("visual_analysis"))
        st.plotly_chart(charts.flood_rainfall_forecast(
            raw.get("daily_rain", []), raw.get("threshold_5yr")),
            use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})
        if raw.get("discharge_series") and raw.get("discharge_dates"):
            st.plotly_chart(charts.flood_discharge_trend(
                raw["discharge_series"], raw["discharge_dates"]),
                use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

    st.markdown("---")
    st.subheader("🧠 " + t("why_assessment"))
    for r in result["reasons"]:
        st.markdown(f"- {r}")
    st.caption("ℹ️ " + t("reasoning_note"))
    st.info("⚠️ " + t("advisory_note"))