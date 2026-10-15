"""Minimal i18n — page titles, labels, buttons, metric names."""

import streamlit as st

LANGUAGES = {
    "en": "English",
    "hi": "हिन्दी",
    "mr": "मराठी",
}

TRANSLATIONS = {
    # ---- Shared ----
    "lang_selector": {"en": "Language", "hi": "भाषा", "mr": "भाषा"},
    "village_label": {"en": "Village / District / City",
                      "hi": "गाँव / जिला / शहर",
                      "mr": "गाव / जिल्हा / शहर"},
    "get_recommendation": {"en": "Get Recommendation",
                           "hi": "सिफारिश प्राप्त करें",
                           "mr": "शिफारस मिळवा"},
    "assess_flood": {"en": "Assess Flood Risk",
                     "hi": "बाढ़ जोखिम का मूल्यांकन करें",
                     "mr": "पूर धोका तपासा"},
    "assess_landslide": {"en": "Assess Landslide Risk",
                         "hi": "भूस्खलन जोखिम का मूल्यांकन करें",
                         "mr": "दरडी धोका तपासा"},
    "assess_drought": {"en": "Assess Drought Risk",
                       "hi": "सूखा जोखिम का मूल्यांकन करें",
                       "mr": "दुष्काळ धोका तपासा"},
    "assess_cloudburst": {"en": "Detect Cloudburst Risk",
                          "hi": "बादल फटने का जोखिम पता करें",
                          "mr": "ढगफुटीचा धोका तपासा"},
    "run_all": {"en": "Run All Modules",
                "hi": "सभी मॉड्यूल चलाएं",
                "mr": "सर्व मॉड्यूल चालवा"},
    "visual_analysis": {"en": "Visual Analysis",
                        "hi": "दृश्य विश्लेषण",
                        "mr": "दृश्य विश्लेषण"},
    "why_assessment": {"en": "Why this assessment",
                       "hi": "यह मूल्यांकन क्यों",
                       "mr": "हे मूल्यांकन का"},
    "why_decision": {"en": "Why this decision",
                     "hi": "यह निर्णय क्यों",
                     "mr": "हा निर्णय का"},
    "advisory_note": {"en": "Advisory only. Confirm with local conditions.",
                      "hi": "केवल सलाह। स्थानीय परिस्थितियों से पुष्टि करें।",
                      "mr": "फक्त सल्ला. स्थानिक परिस्थितीशी पुष्टी करा."},
    "reasoning_note": {
        "en": "Detailed reasoning is provided in English for technical accuracy.",
        "hi": "तकनीकी सटीकता के लिए विस्तृत कारण अंग्रेजी में दिया गया है।",
        "mr": "तांत्रिक अचूकतेसाठी सविस्तर कारण इंग्रजीत दिले आहे."},

    # ---- Home ----
    "home_title": {"en": "EnvPredict", "hi": "EnvPredict", "mr": "EnvPredict"},
    "home_subtitle": {
        "en": "A region-agnostic platform for environmental prediction.",
        "hi": "पर्यावरण पूर्वानुमान के लिए एक क्षेत्र-निरपेक्ष मंच।",
        "mr": "पर्यावरण अंदाजासाठी एक प्रदेश-निरपेक्ष मंच."},
    "module_crop": {"en": "Crop Advisory", "hi": "फसल सलाह", "mr": "पीक सल्ला"},
    "module_flood": {"en": "Flood Risk", "hi": "बाढ़ जोखिम", "mr": "पूर धोका"},
    "module_landslide": {"en": "Landslide", "hi": "भूस्खलन", "mr": "दरडी"},
    "module_drought": {"en": "Drought", "hi": "सूखा", "mr": "दुष्काळ"},
    "module_cloudburst": {"en": "Cloudburst", "hi": "बादल फटना", "mr": "ढगफुटी"},
    "module_dashboard": {"en": "Dashboard", "hi": "डैशबोर्ड", "mr": "डॅशबोर्ड"},

    # ---- Home card descriptions ----
    "desc_crop": {"en": "FAO-56 water balance, 23 crops",
                  "hi": "FAO-56 जल संतुलन, 23 फसलें",
                  "mr": "FAO-56 जल संतुलन, 23 पिके"},
    "desc_flood": {"en": "GEV return periods + GloFAS discharge",
                   "hi": "GEV पुनरावृत्ति काल + GloFAS निर्वहन",
                   "mr": "GEV पुनरावृत्ती कालावधी + GloFAS विसर्ग"},
    "desc_landslide": {"en": "Caine thresholds + 5-day antecedent",
                       "hi": "Caine सीमा + 5-दिन पूर्व वर्षा",
                       "mr": "Caine मर्यादा + 5-दिवस पूर्व पाऊस"},
    "desc_drought": {"en": "Multi-scale SPEI + rainfall deficit",
                     "hi": "बहु-स्तरीय SPEI + वर्षा कमी",
                     "mr": "बहु-स्तरीय SPEI + पाऊस तूट"},
    "desc_cloudburst": {"en": "CAPE + lifted index (Beta)",
                        "hi": "CAPE + लिफ्टेड इंडेक्स (बीटा)",
                        "mr": "CAPE + लिफ्टेड इंडेक्स (बीटा)"},
    "desc_dashboard": {"en": "Run all modules at once",
                       "hi": "सभी मॉड्यूल एक साथ चलाएं",
                       "mr": "सर्व मॉड्यूल एकत्र चालवा"},

    # ---- Page titles ----
    "crop_title": {"en": "Crop Advisory", "hi": "फसल सलाह", "mr": "पीक सल्ला"},
    "crop_subtitle": {"en": "FAO-56 water balance with field-level factors",
                      "hi": "खेत-स्तरीय कारकों के साथ FAO-56 जल संतुलन",
                      "mr": "शेत-स्तरीय घटकांसह FAO-56 जल संतुलन"},
    "flood_title": {"en": "Flood Risk", "hi": "बाढ़ जोखिम", "mr": "पूर धोका"},
    "flood_subtitle": {"en": "GEV return periods + river discharge + moisture",
                       "hi": "GEV पुनरावृत्ति काल + नदी निर्वहन + नमी",
                       "mr": "GEV पुनरावृत्ती कालावधी + नदी विसर्ग + आर्द्रता"},
    "landslide_title": {"en": "Landslide Susceptibility",
                        "hi": "भूस्खलन संवेदनशीलता",
                        "mr": "दरडी संवेदनशीलता"},
    "landslide_subtitle": {"en": "Caine threshold + 5-day accumulation + geology",
                           "hi": "Caine सीमा + 5-दिन संचय + भूविज्ञान",
                           "mr": "Caine मर्यादा + 5-दिवस साठा + भूगर्भशास्त्र"},
    "drought_title": {"en": "Drought Onset", "hi": "सूखा शुरुआत", "mr": "दुष्काळ सुरुवात"},
    "drought_subtitle": {"en": "Multi-scale SPEI with 30-year baseline",
                         "hi": "30-वर्षीय आधार के साथ बहु-स्तरीय SPEI",
                         "mr": "30-वर्षीय आधारासह बहु-स्तरीय SPEI"},
    "cloudburst_title": {"en": "Cloudburst Detection (Beta)",
                         "hi": "बादल फटना पहचान (बीटा)",
                         "mr": "ढगफुटी ओळख (बीटा)"},
    "cloudburst_subtitle": {"en": "Convective indicators + hourly risk scoring",
                            "hi": "संवहनीय संकेतक + प्रति घंटा जोखिम स्कोरिंग",
                            "mr": "संवहनीय निर्देशक + तासाभर जोखीम गुण"},

    # ---- Form labels ----
    "crop_label": {"en": "Crop", "hi": "फसल", "mr": "पीक"},
    "stage_label": {"en": "Stage", "hi": "अवस्था", "mr": "अवस्था"},
    "irrigation_label": {"en": "Irrigation", "hi": "सिंचाई", "mr": "सिंचन"},
    "irrigation_mm_label": {"en": "Weekly irrigation (mm)",
                            "hi": "साप्ताहिक सिंचाई (मिमी)",
                            "mr": "साप्ताहिक सिंचन (मिमी)"},
    "soil_depth_label": {"en": "Soil depth", "hi": "मिट्टी की गहराई",
                         "mr": "मातीची खोली"},
    "groundwater_label": {"en": "Groundwater table",
                          "hi": "भूजल स्तर", "mr": "भूजल पातळी"},
    "fertilizer_label": {"en": "Fertilizer level",
                         "hi": "उर्वरक स्तर", "mr": "खत पातळी"},
    "water_body_label": {"en": "Distance to water body (m)",
                         "hi": "जल निकाय से दूरी (मी)",
                         "mr": "जलस्रोतापासून अंतर (मी)"},
    "horizon_label": {"en": "Horizon", "hi": "समय सीमा", "mr": "कालावधी"},

    # ---- Metric names ----
    "m_7day_rain": {"en": "7-day rain", "hi": "7-दिन वर्षा", "mr": "7-दिवस पाऊस"},
    "m_irrigation": {"en": "Irrigation", "hi": "सिंचाई", "mr": "सिंचन"},
    "m_etc": {"en": "ETc (crop use)", "hi": "ETc (फसल उपयोग)", "mr": "ETc (पीक वापर)"},
    "m_water_balance": {"en": "Water balance", "hi": "जल संतुलन", "mr": "जल संतुलन"},
    "m_groundwater": {"en": "Groundwater", "hi": "भूजल", "mr": "भूजल"},
    "m_rainfall": {"en": "Rainfall", "hi": "वर्षा", "mr": "पाऊस"},
    "m_return_period": {"en": "Return period", "hi": "पुनरावृत्ति काल",
                        "mr": "पुनरावृत्ती कालावधी"},
    "m_discharge": {"en": "River discharge", "hi": "नदी निर्वहन",
                    "mr": "नदी विसर्ग"},
    "m_soil_moisture": {"en": "Soil moisture", "hi": "मिट्टी की नमी",
                        "mr": "मातीची आर्द्रता"},
    "m_24h_rain": {"en": "24h rain", "hi": "24 घंटे वर्षा", "mr": "24 तास पाऊस"},
    "m_5day_rain": {"en": "5-day rain", "hi": "5-दिन वर्षा", "mr": "5-दिवस पाऊस"},
    "m_slope": {"en": "Slope", "hi": "ढलान", "mr": "उतार"},
    "m_bedrock": {"en": "Bedrock", "hi": "आधारशिला", "mr": "पायाभूत शिला"},
    "m_spei3": {"en": "SPEI-3", "hi": "SPEI-3", "mr": "SPEI-3"},
    "m_spei6": {"en": "SPEI-6", "hi": "SPEI-6", "mr": "SPEI-6"},
    "m_spei12": {"en": "SPEI-12", "hi": "SPEI-12", "mr": "SPEI-12"},
    "m_rain_deficit": {"en": "Rain deficit", "hi": "वर्षा कमी", "mr": "पाऊस तूट"},
    "m_peak_score": {"en": "Peak score", "hi": "चरम स्कोर", "mr": "शिखर गुण"},
    "m_peak_rain": {"en": "Peak rain", "hi": "चरम वर्षा", "mr": "शिखर पाऊस"},
    "m_elevation": {"en": "Elevation", "hi": "ऊंचाई", "mr": "उंची"},
    "m_status": {"en": "Status", "hi": "स्थिति", "mr": "स्थिती"},

    # ---- Dropdown options ----
    "opt_crop_wheat": {"en": "Wheat", "hi": "गेहूँ", "mr": "गहू"},
    "opt_crop_rice": {"en": "Rice", "hi": "चावल", "mr": "भात"},
    "opt_crop_maize": {"en": "Maize", "hi": "मक्का", "mr": "मका"},
    "opt_crop_barley": {"en": "Barley", "hi": "जौ", "mr": "जव"},
    "opt_crop_sorghum": {"en": "Sorghum", "hi": "ज्वार", "mr": "ज्वारी"},
    "opt_crop_pearl_millet": {"en": "Pearl Millet", "hi": "बाजरा", "mr": "बाजरी"},
    "opt_crop_finger_millet": {"en": "Finger Millet", "hi": "रागी", "mr": "नाचणी"},
    "opt_crop_chickpea": {"en": "Chickpea", "hi": "चना", "mr": "हरभरा"},
    "opt_crop_pigeon_pea": {"en": "Pigeon Pea", "hi": "अरहर", "mr": "तूर"},
    "opt_crop_lentil": {"en": "Lentil", "hi": "मसूर", "mr": "मसूर"},
    "opt_crop_mung_bean": {"en": "Mung Bean", "hi": "मूंग", "mr": "मूग"},
    "opt_crop_black_gram": {"en": "Black Gram", "hi": "उड़द", "mr": "उडीद"},
    "opt_crop_mustard": {"en": "Mustard", "hi": "सरसों", "mr": "मोहरी"},
    "opt_crop_groundnut": {"en": "Groundnut", "hi": "मूंगफली", "mr": "भुईमूग"},
    "opt_crop_sunflower": {"en": "Sunflower", "hi": "सूरजमुखी", "mr": "सूर्यफूल"},
    "opt_crop_soybean": {"en": "Soybean", "hi": "सोयाबीन", "mr": "सोयाबीन"},
    "opt_crop_sesame": {"en": "Sesame", "hi": "तिल", "mr": "तीळ"},
    "opt_crop_cotton": {"en": "Cotton", "hi": "कपास", "mr": "कापूस"},
    "opt_crop_sugarcane": {"en": "Sugarcane", "hi": "गन्ना", "mr": "ऊस"},
    "opt_crop_jute": {"en": "Jute", "hi": "जूट", "mr": "ज्यूट"},
    "opt_crop_potato": {"en": "Potato", "hi": "आलू", "mr": "बटाटा"},
    "opt_crop_tomato": {"en": "Tomato", "hi": "टमाटर", "mr": "टोमॅटो"},
    "opt_crop_onion": {"en": "Onion", "hi": "प्याज", "mr": "कांदा"},

    "opt_stage_sowing": {"en": "Sowing", "hi": "बुवाई", "mr": "पेरणी"},
    "opt_stage_vegetative": {"en": "Vegetative", "hi": "वानस्पतिक", "mr": "वाढीची अवस्था"},
    "opt_stage_flowering": {"en": "Flowering", "hi": "फूल आना", "mr": "फुलोरा"},

    "opt_irr_no": {"en": "No", "hi": "नहीं", "mr": "नाही"},
    "opt_irr_sometimes": {"en": "Sometimes", "hi": "कभी-कभी", "mr": "कधीकधी"},
    "opt_irr_yes": {"en": "Yes, reliable", "hi": "हाँ, विश्वसनीय", "mr": "होय, विश्वसनीय"},

    "opt_soil_shallow": {"en": "Shallow (<30 cm)", "hi": "उथली (<30 सेमी)", "mr": "उथळ (<30 सेमी)"},
    "opt_soil_medium": {"en": "Medium (30 cm – 1 m)", "hi": "मध्यम (30 सेमी – 1 मी)", "mr": "मध्यम (30 सेमी – 1 मी)"},
    "opt_soil_deep": {"en": "Deep (>1 m)", "hi": "गहरी (>1 मी)", "mr": "खोल (>1 मी)"},

    "opt_gw_auto": {"en": "Auto", "hi": "स्वतः", "mr": "स्वयंचलित"},
    "opt_gw_shallow": {"en": "Shallow (<5 m)", "hi": "उथला (<5 मी)", "mr": "उथळ (<5 मी)"},
    "opt_gw_medium": {"en": "Medium (5–15 m)", "hi": "मध्यम (5–15 मी)", "mr": "मध्यम (5–15 मी)"},
    "opt_gw_deep": {"en": "Deep (>15 m)", "hi": "गहरा (>15 मी)", "mr": "खोल (>15 मी)"},

    "opt_fert_none": {"en": "None", "hi": "कोई नहीं", "mr": "काहीही नाही"},
    "opt_fert_low": {"en": "Low", "hi": "कम", "mr": "कमी"},
    "opt_fert_optimal": {"en": "Optimal", "hi": "इष्टतम", "mr": "इष्टतम"},
    "opt_fert_high": {"en": "High", "hi": "उच्च", "mr": "उच्च"},

    "opt_horizon_24h": {"en": "Next 24 Hours", "hi": "अगले 24 घंटे", "mr": "पुढील 24 तास"},
    "opt_horizon_72h": {"en": "Next 72 Hours", "hi": "अगले 72 घंटे", "mr": "पुढील 72 तास"},
    "opt_horizon_7d": {"en": "Next 7 Days", "hi": "अगले 7 दिन", "mr": "पुढील 7 दिवस"},

    # ---- Risk level banners ----
    "lvl_sow_now": {"en": "SOW NOW", "hi": "अभी बोएं", "mr": "आता पेरा"},
    "lvl_wait": {"en": "WAIT", "hi": "प्रतीक्षा करें", "mr": "थांबा"},
    "lvl_wait_3days": {"en": "WAIT 3 DAYS", "hi": "3 दिन प्रतीक्षा करें", "mr": "3 दिवस थांबा"},
    "lvl_irrigate": {"en": "IRRIGATE", "hi": "सिंचाई करें", "mr": "सिंचन करा"},
    "lvl_low": {"en": "LOW", "hi": "कम", "mr": "कमी"},
    "lvl_moderate": {"en": "MODERATE", "hi": "मध्यम", "mr": "मध्यम"},
    "lvl_high": {"en": "HIGH", "hi": "उच्च", "mr": "उच्च"},
    "lvl_extreme": {"en": "EXTREME", "hi": "अत्यधिक", "mr": "अत्यंत"},
    "lvl_normal": {"en": "NORMAL", "hi": "सामान्य", "mr": "सामान्य"},
    "lvl_wet": {"en": "WET", "hi": "आर्द्र", "mr": "ओलसर"},
    "lvl_very_wet": {"en": "VERY WET", "hi": "बहुत आर्द्र", "mr": "खूप ओलसर"},
    "lvl_mod_dry": {"en": "MODERATELY DRY", "hi": "मध्यम शुष्क", "mr": "मध्यम कोरडे"},
    "lvl_sev_dry": {"en": "SEVERELY DRY", "hi": "गंभीर शुष्क", "mr": "तीव्र कोरडे"},
    "lvl_ext_dry": {"en": "EXTREMELY DRY", "hi": "अत्यधिक शुष्क", "mr": "अत्यंत कोरडे"},
    "lvl_error": {"en": "ERROR", "hi": "त्रुटि", "mr": "त्रुटी"},

    # ---- Chart titles ----
    "chart_water_balance": {
        "en": "Cumulative water balance over 7 days",
        "hi": "7 दिनों में संचयी जल संतुलन",
        "mr": "7 दिवसांतील एकत्रित जल संतुलन"},
    "chart_water_supply": {
        "en": "Water supply vs crop demand",
        "hi": "जल आपूर्ति बनाम फसल मांग",
        "mr": "पाणी पुरवठा विरुद्ध पीक मागणी"},
    "chart_spei_scales": {
        "en": "Drought intensity across timescales",
        "hi": "समय-मापक्रमों में सूखा तीव्रता",
        "mr": "कालावधीनुसार दुष्काळ तीव्रता"},
    "chart_rain_vs_normal": {
        "en": "Last 12 months vs 30-year normal",
        "hi": "पिछले 12 महीने बनाम 30-वर्षीय सामान्य",
        "mr": "गेल्या 12 महिने विरुद्ध 30-वर्षीय सामान्य"},
    "chart_water_time": {
        "en": "Monthly water balance (rainfall − ET)",
        "hi": "मासिक जल संतुलन (वर्षा − वाष्पीकरण)",
        "mr": "मासिक जल संतुलन (पाऊस − बाष्पीभवन)"},
    "chart_flood_rain": {
        "en": "Rainfall forecast vs 5-year return level",
        "hi": "वर्षा पूर्वानुमान बनाम 5-वर्षीय स्तर",
        "mr": "पाऊस अंदाज विरुद्ध 5-वर्षीय पातळी"},
    "chart_flood_discharge": {
        "en": "River discharge (GloFAS)",
        "hi": "नदी निर्वहन (GloFAS)",
        "mr": "नदी विसर्ग (GloFAS)"},
    "chart_landslide_caine": {
        "en": "Rainfall intensity–duration threshold",
        "hi": "वर्षा तीव्रता–अवधि सीमा",
        "mr": "पाऊस तीव्रता–कालावधी मर्यादा"},
    "chart_landslide_5day": {
        "en": "5-day rainfall accumulation",
        "hi": "5-दिन वर्षा संचय",
        "mr": "5-दिवस पाऊस साठा"},
    "chart_cloudburst_hourly": {
        "en": "Hourly cloudburst risk (7-day)",
        "hi": "प्रति घंटा बादल फटना जोखिम",
        "mr": "तासाभर ढगफुटी धोका"},

    # ---- Chart legends ----
    "leg_cum_rain": {"en": "Cumulative rain", "hi": "संचयी वर्षा", "mr": "एकत्रित पाऊस"},
    "leg_cum_etc": {"en": "Cumulative crop use (ETc)", "hi": "संचयी फसल उपयोग", "mr": "एकत्रित पीक वापर"},
    "leg_net_balance": {"en": "Net balance", "hi": "शुद्ध संतुलन", "mr": "निव्वळ संतुलन"},
    "leg_crop_need": {"en": "Crop need (ETc)", "hi": "फसल आवश्यकता", "mr": "पीक गरज"},
    "leg_irrigation": {"en": "Irrigation", "hi": "सिंचाई", "mr": "सिंचन"},
    "leg_rain": {"en": "Rain", "hi": "वर्षा", "mr": "पाऊस"},
    "leg_rainfall": {"en": "Forecast rainfall", "hi": "पूर्वानुमानित वर्षा", "mr": "अंदाजित पाऊस"},
    "leg_actual": {"en": "Actual rainfall", "hi": "वास्तविक वर्षा", "mr": "प्रत्यक्ष पाऊस"},
    "leg_normal": {"en": "Normal (30-yr median)", "hi": "सामान्य (30-वर्षीय औसत)", "mr": "सामान्य (30-वर्षीय मध्यक)"},
    "leg_measured": {"en": "Measured", "hi": "मापित", "mr": "मोजमाप"},
}


def t(key, **kwargs):
    """Translate a key into the current language."""
    lang = st.session_state.get("lang", "en")
    entry = TRANSLATIONS.get(key)
    if not entry:
        return key
    text = entry.get(lang, entry.get("en", key))
    if kwargs:
        try:
            text = text.format(**kwargs)
        except Exception:
            pass
    return text


def language_selector():
    """Sidebar language selector. Call this on every page."""
    lang = st.session_state.get("lang", "en")
    options = list(LANGUAGES.keys())
    labels = [LANGUAGES[k] for k in options]
    idx = options.index(lang) if lang in options else 0

    choice = st.sidebar.selectbox(
        "🌐 " + t("lang_selector"),
        range(len(options)),
        format_func=lambda i: labels[i],
        index=idx,
        key="lang_choice_global",
    )
    new_lang = options[choice]
    if new_lang != lang:
        st.session_state["lang"] = new_lang
        st.rerun()


def translate_level(level):
    """Map an English risk level to the current language."""
    key_map = {
        "SOW NOW": "lvl_sow_now",
        "WAIT": "lvl_wait",
        "WAIT 3 DAYS": "lvl_wait_3days",
        "IRRIGATE": "lvl_irrigate",
        "LOW": "lvl_low",
        "MODERATE": "lvl_moderate",
        "HIGH": "lvl_high",
        "EXTREME": "lvl_extreme",
        "NORMAL": "lvl_normal",
        "WET": "lvl_wet",
        "VERY WET": "lvl_very_wet",
        "MODERATELY DRY": "lvl_mod_dry",
        "SEVERELY DRY": "lvl_sev_dry",
        "EXTREMELY DRY": "lvl_ext_dry",
        "ERROR": "lvl_error",
    }
    key = key_map.get(level)
    return t(key) if key else level