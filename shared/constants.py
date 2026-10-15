"""All constants: crop data, thresholds, colors."""

# ---- Crop Coefficients (FAO-56) ----
CROP_COEFFICIENTS = {
    "wheat":        {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.15},
    "rice":         {"sowing": 1.05, "vegetative": 1.10, "flowering": 1.20},
    "maize":        {"sowing": 0.30, "vegetative": 0.80, "flowering": 1.20},
    "barley":       {"sowing": 0.30, "vegetative": 0.80, "flowering": 1.15},
    "sorghum":      {"sowing": 0.35, "vegetative": 0.80, "flowering": 1.10},
    "pearl_millet": {"sowing": 0.30, "vegetative": 0.75, "flowering": 1.00},
    "finger_millet":{"sowing": 0.30, "vegetative": 0.75, "flowering": 1.00},
    "chickpea":     {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.15},
    "pigeon_pea":   {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.15},
    "lentil":       {"sowing": 0.40, "vegetative": 0.75, "flowering": 1.10},
    "mung_bean":    {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.05},
    "black_gram":   {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.05},
    "mustard":      {"sowing": 0.35, "vegetative": 0.75, "flowering": 1.10},
    "groundnut":    {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.15},
    "sunflower":    {"sowing": 0.35, "vegetative": 0.80, "flowering": 1.15},
    "soybean":      {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.15},
    "sesame":       {"sowing": 0.35, "vegetative": 0.75, "flowering": 1.10},
    "cotton":       {"sowing": 0.35, "vegetative": 0.80, "flowering": 1.15},
    "sugarcane":    {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.25},
    "jute":         {"sowing": 0.35, "vegetative": 0.80, "flowering": 1.15},
    "potato":       {"sowing": 0.45, "vegetative": 0.80, "flowering": 1.15},
    "tomato":       {"sowing": 0.45, "vegetative": 0.80, "flowering": 1.15},
    "onion":        {"sowing": 0.50, "vegetative": 0.80, "flowering": 1.05},
}

MIN_SOIL_MOISTURE = {
    "wheat": 0.15, "rice": 0.25, "maize": 0.18, "barley": 0.14,
    "sorghum": 0.16, "pearl_millet": 0.13, "finger_millet": 0.14,
    "chickpea": 0.17, "pigeon_pea": 0.17, "lentil": 0.15,
    "mung_bean": 0.18, "black_gram": 0.18,
    "mustard": 0.14, "groundnut": 0.16, "sunflower": 0.16,
    "soybean": 0.20, "sesame": 0.13,
    "cotton": 0.20, "sugarcane": 0.22, "jute": 0.22,
    "potato": 0.20, "tomato": 0.22, "onion": 0.18,
}

# ---- Risk level colors (badges) ----
LEVEL_COLORS = {
    "LOW": "#2e7d32",
    "MODERATE": "#f9a825",
    "MODERATELY DRY": "#f9a825",
    "HIGH": "#ef6c00",
    "SEVERELY DRY": "#ef6c00",
    "EXTREME": "#c62828",
    "EXTREMELY DRY": "#c62828",
    "ERROR": "#616161",
    "SOW NOW": "#2e7d32",
    "WAIT": "#ef6c00",
    "WAIT 3 DAYS": "#f9a825",
    "IRRIGATE": "#1976d2",
    "NORMAL": "#2e7d32",
    "WET": "#1976d2",
    "VERY WET": "#0d47a1",
}