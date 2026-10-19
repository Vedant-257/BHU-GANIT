"""Custom UI styling and reusable components."""

import base64
from pathlib import Path

import streamlit as st

from shared.constants import LEVEL_COLORS


_ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def img_b64(filename):
    """Load an image from assets/ and return a base64 data URL."""
    path = _ASSETS_DIR / filename
    if not path.exists():
        return ""
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"data:image/jpeg;base64,{data}"


def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Lora:ital@0;1&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #1a1a1a;
    }
    h1, h2, h3 { font-family: 'Inter', sans-serif; letter-spacing: -0.02em; }
    h1 { color: #1e6f5c !important; font-weight: 800 !important; }
    h2 { font-weight: 700 !important; color: #1a1a1a !important; }
    h3 { font-weight: 600 !important; color: #1a1a1a !important; }

    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: transparent !important;
        box-shadow: none !important;
    }
    .stDeployButton { display: none !important; }

    .block-container { padding-top: 1.5rem !important; padding-bottom: 2rem !important; max-width: 1280px; }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f7f4ed 0%, #f0ede6 100%);
        border-right: 1px solid #e0dbd1;
    }
    section[data-testid="stSidebar"] a {
        color: #2a2a2a !important;
        border-radius: 8px;
        padding: 9px 12px;
        font-weight: 500;
        transition: background 0.15s ease;
    }
    section[data-testid="stSidebar"] a:hover { background-color: #e5dfd2; }
    section[data-testid="stSidebar"] a[aria-current="page"] {
        background-color: #d7e3de !important;
        color: #1e6f5c !important;
        font-weight: 600;
    }

    .stButton > button, .stFormSubmitButton > button {
        background: linear-gradient(135deg, #1e6f5c 0%, #17806a 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 11px 24px !important;
        font-weight: 600 !important;
        font-size: 15px !important;
        box-shadow: 0 2px 8px rgba(30,111,92,0.25);
        transition: all 0.18s ease;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background: linear-gradient(135deg, #155346 0%, #116a55 100%) !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 14px rgba(30,111,92,0.35);
    }

    .stTextInput input, .stNumberInput input {
        border-radius: 10px !important;
        border: 1px solid #d6d1c7 !important;
        background-color: #ffffff !important;
        padding: 11px 14px !important;
        font-size: 15px !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #1e6f5c !important;
        box-shadow: 0 0 0 3px rgba(30,111,92,0.12) !important;
    }
    .stSelectbox div[data-baseweb="select"] > div {
        border-radius: 10px !important;
        border: 1px solid #d6d1c7 !important;
        background-color: #ffffff !important;
        min-height: 44px;
    }

    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #ece6db;
        border-radius: 14px;
        padding: 18px 22px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    div[data-testid="stMetricLabel"] {
        color: #7a7a7a !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    div[data-testid="stMetricValue"] {
        color: #1e6f5c !important;
        font-weight: 700 !important;
        font-size: 22px !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff;
        border-radius: 16px !important;
        border: 1px solid #ece6db !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }

    .page-title {
        font-size: 34px;
        font-weight: 800;
        color: #1e6f5c;
        letter-spacing: -0.025em;
        margin-bottom: 4px;
    }
    .page-subtitle {
        font-size: 15px;
        color: #6b6b6b;
        margin-bottom: 28px;
        padding-bottom: 20px;
        border-bottom: 1px solid #ece6db;
    }

    .hero-bg {
        position: relative;
        background-image:
            linear-gradient(135deg, rgba(12,45,35,0.78) 0%, rgba(20,80,60,0.55) 60%, rgba(15,40,30,0.85) 100%),
            url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1920&q=85');
        background-size: cover;
        background-position: center 40%;
        border-radius: 22px;
        padding: 56px 52px 52px 52px;
        margin-bottom: 34px;
        color: #ffffff;
        min-height: 400px;
        box-shadow: 0 12px 40px rgba(15,40,30,0.18);
        overflow: hidden;
    }
    .hero-bg::after {
        content: '';
        position: absolute;
        top: -50%; right: -20%;
        width: 700px; height: 700px;
        background: radial-gradient(circle, rgba(255,255,255,0.08) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }
    .hero-brand {
        display: flex; align-items: center; gap: 14px;
        margin-bottom: 20px;
    }
    .hero-brand .logo { font-size: 40px; filter: drop-shadow(0 2px 6px rgba(0,0,0,0.3)); }
    .hero-brand .name {
        font-size: 32px; font-weight: 800;
        letter-spacing: -0.02em; color: #ffffff;
    }
    .hero-subtitle {
        font-family: 'Lora', serif;
        font-style: italic;
        font-size: 22px;
        color: rgba(255,255,255,0.95);
        max-width: 620px;
        line-height: 1.45;
        margin-bottom: 34px;
    }
    .get-started-box {
        background: rgba(8,30,22,0.72);
        border: 1px solid rgba(255,255,255,0.14);
        border-radius: 16px;
        padding: 26px 30px;
        max-width: 820px;
        backdrop-filter: blur(14px);
    }
    .get-started-box h3 {
        color: #ffffff !important;
        font-size: 22px !important;
        font-weight: 700 !important;
        margin: 0 0 6px 0 !important;
    }
    .get-started-box p { color: rgba(255,255,255,0.78); font-size: 14px; margin: 0; }

    .mod-card {
        position: relative;
        border-radius: 16px;
        overflow: hidden;
        background-size: cover;
        background-position: center;
        min-height: 240px;
        padding: 26px 26px 90px 26px;
        color: #ffffff;
        margin-bottom: 12px;
        transition: transform 0.22s ease, box-shadow 0.22s ease;
        box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    }
    .mod-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 28px rgba(0,0,0,0.16);
    }
    .mod-card::before {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg,
                    rgba(8,25,18,0.35) 0%,
                    rgba(8,25,18,0.72) 55%,
                    rgba(8,25,18,0.94) 100%);
        z-index: 0;
    }
    .mod-card > * { position: relative; z-index: 1; }
    .mod-card .mod-icon { font-size: 28px; margin-bottom: 8px; display: block; }
    .mod-card .mod-title {
        font-size: 21px; font-weight: 700; margin-bottom: 6px;
        color: #ffffff; letter-spacing: -0.01em;
    }
    .mod-card .mod-desc {
        font-size: 13.5px; color: rgba(255,255,255,0.85); line-height: 1.5;
    }

    [data-testid="stPageLink"] { margin-top: -8px; }
    [data-testid="stPageLink"] a {
        display: block;
        background: linear-gradient(135deg, #1e6f5c 0%, #17806a 100%);
        color: #ffffff !important;
        text-decoration: none !important;
        padding: 11px 18px;
        border-radius: 10px;
        font-weight: 600;
        font-size: 14px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(30,111,92,0.22);
        transition: all 0.15s ease;
    }
    [data-testid="stPageLink"] a:hover {
        background: linear-gradient(135deg, #155346 0%, #116a55 100%);
        transform: translateY(-1px);
    }
    [data-testid="stPageLink"] a p { color: #ffffff !important; margin: 0; font-weight: 600; }

    div[data-testid="stAlert"] { border-radius: 12px; padding: 14px 18px; }
    div[data-testid="stDataFrame"] {
        border-radius: 12px; overflow: hidden;
        border: 1px solid #ece6db;
    }
    hr { border-color: #ece6db !important; margin: 28px 0 !important; }

    /* ---------- Mobile responsiveness ---------- */
    @media (max-width: 768px) {
        /* Give the page more room at the top for our new floating button */
        .block-container { padding-top: 4.5rem !important; }

        /* Turn the default sidebar arrow into a floating action button */
        [data-testid="stSidebarCollapsedControl"] {
            background-color: #1e6f5c !important;
            border-radius: 50% !important;
            width: 44px !important;
            height: 44px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.25) !important;
            top: 15px !important;
            left: 15px !important;
            z-index: 999999 !important;
        }
        [data-testid="stSidebarCollapsedControl"] svg {
            fill: #ffffff !important;
            color: #ffffff !important;
            width: 24px !important;
            height: 24px !important;
        }

        /* Hero and Cards */
        .hero-bg {
            padding: 32px 24px 28px 24px !important;
            min-height: auto !important;
            border-radius: 16px !important;
        }
        .hero-brand .name { font-size: 24px !important; }
        .hero-subtitle { font-size: 17px !important; margin-bottom: 22px !important; }
        .get-started-box { padding: 20px 22px !important; }
        .get-started-box h3 { font-size: 18px !important; }

        .mod-card {
            min-height: 160px !important;
            padding: 20px 20px 70px 20px !important;
        }
        .mod-card .mod-title { font-size: 17px !important; }
        .mod-card .mod-desc { font-size: 12.5px !important; }

        .module-header {
            padding: 26px 24px !important;
            border-radius: 14px !important;
        }

        div[data-testid="stMetric"] {
            padding: 12px 16px !important;
        }
        div[data-testid="stMetricValue"] {
            font-size: 18px !important;
        }

        .page-title { font-size: 26px !important; }
        .page-subtitle { font-size: 14px !important; }

        .dash-header { padding: 22px 24px !important; border-radius: 16px !important; }
        .dash-header h2 { font-size: 24px !important; }
        .dash-header .brand-name { font-size: 20px !important; }
    }

    @media (max-width: 480px) {
        .hero-bg { padding: 24px 18px 22px 18px !important; }
        .mod-card { min-height: 140px !important; }
        .hero-brand .logo { font-size: 30px !important; }
        .hero-brand .name { font-size: 20px !important; }
        .hero-subtitle { font-size: 15px !important; }
    }

        /* ---------- Hide Streamlit toolbar completely ---------- */
    [data-testid="stToolbar"] {
        display: none !important;
        visibility: hidden !important;
    }
    [data-testid="stAppDeployButton"] {
        display: none !important;
    }
    [data-testid="stStatusWidget"] {
        display: none !important;
    }
    
    </style>
    """, unsafe_allow_html=True)


def page_header(title, subtitle=""):
    st.markdown(f"""
    <div class="page-title">{title}</div>
    <div class="page-subtitle">{subtitle}</div>
    """, unsafe_allow_html=True)


def module_header(icon, title, subtitle, gradient="green"):
    """Premium colored banner for module pages."""
    gradients = {
        "green": "linear-gradient(135deg, #1e6f5c 0%, #2a9d7f 100%)",
        "blue": "linear-gradient(135deg, #1565c0 0%, #42a5f5 100%)",
        "brown": "linear-gradient(135deg, #4e342e 0%, #8d6e63 100%)",
        "amber": "linear-gradient(135deg, #e65100 0%, #f9a825 100%)",
        "slate": "linear-gradient(135deg, #1f2c3d 0%, #34495e 100%)",
        "teal": "linear-gradient(135deg, #00695c 0%, #26a69a 100%)",
    }
    bg = gradients.get(gradient, gradients["green"])
    st.markdown(f"""
    <div class="module-header" style="
        background: {bg};
        border-radius: 20px;
        padding: 38px 44px;
        color: #ffffff;
        margin-bottom: 30px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.14);
        position: relative;
        overflow: hidden;
    ">
        <div style="position: absolute; top: -60%; right: -8%; width: 420px; height: 420px;
                    background: radial-gradient(circle, rgba(255,255,255,0.12) 0%, transparent 70%);
                    border-radius: 50%; pointer-events: none;"></div>
        <div style="position: absolute; bottom: -70%; left: -10%; width: 380px; height: 380px;
                    background: radial-gradient(circle, rgba(255,255,255,0.06) 0%, transparent 70%);
                    border-radius: 50%; pointer-events: none;"></div>
        <div style="position: relative; z-index: 1;">
            <div style="font-size: 46px; line-height: 1; margin-bottom: 14px;
                        filter: drop-shadow(0 3px 6px rgba(0,0,0,0.25));">{icon}</div>
            <div style="font-size: 32px; font-weight: 800;
                        letter-spacing: -0.025em; margin-bottom: 8px;">{title}</div>
            <div style="font-size: 15px; color: rgba(255,255,255,0.88);
                        max-width: 620px; line-height: 1.55;">{subtitle}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def module_page_bg(bg_image="crop.jpg"):
    """Apply a soft background image to the whole module page."""
    b64 = img_b64(bg_image)
    if not b64:
        return
    st.markdown(f"""
    <style>
    .stApp {{
        background-image:
            linear-gradient(rgba(250,248,243,0.88), rgba(250,248,243,0.94)),
            url('{b64}');
        background-size: cover;
        background-attachment: fixed;
        background-position: center;
    }}
    </style>
    """, unsafe_allow_html=True)


def form_card_css():
    """Cream-colored form card styling."""
    st.markdown("""
    <style>
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(180deg, #fdfaf3 0%, #f7f2e8 100%) !important;
        border: 1px solid #e8dfc9 !important;
        border-radius: 18px !important;
        box-shadow: 0 6px 24px rgba(80,60,30,0.10) !important;
        padding: 6px !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] input,
    div[data-testid="stVerticalBlockBorderWrapper"] [data-baseweb="select"] > div {
        background: #ffffff !important;
    }
    </style>
    """, unsafe_allow_html=True)


def render_risk_card(result):
    color = LEVEL_COLORS.get(result["level"], "#616161")
    with st.container(border=True):
        st.markdown(f"#### {result['icon']} {result['module']}")
        st.markdown(
            f"<span style='display:inline-block; padding:6px 16px; border-radius:20px; "
            f"background:{color}; color:white; font-weight:600; font-size:13px;'>"
            f"{result['level']}</span>",
            unsafe_allow_html=True,
        )
        st.markdown(f"<div style='margin-top:14px; font-size:34px; font-weight:800; "
                    f"color:#1e6f5c; line-height:1;'>{result['score']}"
                    f"<span style='font-size:15px; color:#999; font-weight:500;'>/100</span></div>",
                    unsafe_allow_html=True)
        for k, v in result.get("metrics", {}).items():
            st.markdown(f"<div style='font-size:11px; color:#888; margin-top:10px; "
                        f"text-transform:uppercase; letter-spacing:0.05em; font-weight:600;'>{k}</div>"
                        f"<div style='font-size:15px; margin-bottom:4px; color:#1a1a1a;'>{v}</div>",
                        unsafe_allow_html=True)
        if result.get("reasons"):
            st.caption(result["reasons"][0])


def render_performance_card(result, status_map=None):
    """Horizontal performance card matching the dashboard design."""
    score = result.get("score", 0)
    level = result.get("level", "")

    if level == "ERROR":
        badge_bg, badge_text, badge_icon = "#616161", "Error", "⚠"
    elif score >= 70:
        badge_bg, badge_text, badge_icon = "#c62828", "Extreme Risk", "✕"
    elif score >= 45:
        badge_bg, badge_text, badge_icon = "#ef6c00", "High Risk", "!"
    elif score >= 25:
        badge_bg, badge_text, badge_icon = "#f9a825", "Moderate", "!"
    else:
        badge_bg = "#2e7d32"
        badge_text = "Safe to Proceed" if result["module"] == "Crop Advisory" else "Low Risk"
        badge_icon = "✓"

    if result["module"] == "Crop Advisory":
        if level == "SOW NOW":
            badge_bg, badge_text, badge_icon = "#2e7d32", "Safe to Proceed", "✓"
        elif level == "IRRIGATE":
            badge_bg, badge_text, badge_icon = "#1976d2", "Irrigate", "💧"
        elif level in ("WAIT", "WAIT 3 DAYS"):
            badge_bg, badge_text, badge_icon = "#f9a825", "Wait — Recheck", "⏸"

    metrics = list(result.get("metrics", {}).items())[:2]
    metric_html = ""
    for k, v in metrics:
        metric_html += (
            f"<div style='display:flex; align-items:center; gap:10px; "
            f"margin-bottom:8px; font-size:14px; color:#1a1a1a;'>"
            f"<span style='color:#1e6f5c; font-weight:600;'>{k}:</span>"
            f"<span style='color:#444;'>{v}</span></div>"
        )

    st.markdown(f"""
    <div style="
        background: linear-gradient(180deg, rgba(255,255,255,0.96) 0%, rgba(255,255,255,0.88) 100%);
        border-radius: 16px;
        padding: 22px 22px 0 22px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
        backdrop-filter: blur(12px);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        overflow: hidden;
    ">
        <div>
            <div style="display:flex; align-items:center; gap:10px; margin-bottom:14px;">
                <span style="font-size:22px;">{result['icon']}</span>
                <span style="font-size:16px; font-weight:700; color:#1a1a1a;
                             letter-spacing:-0.01em;">{result['module']}</span>
            </div>
            {metric_html}
        </div>
        <div style="
            background: {badge_bg};
            color: #ffffff;
            padding: 10px 16px;
            margin: 12px -22px 0 -22px;
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 600;
            font-size: 14px;
            border-radius: 0 0 16px 16px;
        ">
            <span style="
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 22px; height: 22px;
                background: rgba(255,255,255,0.25);
                border-radius: 50%;
                font-size: 12px;
                font-weight: 700;
            ">{badge_icon}</span>
            {badge_text}
        </div>
    </div>
    """, unsafe_allow_html=True)