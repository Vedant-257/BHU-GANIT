"""Dashboard - Run all modules at once."""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from shared.data import geocode
from shared.ui import inject_css, module_header, module_page_bg, render_performance_card
from shared.translations import t, language_selector
from shared.hazards import crop_advisory, flood_risk, landslide_risk, drought_risk, cloudburst_risk

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

inject_css()
language_selector()
module_page_bg("dashboard.jpg") # Or whatever background you use

module_header("📊", "Dashboard", "Run all hazard modules at once for a specific location.", gradient="teal")

# Input for the Dashboard
with st.container(border=True):
    with st.form("dash_form"):
        location = st.text_input("📍 " + t("village_label"), value="Patna")
        submitted = st.form_submit_button("🚀 " + t("run_all"), use_container_width=True)

if submitted:
    loc = geocode(location)
    if not loc:
        st.error(f"Location not found: {location}")
        st.stop()

    st.success(f"📍 Running all modules for {loc['display']}")

    # We use a spinner because running 5 modules takes a few seconds
    with st.spinner("Calculating hazards..."):
        
        # Run all modules
        res_crop = crop_advisory(loc["lat"], loc["lon"])
        res_flood = flood_risk(loc["lat"], loc["lon"])
        res_land = landslide_risk(loc["lat"], loc["lon"])
        res_drought = drought_risk(loc["lat"], loc["lon"])
        res_cloud = cloudburst_risk(loc["lat"], loc["lon"])

    st.markdown("---")
    
    # Display the results in 2 columns
    col1, col2 = st.columns(2)
    with col1:
        render_performance_card(res_crop)
        render_performance_card(res_flood)
        render_performance_card(res_drought)
    with col2:
        render_performance_card(res_land)
        render_performance_card(res_cloud)