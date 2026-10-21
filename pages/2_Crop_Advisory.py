"""Crop advisory — premium design with background."""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from shared.data import geocode
from shared.constants import CROP_COEFFICIENTS, LEVEL_COLORS
from shared.ui import inject_css, module_header, module_page_bg, form_card_css
from shared.hazards import crop_advisory
from shared.translations import t, language_selector, translate_level
from shared import charts

st.set_page_config(page_title="Crop Advisory", page_icon="🌾", layout="wide")
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"
inject_css()
language_selector()
module_page_bg("crop.jpg")
form_card_css()

module_header("🌾", t("crop_title"), t("crop_subtitle"), gradient="green")


def opts(pairs):
    values = [p[0] for p in pairs]
    keys = {p[0]: p[1] for p in pairs}
    def label_fn(v):
        return t(keys.get(v, v))
    return values, label_fn


with st.container(border=True):
    with st.form("crop_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            location = st.text_input("📍 " + t("village_label"), value="Gadhinglaj", key="crop_loc")
            crop_keys = list(CROP_COEFFICIENTS.keys())
            crop_pairs = [(k, "opt_crop_" + k) for k in crop_keys]
            vals, lf = opts(crop_pairs)
            crop = st.selectbox("🌱 " + t("crop_label"), vals, format_func=lf, key="crop_select")
            irrigation_mm = st.number_input("💧 " + t("irrigation_mm_label"), 0, 200, 0, 5, key="crop_irr_mm")
        with c2:
            stage_pairs = [("sowing", "opt_stage_sowing"),
                           ("vegetative", "opt_stage_vegetative"),
                           ("flowering", "opt_stage_flowering")]
            vals, lf = opts(stage_pairs)
            stage = st.selectbox("🌿 " + t("stage_label"), vals, format_func=lf, key="crop_stage")

            irr_pairs = [("No", "opt_irr_no"),
                         ("Sometimes", "opt_irr_sometimes"),
                         ("Yes, reliable", "opt_irr_yes")]
            vals, lf = opts(irr_pairs)
            irrigation = st.selectbox("💧 " + t("irrigation_label"), vals, format_func=lf, key="crop_irr_status")

            fert_pairs = [("None", "opt_fert_none"),
                          ("Low", "opt_fert_low"),
                          ("Optimal", "opt_fert_optimal"),
                          ("High", "opt_fert_high")]
            vals, lf = opts(fert_pairs)
            fertilizer = st.selectbox("🧪 " + t("fertilizer_label"), vals, index=2, format_func=lf, key="crop_fert")
        with c3:
            soil_pairs = [("Shallow (<30 cm)", "opt_soil_shallow"),
                          ("Medium (30 cm – 1 m)", "opt_soil_medium"),
                          ("Deep (>1 m)", "opt_soil_deep")]
            vals, lf = opts(soil_pairs)
            soil_depth = st.selectbox("🪨 " + t("soil_depth_label"), vals, index=1, format_func=lf, key="crop_soil")

            gw_pairs = [("Auto", "opt_gw_auto"),
                        ("Shallow (<5 m)", "opt_gw_shallow"),
                        ("Medium (5–15 m)", "opt_gw_medium"),
                        ("Deep (>15 m)", "opt_gw_deep")]
            vals, lf = opts(gw_pairs)
            groundwater = st.selectbox("💦 " + t("groundwater_label"), vals, format_func=lf, key="crop_gw")

            water_dist = st.number_input("🌊 " + t("water_body_label"),
                                         min_value=0, max_value=5000, value=500, step=50, key="crop_water_dist")

        submitted = st.form_submit_button("🔍 " + t("get_recommendation"), use_container_width=True)


if submitted:
    loc = geocode(location)
    if not loc:
        st.error(f"Location not found: {location}")
        st.stop()

    with st.spinner("Calculating FAO-56 Water Balance..."):
        result = crop_advisory(loc["lat"], loc["lon"], crop, stage,
                               irrigation, soil_depth, water_dist,
                               irrigation_mm, groundwater, fertilizer)

    if result.get("level") == "ERROR":
        st.error(f"Could not generate advisory: {result.get('reasons', ['Unknown error'])[0]}")
        st.stop()

    st.success(f"📍 {loc['display']}")

    color = LEVEL_COLORS.get(result["level"], "#616161")
    st.markdown(
        f"<div style='padding:28px; border-radius:16px; "
        f"background:linear-gradient(135deg, {color} 0%, {color}dd 100%); "
        f"color:white; text-align:center; margin: 24px 0; "
        f"box-shadow:0 6px 20px {color}44;'>"
        f"<div style='font-size:11px; letter-spacing:0.15em; opacity:0.8; "
        f"text-transform:uppercase; margin-bottom:6px;'>Decision</div>"
        f"<div style='font-size:34px; font-weight:800; letter-spacing:-0.02em;'>"
        f"{translate_level(result['level'])}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    label_map = {
        "7-day rain": t("m_7day_rain"),
        "Irrigation": t("m_irrigation"),
        "ETc (crop use)": t("m_etc"),
        "Water balance": t("m_water_balance"),
        "Groundwater": t("m_groundwater"),
    }
    if result.get("metrics"):
        cols = st.columns(len(result["metrics"]))
        for col, (k, v) in zip(cols, result["metrics"].items()):
            col.metric(label_map.get(k, k), v)

    st.markdown("---")
    st.subheader("📊 " + t("visual_analysis"))

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            charts.crop_water_balance(result["raw_data"]["chart_df"]),
            use_container_width=True,
            config={'displayModeBar': False, 'scrollZoom': False}
        )
    with c2:
        st.plotly_chart(
            charts.crop_water_sources(
                result["raw_data"]["rain"],
                result["raw_data"]["irrigation_mm"],
                result["raw_data"]["etc"],
            ), use_container_width=True,
            config={'displayModeBar': False, 'scrollZoom': False}
        )

    st.markdown("---")
    st.subheader("🧠 " + t("why_decision"))
    for r in result["reasons"]:
        st.markdown(f"- {r}")
    st.caption("ℹ️ " + t("reasoning_note"))
    st.info("⚠️ " + t("advisory_note"))