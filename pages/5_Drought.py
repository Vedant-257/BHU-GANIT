"""Drought — premium design."""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from shared.data import geocode
from shared.ui import inject_css, module_header, module_page_bg, form_card_css
from shared.constants import LEVEL_COLORS
from shared.hazards import drought_risk
from shared.translations import t, language_selector, translate_level
from shared import charts

st.set_page_config(page_title="Drought", page_icon="🌵", layout="wide")
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"
inject_css()
language_selector()
module_page_bg("drought.jpg")
form_card_css()

module_header("🌵", t("drought_title"), t("drought_subtitle"), gradient="amber")


with st.container(border=True):
    with st.form("drought_form"):
        location = st.text_input("📍 " + t("village_label"), value="Hingoli")
        submitted = st.form_submit_button("🔍 " + t("assess_drought"),
                                          use_container_width=True)


if submitted:
    loc = geocode(location)
    if not loc:
        st.error(f"Location not found: {location}")
        st.stop()

    with st.spinner("Computing..."):
        result = drought_risk(loc["lat"], loc["lon"])

    if result.get("level") == "ERROR":
        st.error(f"Could not assess drought risk: {result.get('reasons', ['Unknown error'])[0]}")
        st.stop()

    st.success(f"📍 {loc['display']}")

    color = LEVEL_COLORS.get(result["level"], "#616161")
    st.markdown(
        f"<div style='padding:28px; border-radius:16px; "
        f"background:linear-gradient(135deg, {color} 0%, {color}dd 100%); "
        f"color:white; text-align:center; margin: 24px 0; "
        f"box-shadow:0 6px 20px {color}44;'>"
        f"<div style='font-size:11px; letter-spacing:0.15em; opacity:0.8; "
        f"text-transform:uppercase; margin-bottom:6px;'>Drought Status</div>"
        f"<div style='font-size:34px; font-weight:800;'>"
        f"{translate_level(result['level'])}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    label_map = {
        "SPEI-3": t("m_spei3"),
        "SPEI-6": t("m_spei6"),
        "SPEI-12": t("m_spei12"),
        "Rain deficit": t("m_rain_deficit"),
    }
    if result.get("metrics"):
        cols = st.columns(len(result["metrics"]))
        for col, (k, v) in zip(cols, result["metrics"].items()):
            col.metric(label_map.get(k, k), v)

    raw = result.get("raw_data", {})
    if raw and raw.get("monthly") is not None:
        st.markdown("---")
        st.subheader("📊 " + t("visual_analysis"))
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(charts.drought_spei_scales(
                raw["s3"], raw["s6"], raw["s12"]), use_container_width=True,
                config={'displayModeBar': False, 'scrollZoom': False})
        with c2:
            st.plotly_chart(charts.drought_rainfall_vs_normal(
                raw["monthly"]), use_container_width=True,
                config={'displayModeBar': False, 'scrollZoom': False})
        st.plotly_chart(charts.drought_spei_timeseries(
            raw["monthly"]), use_container_width=True,
            config={'displayModeBar': False, 'scrollZoom': False})

    st.markdown("---")
    st.subheader("🧠 " + t("why_assessment"))
    for r in result["reasons"]:
        st.markdown(f"- {r}")
    st.caption("ℹ️ " + t("reasoning_note"))
    st.info("⚠️ " + t("advisory_note"))