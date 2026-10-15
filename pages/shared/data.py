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
def _retry_get(url, params, timeout=60, attempts=3):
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
                time.sleep(1.5 * (i + 1))
    raise last_err


# ============================================================
# GEOCODING
# ============================================================

def geocode(name):
    """
    Two-tier geocoder:
    1. Nominatim (OpenStreetMap) — knows villages, hamlets, talukas
    2. Open-Meteo fallback — for towns/cities
    """
    # ---- Tier 1: Nominatim (village-aware) ----
    try:
        headers = {"User-Agent": "EnvPredict/1.0 (vedantjadhav2514@gmail.com)"}
        # Prefer native-language results based on selected UI language
        lang = st.session_state.get("lang", "en") if "st" in dir() else "en"
        accept_lang = {"en": "en", "hi": "hi", "mr": "mr-IN"}.get(lang, "en")
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": name,
                "format": "json",
                "limit": 1,
                "addressdetails": 1,
                "accept-language": accept_lang,
            },
            headers=headers,
            timeout=20,
        )

        r.raise_for_status()
        results = r.json()
        if results:
            res = results[0]
            address = res.get("address", {})
            return {
                "name": (address.get("village")
                         or address.get("hamlet")
                         or address.get("town")
                         or address.get("city")
                         or res.get("display_name", "").split(",")[0]),
                "country": address.get("country", ""),
                "admin": (address.get("state_district")
                          or address.get("county")
                          or address.get("state", "")),
                "lat": float(res["lat"]),
                "lon": float(res["lon"]),
                "source": "Nominatim (OSM)",
                "display": res.get("display_name", name),
            }
    except Exception:
        pass

    # ---- Tier 2: Open-Meteo fallback ----
    try:
        data = _retry_get(
            "https://geocoding-api.open-meteo.com/v1/search",
            {"name": name, "count": 1, "language": "en"},
            timeout=30,
        )
        if not data.get("results"):
            return None
        res = data["results"][0]
        return {
            "name": res["name"],
            "country": res.get("country", ""),
            "admin": res.get("admin1", ""),
            "lat": res["latitude"],
            "lon": res["longitude"],
            "source": "Open-Meteo",
            "display": f"{res['name']}, {res.get('admin1', '')}, {res.get('country', '')}",
        }
    except Exception:
        return None

# ============================================================
# FORECAST (weather + soil moisture + ET0)
# ============================================================

def get_forecast(lat, lon, days=7, past_days=92):
    """Forecast + 92 days of past soil moisture at multiple depths."""
    return _retry_get(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": lat, "longitude": lon,
            "daily": "precipitation_sum,et0_fao_evapotranspiration_sum",
            "hourly": (
                "soil_moisture_0_to_1cm,"
                "soil_moisture_7_to_28cm,"
                "soil_moisture_28_to_100cm,"
                "soil_moisture_100_to_255cm"
            ),
            "timezone": "auto",
            "forecast_days": days,
            "past_days": past_days,
        },
        timeout=60,
    )


# ============================================================
# REGION-AWARE RAINFALL ROUTER
# ============================================================
def is_in_india(lat, lon):
    """Check if coordinates fall within India's bounding box."""
    return (8.0 <= lat <= 37.5) and (68.0 <= lon <= 97.5)


def get_region_rainfall(lat, lon, years=30):
    """
    Rainfall fetcher using Open-Meteo (ERA5) archive.
    IMD integration is disabled due to library compatibility issues on
    Python 3.14 — the monsoon ET correction and composite SPEI weighting
    compensate for ERA5's known biases in Indian monsoon regions.
    """
    return _get_open_meteo_rainfall(lat, lon, years)


def _get_imd_rainfall(lat, lon, years=30):
    """
    Fetch rainfall from IMD's gridded dataset (0.25°) via imdlib.
    """
    import imdlib as imd
    from imdlib.core import griddata

    end_year = datetime.now().year - 1
    start_year = end_year - years + 1

    # Download + read IMD rainfall (yearwise)
    data = imd.open_data("rain", start_year, end_year, "yearwise")

    # Nearest grid point index
    idx = griddata.get_index_at_point(data, lat, lon)
    df_x = data.get_xarray()

    # Select nearest grid cell
    cell = df_x.sel(lat=idx[0], lon=idx[1], method="nearest")
    rain_values = cell.values.flatten()

    dates = pd.date_range(
        start=f"{start_year}-01-01",
        periods=len(rain_values),
        freq="D",
    )

    return pd.DataFrame({"date": dates, "P": rain_values}).dropna()


def _get_open_meteo_rainfall(lat, lon, years=30):
    """Fallback: Open-Meteo archive (ERA5)."""
    end = datetime.now() - timedelta(days=7)
    start = end - timedelta(days=365 * years)
    data = _retry_get(
        "https://archive-api.open-meteo.com/v1/archive",
        {
            "latitude": lat, "longitude": lon,
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": end.strftime("%Y-%m-%d"),
            "daily": "precipitation_sum",
            "timezone": "auto",
        },
        timeout=180,
    )
    return pd.DataFrame({
        "date": pd.to_datetime(data["daily"]["time"]),
        "P": data["daily"]["precipitation_sum"],
    }).dropna()


# ============================================================
# HISTORICAL WATER BALANCE (rainfall + ET0)
# ============================================================
def get_historical_water_balance(lat, lon, years=30):
    """Historical daily rainfall and ET0 from Open-Meteo archive."""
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
        },
        timeout=180,
    )
    return pd.DataFrame({
        "date": pd.to_datetime(data["daily"]["time"]),
        "P": data["daily"]["precipitation_sum"],
        "ET0": data["daily"]["et0_fao_evapotranspiration_sum"],
    }).dropna()


# ============================================================
# HISTORICAL RAINFALL (for flood GEV)
# ============================================================
def get_historical_rainfall(lat, lon, years=20):
    """Daily rainfall history for GEV return period analysis."""
    end = datetime.now() - timedelta(days=7)
    start = end - timedelta(days=365 * years)
    data = _retry_get(
        "https://archive-api.open-meteo.com/v1/archive",
        {
            "latitude": lat, "longitude": lon,
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": end.strftime("%Y-%m-%d"),
            "daily": "precipitation_sum",
            "timezone": "auto",
        },
        timeout=180,
    )
    return pd.DataFrame({
        "date": pd.to_datetime(data["daily"]["time"]),
        "P": data["daily"]["precipitation_sum"],
    }).dropna()


# ============================================================
# RIVER DISCHARGE (GloFAS via Open-Meteo Flood API)
# ============================================================
def get_river_discharge(lat, lon, past_days=30, forecast_days=7):
    """River discharge from Open-Meteo Flood API (GloFAS-based)."""
    return _retry_get(
        "https://flood-api.open-meteo.com/v1/flood",
        {
            "latitude": lat, "longitude": lon,
            "daily": "river_discharge",
            "past_days": past_days,
            "forecast_days": forecast_days,
            "timezone": "auto",
        },
        timeout=60,
    )


# ============================================================
# SOIL TEXTURE (ISRIC SoilGrids)
# ============================================================
def get_soil_texture(lat, lon):
    """Clay / sand / silt % at 0-30cm from ISRIC SoilGrids."""
    result = {}
    for prop in ["clay", "sand", "silt"]:
        try:
            d = _retry_get(
                "https://rest.isric.org/soilgrids/v2.0/properties/query",
                {"lat": lat, "lon": lon, "property": prop,
                 "depth": "0-30cm", "value": "mean"},
                timeout=30, attempts=2,
            )
            v = d["properties"]["layers"][0]["depths"][0]["values"]["mean"]
            result[prop] = round(v / 10, 1)
        except Exception:
            result[prop] = None
    return result


# ============================================================
# ELEVATION & SLOPE (Open-Meteo elevation API)
# ============================================================
def get_elevation_slope(lat, lon):
    """Sample elevation at 5 points to estimate local slope."""

    def elev_at(la, lo):
        d = _retry_get(
            "https://api.open-meteo.com/v1/elevation",
            {"latitude": la, "longitude": lo},
            timeout=30, attempts=2,
        )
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
# LITHOLOGY (Macrostrat)
# ============================================================
def get_lithology(lat, lon):
    try:
        data = _retry_get(
            "https://macrostrat.org/api/v2/units",
            {"lat": lat, "lng": lon, "format": "json"},
            timeout=30, attempts=2,
        )
        units = data.get("data", [])
        if not units:
            return {"lithology": "Unknown", "unit_name": None,
                    "susceptibility": 2.0, "source": "Macrostrat (no data)"}
        unit = units[0]
        lith = (unit.get("lith") or unit.get("lithology") or "").lower()
        name = unit.get("strat_name") or unit.get("unit_name")
        return {"lithology": lith or "Unknown", "unit_name": name,
                "susceptibility": _lith_susceptibility(lith),
                "source": "Macrostrat"}
    except Exception:
        return {"lithology": "Unknown", "unit_name": None,
                "susceptibility": 2.0, "source": "Macrostrat unavailable"}


def _lith_susceptibility(lith):
    lith = lith.lower()
    for k in ["shale", "slate", "phyllite", "schist", "mudstone",
              "siltstone", "clay", "alluvium", "colluvium", "loess"]:
        if k in lith:
            return 3.0
    for k in ["sandstone", "limestone", "dolomite", "greywacke",
              "conglomerate", "breccia", "marble", "gneiss",
              "volcanic", "tuff", "andesite", "basalt"]:
        if k in lith:
            return 2.0
    for k in ["granite", "granodiorite", "diorite", "gabbro",
              "quartzite", "rhyolite", "syenite"]:
        if k in lith:
            return 1.0
    return 2.0


# ============================================================
# CONVECTIVE FORECAST (for cloudburst)
# ============================================================
def get_convective_forecast(lat, lon):
    return _retry_get(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": lat, "longitude": lon,
            "hourly": "precipitation,cape,lifted_index,dewpoint_2m,"
                      "temperature_2m,relative_humidity_2m",
            "timezone": "auto", "forecast_days": 7,
        },
        timeout=60,
    )

def estimate_groundwater(lat, lon):
    """
    Estimate groundwater table depth class from deep soil moisture.
    Uses 28-100cm and 100-255cm layers as proxies for deeper water state.
    Returns: (category string, percentile value 0-100)
    """
    try:
        fc = get_forecast(lat, lon)
        h = fc.get("hourly", {})

        deep_28_100 = [v for v in h.get("soil_moisture_28_to_100cm", [])
                       if v is not None]
        deep_100_255 = [v for v in h.get("soil_moisture_100_to_255cm", [])
                        if v is not None]

        if not deep_28_100:
            return "Unknown", None

        # Weight the deepest layer more heavily
        cur_28 = deep_28_100[-1]
        cur_100 = deep_100_255[-1] if deep_100_255 else None

        if cur_100 is not None:
            score = 0.4 * cur_28 + 0.6 * cur_100
            # Build reference distribution
            ref = [0.4 * a + 0.6 * b
                   for a, b in zip(deep_28_100, deep_100_255)
                   if a is not None and b is not None]
        else:
            score = cur_28
            ref = deep_28_100

        if not ref:
            return "Unknown", None

        # Percentile
        pct = 100 * sum(1 for v in ref if v <= score) / len(ref)

        if pct >= 70:
            category = "Shallow (<5 m)"
        elif pct >= 40:
            category = "Medium (5–15 m)"
        else:
            category = "Deep (>15 m)"

        return category, round(pct, 1)
    except Exception:
        return "Unknown", None