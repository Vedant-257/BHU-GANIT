"""All external API calls. Region-aware rainfall router + retry logic."""

import time
import math
import requests
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime, timedelta

# ============================================================
# CORE HTTP HELPER
# ============================================================
def _retry_get(url, params, timeout=10, attempts=2):
    """GET with retries and exponential backoff."""
    last_err = None
    for i in range(attempts):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            last_err = e
            if i < attempts - 1:
                time.sleep(1)
    raise last_err

# ============================================================
# GEOCODING
# ============================================================
@st.cache_data(ttl=3600)
def geocode(name):
    try:
        headers = {"User-Agent": "EnvPredict/1.0 (vedantjadhav2514@gmail.com)"}
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": name, "format": "json", "limit": 1, "addressdetails": 1},
            headers=headers, timeout=10,
        )
        r.raise_for_status()
        results = r.json()
        if results:
            res = results[0]
            address = res.get("address", {})
            return {
                "name": (address.get("village") or address.get("hamlet") or address.get("town") or address.get("city") or res.get("display_name", "").split(",")[0]),
                "country": address.get("country", ""),
                "admin": (address.get("state_district") or address.get("county") or address.get("state", "")),
                "lat": float(res["lat"]),
                "lon": float(res["lon"]),
                "source": "Nominatim (OSM)",
                "display": res.get("display_name", name),
            }
    except Exception:
        pass

    try:
        data = _retry_get(
            "https://geocoding-api.open-meteo.com/v1/search",
            {"name": name, "count": 1, "language": "en"}, timeout=10,
        )
        if not data.get("results"):
            return None
        res = data["results"][0]
        return {
            "name": res["name"], "country": res.get("country", ""),
            "admin": res.get("admin1", ""), "lat": res["latitude"],
            "lon": res["longitude"], "source": "Open-Meteo",
            "display": f"{res['name']}, {res.get('admin1', '')}, {res.get('country', '')}",
        }
    except Exception:
        return None

# ============================================================
# FORECAST (Reduced payload for speed)
# ============================================================
@st.cache_data(ttl=3600)
def get_forecast(lat, lon, days=7, past_days=30):
    return _retry_get(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": lat, "longitude": lon,
            "daily": "precipitation_sum,et0_fao_evapotranspiration_sum",
            "hourly": "soil_moisture_0_to_1cm",
            "timezone": "auto", "forecast_days": days, "past_days": past_days,
        }, timeout=10,
    )

# ============================================================
# HISTORICAL WATER BALANCE
# ============================================================
@st.cache_data(ttl=3600)
def get_historical_water_balance(lat, lon, years=30):
    end = datetime.now() - timedelta(days=7)
    start = end - timedelta(days=365 * years)
    data = _retry_get(
        "https://archive-api.open-meteo.com/v1/archive",
        {
            "latitude": lat, "longitude": lon,
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": end.strftime("%Y-%m-%d"),
            "daily": "precipitation_sum,et0_fao_evapotranspiration_sum",
            "timezone": "auto",
        }, timeout=60,
    )
    return pd.DataFrame({
        "date": pd.to_datetime(data["daily"]["time"]),
        "P": data["daily"]["precipitation_sum"],
        "ET0": data["daily"]["et0_fao_evapotranspiration_sum"],
    }).dropna()

# ============================================================
# HISTORICAL RAINFALL (for GEV)
# ============================================================
@st.cache_data(ttl=3600)
def get_historical_rainfall(lat, lon, years=20):
    end = datetime.now() - timedelta(days=7)
    start = end - timedelta(days=365 * years)
    data = _retry_get(
        "https://archive-api.open-meteo.com/v1/archive",
        {
            "latitude": lat, "longitude": lon,
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": end.strftime("%Y-%m-%d"),
            "daily": "precipitation_sum", "timezone": "auto",
        }, timeout=60,
    )
    return pd.DataFrame({
        "date": pd.to_datetime(data["daily"]["time"]),
        "P": data["daily"]["precipitation_sum"],
    }).dropna()

# ============================================================
# RIVER DISCHARGE
# ============================================================
@st.cache_data(ttl=3600)
def get_river_discharge(lat, lon, past_days=30, forecast_days=7):
    return _retry_get(
        "https://flood-api.open-meteo.com/v1/flood",
        {
            "latitude": lat, "longitude": lon, "daily": "river_discharge",
            "past_days": past_days, "forecast_days": forecast_days, "timezone": "auto",
        }, timeout=20,
    )

# ============================================================
# SOIL TEXTURE (Aggressive timeout for speed)
# ============================================================
@st.cache_data(ttl=3600)
def get_soil_texture(lat, lon):
    result = {"clay": None, "sand": None, "silt": None}
    try:
        # Only fetch clay (the most important for water retention)
        # Timeout aggressively after 3 seconds.
        d = _retry_get(
            "https://rest.isric.org/soilgrids/v2.0/properties/query",
            {"lat": lat, "lon": lon, "property": "clay", "depth": "0-30cm", "value": "mean"},
            timeout=3, attempts=1, 
        )
        v = d["properties"]["layers"][0]["depths"][0]["values"]["mean"]
        result["clay"] = round(v / 10, 1)
    except Exception:
        pass # If it fails or times out, just return None and move on instantly
    return result

# ============================================================
# ELEVATION & SLOPE
# ============================================================
@st.cache_data(ttl=3600)
def get_elevation_slope(lat, lon):
    def elev_at(la, lo):
        d = _retry_get("https://api.open-meteo.com/v1/elevation", {"latitude": la, "longitude": lo}, timeout=10, attempts=1)
        return d["elevation"][0]

    dlat = 0.0045
    dlon = 0.0045 / max(0.1, abs(math.cos(math.radians(lat))))
    try:
        center = elev_at(lat, lon)
        n = elev_at(lat + dlat, lon)
        s = elev_at(lat - dlat, lon)
        e = elev_at(lat, lon + dlon)
        w = elev_at(lat, lon - dlon)
    except Exception:
        return {"elevation_m": None, "slope_deg": 0.0}

    dz_dy = (n - s) / 1000.0
    dz_dx = (e - w) / 1000.0
    slope = math.degrees(math.atan(math.sqrt(dz_dx ** 2 + dz_dy ** 2)))
    return {"elevation_m": center, "slope_deg": round(slope, 2)}

# ============================================================
# LITHOLOGY
# ============================================================
@st.cache_data(ttl=3600)
def get_lithology(lat, lon):
    try:
        data = _retry_get("https://macrostrat.org/api/v2/units", {"lat": lat, "lng": lon, "format": "json"}, timeout=10, attempts=1)
        units = data.get("data", [])
        if not units:
            return {"lithology": "Unknown", "unit_name": None, "susceptibility": 2.0, "source": "Macrostrat (no data)"}
        unit = units[0]
        lith = (unit.get("lith") or unit.get("lithology") or "").lower()
        name = unit.get("strat_name") or unit.get("unit_name")
        return {"lithology": lith or "Unknown", "unit_name": name, "susceptibility": _lith_susceptibility(lith), "source": "Macrostrat"}
    except Exception:
        return {"lithology": "Unknown", "unit_name": None, "susceptibility": 2.0, "source": "Macrostrat unavailable"}

def _lith_susceptibility(lith):
    lith = lith.lower()
    for k in ["shale", "slate", "phyllite", "schist", "mudstone", "siltstone", "clay", "alluvium", "colluvium", "loess"]:
        if k in lith: return 3.0
    for k in ["sandstone", "limestone", "dolomite", "greywacke", "conglomerate", "breccia", "marble", "gneiss", "volcanic", "tuff", "andesite", "basalt"]:
        if k in lith: return 2.0
    for k in ["granite", "granodiorite", "diorite", "gabbro", "quartzite", "rhyolite", "syenite"]:
        if k in lith: return 1.0
    return 2.0

# ============================================================
# CONVECTIVE FORECAST
# ============================================================
@st.cache_data(ttl=3600)
def get_convective_forecast(lat, lon):
    return _retry_get(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": lat, "longitude": lon,
            "hourly": "precipitation,cape,lifted_index,dewpoint_2m,temperature_2m,relative_humidity_2m",
            "timezone": "auto", "forecast_days": 7,
        }, timeout=20,
    )

# ============================================================
# REGION-AWARE RAINFALL
# ============================================================
@st.cache_data(ttl=3600)
def get_region_rainfall(lat, lon, years=30):
    return _get_open_meteo_rainfall(lat, lon, years)

def _get_open_meteo_rainfall(lat, lon, years=30):
    end = datetime.now() - timedelta(days=7)
    start = end - timedelta(days=365 * years)
    data = _retry_get(
        "https://archive-api.open-meteo.com/v1/archive",
        {"latitude": lat, "longitude": lon, "start_date": start.strftime("%Y-%m-%d"), "end_date": end.strftime("%Y-%m-%d"), "daily": "precipitation_sum", "timezone": "auto"},
        timeout=60,
    )
    return pd.DataFrame({"date": pd.to_datetime(data["daily"]["time"]), "P": data["daily"]["precipitation_sum"]}).dropna()

def is_in_india(lat, lon):
    return (8.0 <= lat <= 37.5) and (68.0 <= lon <= 97.5)