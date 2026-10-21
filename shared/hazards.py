"""Hazard scoring logic. No UI. Returns standardized dicts."""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy import stats
from datetime import datetime, timedelta

from shared.constants import CROP_COEFFICIENTS, MIN_SOIL_MOISTURE
from shared.data import (
    get_forecast, get_historical_rainfall, get_historical_water_balance,
    get_soil_texture, get_elevation_slope, get_lithology,
    get_convective_forecast, get_river_discharge, get_region_rainfall,
    is_in_india,
)


def _percentile(value, arr):
    vals = [x for x in arr if x is not None]
    if not vals or value is None:
        return None
    return 100 * sum(1 for x in vals if x <= value) / len(vals)


def _error(module, icon, msg):
    return {"module": module, "icon": icon, "level": "ERROR",
            "score": 0, "reasons": [msg], "metrics": {}}

def _forecast_slice(fc, key, days=7):
    """Extract the last N days from a daily array = the forecast portion."""
    arr = fc.get("daily", {}).get(key, [])
    if not arr:
        return []
    return arr[-days:] if len(arr) >= days else arr


# =========================================================
# 1. CROP ADVISORY
# =========================================================

def crop_advisory(lat, lon, crop="wheat", stage="sowing",
                  irrigation="No", soil_depth="Medium (30 cm – 1 m)",
                  water_dist=500, irrigation_mm=0,
                  groundwater="Unknown", fertilizer="Optimal"):
    
    # Fetch weather and soil AT THE SAME TIME
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_fc = pool.submit(get_forecast, lat, lon)
        f_soil = pool.submit(get_soil_texture, lat, lon)
        
        try:
            fc = f_fc.result()
            soil = f_soil.result()
        except Exception as e:
            return _error("Crop Advisory", "🌾", f"Data fetch failed: {e}")

    kc = CROP_COEFFICIENTS[crop][stage]
    rain_list = [x for x in _forecast_slice(fc, "precipitation_sum", 7)
                 if x is not None]
    et0_list = [x for x in _forecast_slice(fc, "et0_fao_evapotranspiration_sum", 7)
                if x is not None]
    etc_daily = [kc * e for e in et0_list]
    etc = sum(etc_daily)
    rain = sum(rain_list)
    total_supply = rain + irrigation_mm
    balance = total_supply - etc

    # Use daily snapshots for a cleaner percentile (not hourly)
    sm_hourly = [v for v in fc.get("hourly", {}).get("soil_moisture_0_to_1cm", [])
                 if v is not None]
    sm_daily = sm_hourly[::24] if len(sm_hourly) > 24 else sm_hourly
    sm = sm_hourly[-1] if sm_hourly else None
    sm_pct = _percentile(sm, sm_daily)
    if sm_pct is not None:
        sm_pct = max(1, min(99, sm_pct))  # clamp so 0/100 don't look broken

    rain_ok = balance >= 0
    soil_ok = sm is not None and sm >= MIN_SOIL_MOISTURE[crop]
    reasons = [f"Kc = {kc} for {crop.replace('_',' ')} at {stage}."]

    # Soil-based adjustments
    if soil_depth == "Shallow (<30 cm)":
        reasons.append("Shallow soil → reduced storage capacity.")
    elif soil_depth == "Deep (>1 m)":
        reasons.append("Deep soil → higher storage buffer.")

    if soil.get("clay") and soil["clay"] > 35:
        reasons.append(f"Clay-rich soil ({soil['clay']}%) holds water well.")
    elif soil.get("sand") and soil["sand"] > 60:
        reasons.append(f"Sandy soil ({soil['sand']}%) drains quickly — needs more frequent water.")

    # Human factors
    if irrigation_mm > 0:
        reasons.append(f"Irrigation supplies {irrigation_mm} mm over the forecast window.")
    # Auto-estimate groundwater if not manually provided
    gw_pct = None
    if groundwater == "Auto":
        try:
            from shared.data import estimate_groundwater
            gw_est, gw_pct = estimate_groundwater(lat, lon)
            reasons.append(f"Groundwater auto-estimate: {gw_est} "
                           f"(deep soil moisture {gw_pct}th %ile)."
                           if gw_pct is not None else
                           "Groundwater estimate unavailable.")
        except Exception:
            gw_est = "Unknown"
    else:
        gw_est = groundwater

    if gw_est == "Shallow (<5 m)":
        reasons.append("Shallow water table supports root-zone moisture.")
    elif gw_est == "Deep (>15 m)":
        reasons.append("Deep water table — limited capillary contribution.")

    # Add groundwater percentile to metrics
    gw_metric = f"{gw_est}"
    if gw_pct is not None:
        gw_metric = f"{gw_est} ({gw_pct:.0f}th %ile)"

    if fertilizer == "Low" or fertilizer == "None":
        reasons.append(f"Fertilizer level: {fertilizer} — may limit yield even if water is sufficient.")
    elif fertilizer == "High":
        reasons.append("Fertilizer level: High — ensure water supply keeps pace.")

    if water_dist and water_dist < 200 and sm_pct:
        sm_pct = min(100, sm_pct + 8)
        reasons.append(f"Water body {water_dist}m away → soil likely wetter.")

    # Decision
    if irrigation == "Yes, reliable" and not rain_ok:
        level, score = "IRRIGATE", 55
        reasons.append(f"Deficit of {abs(balance):.1f} mm — apply irrigation.")
    elif rain_ok and soil_ok:
        level, score = "SOW NOW", 10
        reasons.append("Water balance positive, soil moist.")
    elif not rain_ok and not soil_ok and irrigation == "No":
        level, score = "WAIT", 80
        reasons.append("Deficit + dry soil, no irrigation available.")
    else:
        level, score = "WAIT 3 DAYS", 40
        reasons.append("Marginal — recheck in a few days.")

    # Raw data for charts
    forecast_rain = _forecast_slice(fc, "precipitation_sum", 7)
    chart_df = []
    for i, (r, ec) in enumerate(zip(forecast_rain, etc_daily)):
        day = (datetime.now() + timedelta(days=i)).strftime("%a %d %b")
        chart_df.append({"day": day, "rain": r or 0, "etc": ec})

    return {
        "module": "Crop Advisory", "icon": "🌾",
        "level": level, "score": score, "reasons": reasons,
        "metrics": {
            "7-day rain": f"{rain:.1f} mm",
            "Irrigation": f"{irrigation_mm} mm",
            "ETc (crop use)": f"{etc:.1f} mm",
            "Water balance": f"{balance:+.1f} mm",
            "Groundwater": gw_metric,
        },
        "raw_data": {
            "chart_df": chart_df,
            "rain": rain,
            "irrigation_mm": irrigation_mm,
            "etc": etc,
        },
    }

# =========================================================
# 2. FLOOD RISK
# =========================================================

def flood_risk(lat, lon, horizon="Next 72 Hours"):
    try:
        fc = get_forecast(lat, lon)
        hist = get_historical_rainfall(lat, lon, years=20)
        discharge = get_river_discharge(lat, lon)
    except Exception as e:
        return _error("Flood Risk", "🌊", f"Data fetch failed: {e}")

    forecast_days = _forecast_slice(fc, "precipitation_sum", 7)
    if horizon == "Next 24 Hours":
        rain = forecast_days[0] if forecast_days and forecast_days[0] is not None else 0
    elif horizon == "Next 72 Hours":
        rain = sum(x for x in forecast_days[:3] if x is not None)
    else:
        rain = sum(x for x in forecast_days if x is not None)

    sm_vals = [v for v in fc.get("hourly", {}).get("soil_moisture_0_to_1cm", [])
               if v is not None]
    sm = sm_vals[-1] if sm_vals else None
    sm_pct = _percentile(sm, sm_vals)

    # GEV fit → return period + 5-year threshold
    rp = None
    threshold_5yr = None
    try:
        d = hist["P"].values
        t = hist["date"].dt.year.values
        years_max = {}
        for i, y in enumerate(t):
            v = d[i]
            if v is not None and not np.isnan(v):
                years_max[y] = max(years_max.get(y, 0), v)
        annual = np.array(list(years_max.values()))
        if len(annual) >= 5:
            xi, mu, sigma = stats.genextreme.fit(annual)
            cdf = stats.genextreme.cdf(rain, xi, mu, sigma)
            rp = 1 / (1 - cdf) if cdf < 1 else 999
            # 5-year return level = 0.8 quantile of GEV
            threshold_5yr = stats.genextreme.ppf(0.8, xi, mu, sigma)
    except Exception:
        pass

    # River discharge
    discharge_pct = None
    discharge_series = None
    discharge_dates = None
    try:
        dq = discharge["daily"]["river_discharge"]
        dates = discharge["daily"]["time"]
        dq_valid = [v if v is not None else np.nan for v in dq]
        if sum(1 for v in dq_valid if not np.isnan(v)) >= 10:
            historical_dq = [v for v in dq_valid[:-7] if not np.isnan(v)]
            if historical_dq:
                discharge_series = dq_valid
                discharge_dates = dates
                discharge_pct = _percentile(historical_dq[-1], historical_dq)
    except Exception:
        pass

    reasons = []
    high_discharge = discharge_pct is not None and discharge_pct > 85
    moderate_discharge = discharge_pct is not None and discharge_pct > 65

    if rain < 1.0 and not high_discharge:
        level, score = "LOW", 10
        reasons.append("No significant rainfall forecast.")
    elif sm_pct and sm_pct > 80 and rain > 20:
        level, score = "HIGH", 75
        reasons.append(f"{rain:.1f} mm on saturated soil ({sm_pct:.0f}th %ile).")
        if high_discharge:
            score = min(100, score + 10)
            reasons.append(f"River discharge at {discharge_pct:.0f}th %ile.")
    elif high_discharge and rain > 10:
        level, score = "HIGH", 70
        reasons.append(f"High river discharge ({discharge_pct:.0f}th %ile) + forecast rain.")
    elif (rp and rp > 20) or (sm_pct and sm_pct > 85):
        level, score = "HIGH", 65
        reasons.append("Extreme return period or saturated soil.")
    elif (rp and rp > 5) or moderate_discharge or (sm_pct and sm_pct > 70 and rain > 10):
        level, score = "MODERATE", 40
        reasons.append("Elevated rainfall, discharge, or soil moisture.")
    else:
        level, score = "LOW", 15
        reasons.append("All indicators within normal ranges.")

    return {
        "module": "Flood Risk", "icon": "🌊",
        "level": level, "score": score, "reasons": reasons,
        "metrics": {
            "Rainfall": f"{rain:.1f} mm",
            "Return period": f"1 in {rp:.0f} yrs" if rp else "N/A",
            "River discharge": f"{discharge_pct:.0f}th %ile" if discharge_pct is not None else "N/A",
            "Soil moisture": f"{sm_pct:.0f}th %ile" if sm_pct else "N/A",
        },
        "raw_data": {
            "daily_rain": forecast_days,
            "threshold_5yr": threshold_5yr,
            "discharge_series": discharge_series,
            "discharge_dates": discharge_dates,
        },
    }

# =========================================================
# 3. LANDSLIDE
# =========================================================

def landslide_risk(lat, lon):
    try:
        fc = get_forecast(lat, lon)
        terrain = get_elevation_slope(lat, lon)
        geo = get_lithology(lat, lon)
    except Exception as e:
        return _error("Landslide", "🏔️", f"Data fetch failed: {e}")

    forecast_days = _forecast_slice(fc, "precipitation_sum", 7)
    r24 = forecast_days[0] if forecast_days and forecast_days[0] is not None else 0
    r72 = sum(x for x in forecast_days[:3] if x is not None)
    r120 = sum(x for x in forecast_days[:5] if x is not None)
    intensity = r24 / 24.0
    caine = 14.82 * (24 ** -0.39)

    # Use daily snapshots for a cleaner percentile (not hourly)
    sm_hourly = [v for v in fc.get("hourly", {}).get("soil_moisture_0_to_1cm", [])
                 if v is not None]
    sm_daily = sm_hourly[::24] if len(sm_hourly) > 24 else sm_hourly
    sm = sm_hourly[-1] if sm_hourly else None
    sm_pct = _percentile(sm, sm_daily)
    if sm_pct is not None:
        sm_pct = max(1, min(99, sm_pct))  # clamp so 0/100 don't look broken

    score = 0.0
    reasons = []

    if intensity >= caine:
        score += 25
        reasons.append(f"Intensity {intensity:.2f} > Caine {caine:.2f} mm/h.")
    elif intensity >= caine * 0.6:
        score += 12
        reasons.append("Intensity approaching Caine threshold.")

    if r120 > 300:
        score += 30
        reasons.append(f"5-day rain {r120:.0f} mm exceeds 300mm critical threshold.")
    elif r120 > 150:
        score += 18
        reasons.append(f"5-day rain {r120:.0f} mm elevated.")
    elif r72 > 80:
        score += 10
        reasons.append(f"72h rain {r72:.0f} mm moderate.")

    sl = terrain["slope_deg"]
    if sl > 30:
        score += 15
        reasons.append(f"Steep slope ({sl}°).")
    elif sl > 20:
        score += 10
    elif sl > 10:
        score += 4

    if sm_pct and sm_pct > 85:
        score += 12
        reasons.append("Soil near saturation.")
    elif sm_pct and sm_pct > 65:
        score += 6

    score += (geo["susceptibility"] - 1) / 2 * 20
    reasons.append(f"Bedrock weight {geo['susceptibility']:.1f}/3.0.")

    score = min(100, score)
    if score >= 70: level = "EXTREME"
    elif score >= 45: level = "HIGH"
    elif score >= 25: level = "MODERATE"
    else: level = "LOW"

    return {
        "module": "Landslide", "icon": "🏔️",
        "level": level, "score": int(score), "reasons": reasons,
        "metrics": {
            "24h rain": f"{r24:.1f} mm",
            "5-day rain": f"{r120:.1f} mm",
            "Slope": f"{sl}°",
            "Bedrock": (geo["lithology"][:18].title()
                        if geo["lithology"] != "Unknown" else "Unknown"),
        },
        "raw_data": {
            "intensity": intensity,
            "daily_rain": forecast_days[:5],        },
    }

# =========================================================
# 4. DROUGHT (region-aware rainfall + composite SPEI)
# =========================================================

def drought_risk(lat, lon):
    try:
        fc = get_forecast(lat, lon)
        hist_rain = get_region_rainfall(lat, lon, years=30)
        hist_et0 = get_historical_water_balance(lat, lon, years=30)
    except Exception as e:
        return _error("Drought", "🌵", f"Data fetch failed: {e}")

    hist = pd.merge(
        hist_rain.rename(columns={"P": "P"}),
        hist_et0[["date", "ET0"]],
        on="date", how="inner",
    ).dropna()

    if len(hist) < 365 * 10:
        return _error("Drought", "🌵", "Not enough historical data.")

    # Build once — used for both SPEI and charts
    try:
        fc_df = pd.DataFrame({
            "date": pd.to_datetime(fc["daily"]["time"]),
            "P": fc["daily"]["precipitation_sum"],
            "ET0": fc["daily"]["et0_fao_evapotranspiration_sum"],
        }).dropna()

        all_df = pd.concat([hist, fc_df], ignore_index=True)
        all_df = all_df.set_index("date").sort_index()
        all_df = all_df[~all_df.index.duplicated(keep="first")]
        all_df["month"] = all_df.index.month
        all_df["ET_eff"] = all_df["ET0"].where(
            ~all_df["month"].isin([6, 7, 8, 9]), all_df["ET0"] * 0.40
        )
        all_df["D"] = all_df["P"] - all_df["ET_eff"]
        monthly = all_df.resample("MS").sum().iloc[:-1]
    except Exception as e:
        return _error("Drought", "🌵", f"Processing failed: {e}")

    def spei(scale):
        try:
            m = monthly.copy()
            m["Ds"] = m["D"].rolling(scale).sum()
            m = m.dropna()
            if len(m) < 24:
                return None
            cur = m["Ds"].iloc[-1]
            cur_m = m.index[-1].month
            hist_all = m.iloc[:-1]
            same_m = hist_all[hist_all.index.month == cur_m]["Ds"]
            ref = same_m if len(same_m) >= 8 else hist_all["Ds"]
            n = len(ref)
            rank = (ref < cur).sum() + 0.5 * (ref == cur).sum()
            p = (rank + 0.56) / (n + 0.12)
            p = float(np.clip(p, 1e-3, 1 - 1e-3))
            return float(np.clip(stats.norm.ppf(p), -3.0, 3.0))
        except Exception:
            return None

    s3, s6, s12 = spei(3), spei(6), spei(12)

    valid = [(v, w) for v, w in [(s3, 0.2), (s6, 0.4), (s12, 0.4)] if v is not None]
    primary = (sum(v * w for v, w in valid) / sum(w for _, w in valid)) if valid else None
    if primary is None:
        return _error("Drought", "🌵", "Not enough data.")

    # Rainfall deficit vs 30-year normal
    try:
        rolling_12 = monthly["P"].rolling(12).sum().dropna()
        cur_12m = rolling_12.iloc[-1]
        baseline_12 = rolling_12.iloc[:-12]
        normal_12 = baseline_12.median() if len(baseline_12) > 5 else baseline_12.mean()
        deficit_pct = ((cur_12m - normal_12) / normal_12) * 100 if normal_12 > 0 else 0
    except Exception:
        deficit_pct = None

    # SPEI-based level
    if primary > 1.0: spei_lvl = "WET"
    elif primary > -1.0: spei_lvl = "NORMAL"
    elif primary > -1.5: spei_lvl = "MODERATELY DRY"
    elif primary > -2.0: spei_lvl = "SEVERELY DRY"
    else: spei_lvl = "EXTREMELY DRY"

    # Absolute deficit level
    if deficit_pct is None:
        abs_lvl = spei_lvl
    elif deficit_pct > 20: abs_lvl = "WET"
    elif deficit_pct > -15: abs_lvl = "NORMAL"
    elif deficit_pct > -35: abs_lvl = "MODERATELY DRY"
    elif deficit_pct > -50: abs_lvl = "SEVERELY DRY"
    else: abs_lvl = "EXTREMELY DRY"

    rank_map = {"WET": 0, "NORMAL": 1, "MODERATELY DRY": 2,
                "SEVERELY DRY": 3, "EXTREMELY DRY": 4}
    final = max([spei_lvl, abs_lvl], key=lambda x: rank_map[x])

    score_map = {"WET": 10, "NORMAL": 20, "MODERATELY DRY": 55,
                 "SEVERELY DRY": 75, "EXTREMELY DRY": 90}
    level, score = final, score_map[final]

    data_source = "IMD" if is_in_india(lat, lon) else "ERA5"

    return {
        "module": "Drought", "icon": "🌵",
        "level": level, "score": score,
        "reasons": [
            f"SPEI composite = {primary:+.2f} (relative anomaly).",
            f"12-month rainfall deficit: {deficit_pct:+.0f}% vs normal." if deficit_pct is not None else "Rainfall deficit unavailable.",
            f"Rainfall source: {data_source}.",
        ],
        "metrics": {
            "SPEI-3": f"{s3:+.2f}" if s3 is not None else "N/A",
            "SPEI-6": f"{s6:+.2f}" if s6 is not None else "N/A",
            "SPEI-12": f"{s12:+.2f}" if s12 is not None else "N/A",
            "Rain deficit": f"{deficit_pct:+.0f}%" if deficit_pct is not None else "N/A",
        },
        "raw_data": {
            "s3": s3, "s6": s6, "s12": s12,
            "monthly": monthly,
        },
    }

    def spei(scale):
        try:
            # Combine historical and forecast
            fc_dates = pd.to_datetime(fc["daily"]["time"])
            fc_p = fc["daily"]["precipitation_sum"]
            fc_e = fc["daily"]["et0_fao_evapotranspiration_sum"]

            fc_df = pd.DataFrame({"date": fc_dates, "P": fc_p, "ET0": fc_e}).dropna()

            all_df = pd.concat([hist, fc_df], ignore_index=True)
            all_df = all_df.set_index("date").sort_index()
            all_df = all_df[~all_df.index.duplicated(keep="first")]

            all_df["month"] = all_df.index.month

            # Monsoon ET correction (Jun-Sep)
            all_df["ET_eff"] = all_df["ET0"].where(
                ~all_df["month"].isin([6, 7, 8, 9]),
                all_df["ET0"] * 0.40,
            )

            all_df["D"] = all_df["P"] - all_df["ET_eff"]

            monthly = all_df.resample("MS").sum()
            monthly = monthly.iloc[:-1]

            monthly["Ds"] = monthly["D"].rolling(scale).sum()
            monthly = monthly.dropna()
            if len(monthly) < 24:
                return None

            cur = monthly["Ds"].iloc[-1]
            cur_m = monthly.index[-1].month
            hist_all = monthly.iloc[:-1]
            same_m = hist_all[hist_all.index.month == cur_m]["Ds"]
            ref = same_m if len(same_m) >= 8 else hist_all["Ds"]

            n = len(ref)
            rank = (ref < cur).sum() + 0.5 * (ref == cur).sum()
            p = (rank + 0.56) / (n + 0.12)
            p = float(np.clip(p, 1e-3, 1 - 1e-3))
            return float(np.clip(stats.norm.ppf(p), -3.0, 3.0))
        except Exception:
            return None

    s3, s6, s12 = spei(3), spei(6), spei(12)

    # Composite: SPEI-6 and SPEI-12 weighted highest (drought is cumulative)
    valid = [(v, w) for v, w in [(s3, 0.2), (s6, 0.4), (s12, 0.4)] if v is not None]
    if valid:
        total_w = sum(w for _, w in valid)
        primary = sum(v * w for v, w in valid) / total_w
    else:
        primary = None

    if primary is None:
        return _error("Drought", "🌵", "Not enough data.")

        # ---- Absolute rainfall deficit ----
    try:
        hist_monthly = hist.set_index("date").resample("MS")["P"].sum()
        cur_12m = hist_monthly.iloc[-12:].sum()
        # Use the previous 12-month windows as the "normal" baseline
        rolling_12 = hist_monthly.rolling(12).sum().dropna()
        # Exclude the last 12 months from the baseline
        baseline_12 = rolling_12.iloc[:-12]
        normal_12 = baseline_12.median() if len(baseline_12) > 5 else baseline_12.mean()
        deficit_pct = ((cur_12m - normal_12) / normal_12) * 100 if normal_12 > 0 else 0
    except Exception:
        cur_12m, normal_12, deficit_pct = None, None, None

    # ---- Combined classification ----
    spei_level = "NORMAL"
    if primary > 1.0: spei_level = "WET"
    elif primary > -1.0: spei_level = "NORMAL"
    elif primary > -1.5: spei_level = "MODERATELY DRY"
    elif primary > -2.0: spei_level = "SEVERELY DRY"
    else: spei_level = "EXTREMELY DRY"

    # Absolute deficit level
    if deficit_pct is None:
        absolute_level = spei_level
    elif deficit_pct > 20:
        absolute_level = "WET"
    elif deficit_pct > -15:
        absolute_level = "NORMAL"
    elif deficit_pct > -35:
        absolute_level = "MODERATELY DRY"
    elif deficit_pct > -50:
        absolute_level = "SEVERELY DRY"
    else:
        absolute_level = "EXTREMELY DRY"

    # Take the WORSE of the two (conservative for safety)
    rank = {"WET": 0, "NORMAL": 1, "MODERATELY DRY": 2,
            "SEVERELY DRY": 3, "EXTREMELY DRY": 4}
    final = max([spei_level, absolute_level], key=lambda x: rank[x])

    if final == "WET": level, score = "WET", 10
    elif final == "NORMAL": level, score = "NORMAL", 20
    elif final == "MODERATELY DRY": level, score = "MODERATELY DRY", 55
    elif final == "SEVERELY DRY": level, score = "SEVERELY DRY", 75
    else: level, score = "EXTREMELY DRY", 90

    data_source = "IMD" if is_in_india(lat, lon) else "ERA5"

    # Build explanation
    if deficit_pct is not None:
        deficit_str = f"{deficit_pct:+.1f}% vs 30-year normal"
    else:
        deficit_str = "N/A"

    return {
        "module": "Drought", "icon": "🌵",
        "level": level, "score": score,
        "reasons": [
            f"SPEI composite = {primary:+.2f} (relative to history).",
            f"12-month rainfall: {deficit_str} (absolute deficit).",
            f"Rainfall source: {data_source}.",
        ],
        "metrics": {
            "SPEI-3": f"{s3:+.2f}" if s3 is not None else "N/A",
            "SPEI-12": f"{s12:+.2f}" if s12 is not None else "N/A",
            "Rain deficit": f"{deficit_pct:+.0f}%" if deficit_pct is not None else "N/A",
            "Baseline": f"30 years ({data_source})",
        },
    }


# =========================================================
# 5. CLOUDBURST (Beta)
# =========================================================

def cloudburst_risk(lat, lon):
    try:
        data = get_convective_forecast(lat, lon)
        terrain = get_elevation_slope(lat, lon)
    except Exception as e:
        return _error("Cloudburst (Beta)", "⛈️", f"Data fetch failed: {e}")

    h = data["hourly"]
    times = h.get("time", [])
    precip = h.get("precipitation", [])
    cape = h.get("cape", [])
    li = h.get("lifted_index", [])
    dew = h.get("dewpoint_2m", [])
    temp = h.get("temperature_2m", [])
    elev = terrain.get("elevation_m") or 0

    peak, peak_rain, peak_reasons = 0, 0, []
    hourly_scores = []

    for i in range(len(precip)):
        s = 0
        rs = []
        p = precip[i] if i < len(precip) else None
        c = cape[i] if i < len(cape) else None
        l = li[i] if i < len(li) else None
        d = dew[i] if i < len(dew) else None
        t = temp[i] if i < len(temp) else None

        if p and p >= 30:
            s += 40; rs.append(f"Extreme hourly rain {p:.1f} mm/h")
        elif p and p >= 15:
            s += 20; rs.append(f"Heavy hourly rain {p:.1f} mm/h")
        if c and c >= 2500:
            s += 25; rs.append(f"Very high CAPE {c:.0f}")
        elif c and c >= 1500:
            s += 15
        if l is not None and l <= -6:
            s += 15; rs.append(f"Extreme instability LI={l}")
        elif l is not None and l <= -3:
            s += 8
        if d is not None and t is not None:
            dep = t - d
            if dep <= 2:
                s += 10; rs.append("Near-saturated air")
            elif dep <= 5:
                s += 5
        if elev > 1500:
            s += 10

        hourly_scores.append(min(100, s))
        if s > peak:
            peak = s
            peak_rain = p if p else 0
            peak_reasons = rs

    peak = min(100, peak)
    if peak >= 70: level = "EXTREME"
    elif peak >= 45: level = "HIGH"
    elif peak >= 25: level = "MODERATE"
    else: level = "LOW"

    return {
        "module": "Cloudburst (Beta)", "icon": "⛈️",
        "level": level, "score": peak,
        "reasons": peak_reasons if peak_reasons else ["No convective signature detected."],
        "metrics": {
            "Peak score": f"{peak}/100",
            "Peak rain": f"{peak_rain:.1f} mm/h",
            "Elevation": f"{elev} m",
            "Status": "Beta",
        },
        "raw_data": {
            "times": times,
            "scores": hourly_scores,
            "precip": [p if p is not None else 0 for p in precip],
        },
    }