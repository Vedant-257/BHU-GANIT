"""Dashboard — performance overview design."""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from concurrent.futures import ThreadPoolExecutor, as_completed

from shared.data import geocode
from shared.hazards import (
    crop_advisory, flood_risk, landslide_risk, drought_risk, cloudburst_risk,
)
from shared.ui import inject_css, render_performance_card, module_page_bg
from shared.constants import CROP_COEFFICIENTS
from shared.translations import t, language_selector

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

inject_css()
module_page_bg("dashboard.jpg")
language_selector()

# ============ Background wrapper ============
st.markdown("""
<style>
    .stApp {
        background-image:
            linear-gradient(rgba(250,250,247,0.82), rgba(250,250,247,0.92)),
            url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1920&q=85');
        background-size: cover;
        background-attachment: fixed;
        background-position: center;
    }
    .dash-header {
        background: linear-gradient(135deg, rgba(30,111,92,0.95) 0%, rgba(42,157,127,0.92) 100%);
        border-radius: 20px;
        padding: 32px 40px;
        color: #ffffff;
        margin-bottom: 26px;
        box-shadow: 0 10px 32px rgba(15,40,30,0.18);
        position: relative;
        overflow: hidden;
    }
    .dash-header::after {
        content: '';
        position: absolute; top: -50%; right: -5%;
        width: 380px; height: 380px;
        background: radial-gradient(circle, rgba(255,255,255,0.14) 0%, transparent 70%);
        border-radius: 50%;
    }
    .dash-header .brand {
        display: flex; align-items: center; gap: 12px; margin-bottom: 12px;
    }
    .dash-header .brand-icon { font-size: 32px; }
    .dash-header .brand-name {
        font-size: 26px; font-weight: 800; letter-spacing: -0.02em;
    }
    .dash-header .tagline {
        font-size: 14px; color: rgba(255,255,255,0.85); margin-bottom: 22px;
    }
    .dash-header h2 {
        color: #ffffff !important;
        font-size: 30px !important;
        font-weight: 800 !important;
        margin: 0 0 6px 0 !important;
        letter-spacing: -0.02em;
    }
    .dash-header .subtitle {
        font-size: 15px; color: rgba(255,255,255,0.9);
    }
    .section-label {
        font-size: 15px; font-weight: 600; color: #1a1a1a;
        margin: 24px 0 14px 4px;
    }
</style>
""", unsafe_allow_html=True)


# ============ Header banner ============
st.markdown("""
<div class="dash-header">
    <div class="brand">
        <span class="brand-icon">🌍</span>
        <span class="brand-name">EnvPredict</span>
    </div>
    <div class="tagline">Environmental prediction at running at EnvPredict</div>
    <h2>Dashboard</h2>
    <div class="subtitle">All five hazard modules in one view</div>
</div>
""", unsafe_allow_html=True)


# ============ Helper for dropdowns ============
def opts(pairs):
    values = [p[0] for p in pairs]
    keys = {p[0]: p[1] for p in pairs}
    def label_fn(v):
        return t(keys.get(v, v))
    return values, label_fn


# ============ Input row ============
with st.form("dashboard_form"):
    c1, c2, c3, c4 = st.columns([2.2, 1.8, 1.8, 1])
    with c1:
        location = st.text_input("📍 " + t("village_label"), value="Beed")
    with c2:
        crop_keys = list(CROP_COEFFICIENTS.keys())
        crop_pairs = [(k, "opt_crop_" + k) for k in crop_keys]
        vals, lf = opts(crop_pairs)
        crop = st.selectbox("🌱 " + t("crop_label"), vals, format_func=lf)
    with c3:
        stage_pairs = [("sowing", "opt_stage_sowing"),
                       ("vegetative", "opt_stage_vegetative"),
                       ("flowering", "opt_stage_flowering")]
        vals, lf = opts(stage_pairs)
        stage = st.selectbox("🌿 " + t("stage_label"), vals, format_func=lf)
    with c4:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("🚀 " + t("run_all"),
                                           use_container_width=True)


def _safe(name, icon, val):
    if isinstance(val, dict) and "level" in val:
        return val
    return {"module": name, "icon": icon, "level": "ERROR", "score": 0,
            "reasons": ["Module returned no result."], "metrics": {}}


if submitted:
    loc = geocode(location)
    if not loc:
        st.error(f"Location not found: {location}")
        st.stop()

    lat, lon = loc["lat"], loc["lon"]
    tasks = {
        "crop":       ("🌾", crop_advisory,   (lat, lon), {"crop": crop, "stage": stage}),
        "flood":      ("🌊", flood_risk,      (lat, lon), {}),
        "landslide":  ("🏔️", landslide_risk,  (lat, lon), {}),
        "drought":    ("🌵", drought_risk,    (lat, lon), {}),
        "cloudburst": ("⛈️", cloudburst_risk, (lat, lon), {}),
    }

    results = {}
    progress = st.progress(0, text="Running all modules...")
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {
            pool.submit(fn, *args, **kw): (name, icon)
            for name, (icon, fn, args, kw) in tasks.items()
        }
        done = 0
        for fut in as_completed(futures):
            name, icon = futures[fut]
            try:
                results[name] = _safe(name.title(), icon, fut.result())
            except Exception as e:
                results[name] = {"module": name.title(), "icon": icon,
                                 "level": "ERROR", "score": 0,
                                 "reasons": [f"{type(e).__name__}: {e}"],
                                 "metrics": {}}
            done += 1
            progress.progress(done / 5, text=f"Completed {done}/5 — {name}")

    progress.empty()

    # ---- Location chip ----
    st.markdown(f"""
    <div style="background:#e8f5ee; border-left:4px solid #1e6f5c;
                padding:12px 18px; border-radius:10px; margin-bottom:18px;
                font-size:14px;">
        📍 <b>{loc['display']}</b> &nbsp;·&nbsp;
        🌱 {t('opt_crop_' + crop)} &nbsp;·&nbsp;
        🌿 {t('opt_stage_' + stage)}
    </div>
    """, unsafe_allow_html=True)

    # ---- Section label ----
    st.markdown(f"""
    <div class="section-label">
        Performance overview for {loc['name']}: {t('opt_crop_' + crop)} ({t('opt_stage_' + stage)})
    </div>
    """, unsafe_allow_html=True)

    # ---- Card row: 4 main modules ----
        if not results:
        st.error("Could not fetch data for this location. Please try again.")
        st.stop()
    order_main = ["crop", "flood", "landslide", "drought"]
    cols = st.columns(4)
    for i, key in enumerate(order_main):
        with cols[i]:
            if key in results:
                render_performance_card(results[key])

    # ---- Second row: cloudburst (full width highlight) ----
    if "cloudburst" in results:
        st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
        c1, c2 = st.columns([1, 3])
        with c1:
            render_performance_card(results["cloudburst"])
        with c2:
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.7);
                        border-radius: 14px; padding: 20px 24px;
                        height: 100%; backdrop-filter: blur(8px);
                        border: 1px solid rgba(255,255,255,0.5);">
                <div style="font-size:14px; font-weight:600; color:#1e6f5c;
                            margin-bottom:8px;">⚡ Additional module</div>
                <div style="font-size:13px; color:#444; line-height:1.6;">
                    The cloudburst detection module (Beta) evaluates convective
                    indicators — CAPE, lifted index, and dewpoint depression —
                    to flag conditions favouring extreme localized rainfall.
                    Click <b>Cloudburst</b> in the sidebar for hourly detail.
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ---- Failures ----
    failures = [r for r in results.values() if r.get("level") == "ERROR"]
    if failures:
        with st.expander("⚠️ Modules that failed"):
            for f in failures:
                st.write(f"**{f['module']}**: {f['reasons'][0]}")

    st.markdown("<div style='height:24px;'></div>", unsafe_allow_html=True)
    st.caption("Data: Open-Meteo · ISRIC SoilGrids · Macrostrat · Free, no login")