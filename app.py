import streamlit as st
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shared.ui import inject_css
from shared.translations import t, language_selector
from shared.constants import CROP_COEFFICIENTS
from shared.data import geocode

st.set_page_config(page_title="EnvPredict", page_icon="🌍", layout="wide")

if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

inject_css()
language_selector()


# ============================================================
# HERO
# ============================================================
st.markdown(f"""
<div class="hero-bg">
    <div class="hero-brand">
        <span class="logo">🌍</span>
        <span class="name">BHU-GANIT</span>
    </div>
    <div class="hero-subtitle">
        Smart advisory for farmers and environmental prediction — anywhere in the world.
    </div>
    <div class="get-started-box">
        <h3>Get Started</h3>
        <p>Enter your location and crop to receive irrigation and readiness advice.</p>
    </div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# QUICK START FORM
# ============================================================
def opts(pairs):
    values = [p[0] for p in pairs]
    keys = {p[0]: p[1] for p in pairs}
    def label_fn(v):
        return t(keys.get(v, v))
    return values, label_fn


with st.form("quick_start", clear_on_submit=False):
    c1, c2, c3 = st.columns([3, 2, 1])
    with c1:
        quick_loc = st.text_input(
            t("village_label"), value="",
            placeholder="e.g. Gadhinglaj, Satara",
            label_visibility="collapsed",
        )
    with c2:
        crop_keys = list(CROP_COEFFICIENTS.keys())
        crop_pairs = [(k, "opt_crop_" + k) for k in crop_keys]
        vals, lf = opts(crop_pairs)
        quick_crop = st.selectbox(t("crop_label"), vals,
                                   format_func=lf,
                                   label_visibility="collapsed")
    with c3:
        go = st.form_submit_button("Submit", use_container_width=True)

if go and quick_loc.strip():
    loc = geocode(quick_loc)
    if loc:
        st.success(f"📍 {loc['display']}  ·  {t('crop_label')}: {t('opt_crop_' + quick_crop)}")
        st.info(f"→ Open **{t('module_crop')}** from the sidebar to see the full analysis.")
    else:
        st.error(f"Location not found: {quick_loc}")


# ============================================================
# MODULE CARDS
# ============================================================
st.markdown("<br>", unsafe_allow_html=True)

modules = [
    ("🌾", t("module_crop"), t("desc_crop"), "pages/2_Crop_Advisory.py",
     "https://images.unsplash.com/photo-1574943320219-553eb213f72d?w=900&q=85"),
    ("🌊", t("module_flood"), t("desc_flood"), "pages/3_Flood_Risk.py",
     "https://images.unsplash.com/photo-1547683905-f686c993aae5?w=900&q=85"),
    ("🏔️", t("module_landslide"), t("desc_landslide"), "pages/4_Landslide.py",
     "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=900&q=85"),
    ("🌵", t("module_drought"), t("desc_drought"), "pages/5_Drought.py",
     "https://images.unsplash.com/photo-1509316785289-025f5b846b35?w=900&q=85"),
    ("⛈️", t("module_cloudburst"), t("desc_cloudburst"), "pages/6_Cloudburst.py",
     "https://images.unsplash.com/photo-1561484930-998b6a7b22e8?w=900&q=85"),
    ("📊", t("module_dashboard"), t("desc_dashboard"), "pages/1_Dashboard.py",
     "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=900&q=85"),
]

cols = st.columns(3)
for i, (icon, title, desc, path, bg) in enumerate(modules):
    with cols[i % 3]:
        st.markdown(f"""
        <div class="mod-card" style="background-image: url('{bg}');">
            <span class="mod-icon">{icon}</span>
            <div class="mod-title">{title}</div>
            <div class="mod-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)
        st.page_link(path, label=f"Open  →", use_container_width=True)


st.markdown("---")
st.caption("Data: Open-Meteo · ISRIC SoilGrids · Macrostrat · Free, no login.")
