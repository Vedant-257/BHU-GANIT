"""All external API calls."""

import time
import math
import requests
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime, timedelta

# Global session for connection pooling
_session = requests.Session()

def _retry_get(url, params, timeout=5, attempts=3): 
    last_err = None
    for i in range(attempts):
        try:
            r = _session.get(url, params=params, timeout=timeout)
            
            # If we hit rate limit (429), wait and try again
            if r.status_code == 429:
                time.sleep(2) # wait 2 seconds
                continue
                
            r.raise_for_status()
            return r.json()
        except Exception as e:
            last_err = e
            if i < attempts - 1:
                time.sleep(1)
    raise last_err

@st.cache_data(ttl=3600)
def geocode(name):
    try:
        data = _retry_get(
            "https://geocoding-api.open-meteo.com/v1/search",
            {"name": name, "count": 1, "language": "en"}, timeout=3,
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

@st.cache_data(ttl=3600)
def get_forecast(lat, lon, days=7, past_days=1): 
    return _retry_get(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": lat, "longitude": lon,
            "daily": "precipitation_sum,et0_fao_evapotranspiration_sum",
            "hourly": "soil_moisture_0_to_1cm",
            "timezone": "auto", "forecast_days": days, "past_days": past_days,
        }, timeout=5,
    )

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
        }, timeout=15,
    )
    return pd.DataFrame({
        "date": pd.to_datetime(data["daily"]["time"]),
        "P": data["daily"]["precipitation_sum"],
        "ET0": data["daily"]["et0_fao_evapotranspiration_sum"],
    }).dropna()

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
        }, timeout=15,
    )
    return pd.DataFrame({
        "date": pd.to_datetime(data["daily"]["time"]),
        "P": data["daily"]["precipitation_sum"],
    }).dropna()

@st.cache_data(ttl=3600)
def get_river_discharge(lat, lon, past_days=30, forecast_days=7):
    return _retry_get(
        "https://flood-api.open-meteo.com/v1/flood",
        {
            "latitude": lat, "longitude": lon, "daily": "river_discharge",
            "past_days": past_days, "forecast_days": forecast_days, "timezone": "auto",
        }, timeout=10,
    )

@st.cache_data(ttl=3600)
def get_soil_texture(lat, lon):
    return {"clay": 25.0, "sand": 45.0, "silt": 30.0}

@st.cache_data(ttl=3600)
def get_elevation_slope(lat, lon):
    # We calculate the coordinates of the 5 points we need
    dlat = 0.0045
    dlon = 0.0045 / max(0.1, abs(math.cos(math.radians(lat))))
    
    lats = [lat, lat + dlat, lat - dlat, lat, lat]
    lons = [lon, lon, lon, lon + dlon, lon - dlon]
    
    # Open-Meteo allows comma-separated lists for batch requests!
    lats_str = ",".join(str(x) for x in lats)
    lons_str = ",".join(str(x) for x in lons)

    try:
        # ONE single API call for all 5 points
        d = _retry_get("https://api.open-meteo.com/v1/elevation", {"latitude": lats_str, "longitude": lons_str}, timeout=5)
        elevations = d["elevation"]
        
        center = elevations[0]
        n = elevations[1]
        s = elevations[2]
        e = elevations[3]
        w = elevations[4]
    except Exception:
        return {"elevation_m": None, "slope_deg": 0.0}
        
    dz_dy = (n - s) / 1000.0
    dz_dx = (e - w) / 1000.0
    slope = math.degrees(math.atan(math.sqrt(dz_dx ** 2 + dz_dy ** 2)))
    return {"elevation_m": center, "slope_deg": round(slope, 2)}

@st.cache_data(ttl=3600)
def get_lithology(lat, lon):
    try:
        data = _retry_get("https://macrostrat.org/api/v2/units", {"lat": lat, "lng": lon, "format": "json"}, timeout=3)
        units = data.get("data", [])
        if not units:
            return {"lithology": "Unknown", "unit_name": None, "susceptibility": 2.0, "source": "Macrostrat"}
        unit = units[0]
        lith = (unit.get("lith") or unit.get("lithology") or "").lower()
        name = unit.get("strat_name") or unit.get("unit_name")
        return {"lithology": lith or "Unknown", "unit_name": name, "susceptibility": _lith_susceptibility(lith), "source": "Macrostrat"}
    except Exception:
        return {"lithology": "Unknown", "unit_name": None, "susceptibility": 2.0, "source": "Macrostrat"}

def _lith_susceptibility(lith):
    lith = lith.lower()
    if any(k in lith for k in ["shale", "slate", "phyllite", "schist", "mudstone", "siltstone", "clay", "alluvium", "colluvium", "loess"]): return 3.0
    if any(k in lith for k in ["sandstone", "limestone", "dolomite", "greywacke", "conglomerate", "breccia", "marble", "gneiss", "volcanic", "tuff", "andesite", "basalt"]): return 2.0
    if any(k in lith for k in ["granite", "granodiorite", "diorite", "gabbro", "quartzite", "rhyolite", "syenite"]): return 1.0
    return 2.0

@st.cache_data(ttl=3600)
def get_convective_forecast(lat, lon):
    return _retry_get(
        "https://api.open-meteo.com/v1/forecast",
        {"latitude": lat, "longitude": lon, "hourly": "precipitation,cape,lifted_index,dewpoint_2m,temperature_2m,relative_humidity_2m", "timezone": "auto", "forecast_days": 7}, timeout=10,
    )

@st.cache_data(ttl=3600)
def get_region_rainfall(lat, lon, years=30):
    end = datetime.now() - timedelta(days=7)
    start = end - timedelta(days=365 * years)
    data = _retry_get(
        "https://archive-api.open-meteo.com/v1/archive",
        {"latitude": lat, "longitude": lon, "start_date": start.strftime("%Y-%m-%d"), "end_date": end.strftime("%Y-%m-%d"), "daily": "precipitation_sum", "timezone": "auto"}, timeout=15,
    )
    return pd.DataFrame({"date": pd.to_datetime(data["daily"]["time"]), "P": data["daily"]["precipitation_sum"]}).dropna()

def is_in_india(lat, lon):
    return (8.0 <= lat <= 37.5) and (68.0 <= lon <= 97.5)