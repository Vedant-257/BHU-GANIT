"""Cloudburst — premium design."""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from shared.data import geocode
from shared.ui import inject_css, module_header, module_page_bg, form_card_css
from shared.constants import LEVEL_COLORS
from shared.hazards import cloudburst_risk
from shared.translations import t, language_selector, translate_level
from shared import charts

st.set_page_config(page_title="Cloudburst", page_icon="⛈️", layout="wide")
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"
inject_css()
language_selector()
module_page_bg("cloudburst.jpg")
form_card_css()

module_header("⛈️", t("cloudburst_title"), t("cloudburst_subtitle"), gradient="slate")


with st.container(border=True):
    with st.form("cb_form"):
        location = st.text_input("📍 " + t("village_label"), value="Kedarnath")
        submitted = st.form_submit_button("🔍 " + t("assess_cloudburst"),
                                          use_container_width=True)


if submitted:
    loc = geocode(location)
    if not loc:
        st.error(f"Location not found: {location}")
        st.stop()

    with st.spinner("Computing..."):
        result = cloudburst_risk(loc["lat"], loc["lon"])

    if result.get("level") == "ERROR":
        st.error(f"Could not assess cloudburst risk: {result.get('reasons', ['Unknown error'])[0]}")
        st.stop()

    st.success(f"📍 {loc['display']}")

    color = LEVEL_COLORS.get(result["level"], "#616161")
    st.markdown(
        f"<div style='padding:28px; border-radius:16px; "
        f"background:linear-gradient(135deg, {color} 0%, {color}dd 100%); "
        f"color:white; text-align:center; margin: 24px 0; "
        f"box-shadow:0 6px 20px {color}44;'>"
        f"<div style='font-size:11px; letter-spacing:0.15em; opacity:0.8; "
        f"text-transform:uppercase; margin-bottom:6px;'>Cloudburst Risk</div>"
        f"<div style='font-size:34px; font-weight:800;'>"
        f"{translate_level(result['level'])}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    label_map = {
        "Peak score": t("m_peak_score"),
        "Peak rain": t("m_peak_rain"),
        "Elevation": t("m_elevation"),
        "Status": t("m_status"),
    }
    if result.get("metrics"):
        cols = st.columns(len(result["metrics"]))
        for col, (k, v) in zip(cols, result["metrics"].items()):
            col.metric(label_map.get(k, k), v)

    raw = result.get("raw_data", {})
    if raw and raw.get("times"):
        st.markdown("---")
        st.subheader("📊 " + t("visual_analysis"))
        st.plotly_chart(charts.cloudburst_hourly_risk(
            raw["times"], raw["scores"], raw["precip"]),
            use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

    st.markdown("---")
    st.subheader("🧠 " + t("why_assessment"))
    for r in result["reasons"]:
        st.markdown(f"- {r}")
    st.caption("ℹ️ " + t("reasoning_note"))
    st.info("⚠️ " + t("advisory_note"))