"""All chart builders. Each function returns a Plotly figure."""

import plotly.graph_objects as go
import pandas as pd
import numpy as np

from shared.translations import t


GREEN = "#1e6f5c"
AMBER = "#f9a825"
RED = "#c62828"
BLUE = "#1976d2"
GRAY = "#6b6b6b"
LIGHT = "#f0ede6"


def _base_layout(title="", height=380):
    return dict(
        title=dict(text=title, font=dict(size=14, color="#1a1a1a"), y=0.95),
        height=height,
        margin=dict(l=40, r=20, t=50, b=60), # Increased bottom margin for the legend
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=12, color="#1a1a1a"),
        hovermode="x unified",
        showlegend=True,
        legend=dict(
            orientation="h", 
            yanchor="top", 
            y=-0.2,          # Move legend BELOW the chart
            xanchor="center", 
            x=0.5,           # Center the legend
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11)
        ),
    )

# ============================================================
# DROUGHT CHARTS
# ============================================================
def drought_spei_timeseries(monthly_df):
    df = monthly_df.copy().tail(60)
    colors = [RED if v < 0 else GREEN for v in df["D"]]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df.index, y=df["D"], marker_color=colors,
        name=t("chart_water_time"),
        hovertemplate="%{x|%b %Y}<br>%{y:.0f} mm<extra></extra>",
    ))
    fig.update_layout(**_base_layout(t("chart_water_time")))
    fig.update_yaxes(title="mm", gridcolor="#e8e3d9")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    return fig


def drought_rainfall_vs_normal(monthly_df):
    df = monthly_df.copy()
    df.index = pd.to_datetime(df.index)
    hist_med = df.groupby(df.index.month)["P"].median()
    last12 = df.tail(12).copy()
    last12["normal"] = last12.index.month.map(hist_med)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=last12.index, y=last12["P"],
        name=t("leg_actual"), marker_color=BLUE,
        hovertemplate="%{x|%b %Y}<br>%{y:.0f} mm<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=last12.index, y=last12["normal"],
        name=t("leg_normal"), mode="lines+markers",
        line=dict(color=AMBER, width=2, dash="dash"),
        hovertemplate="%{x|%b}<br>%{y:.0f} mm<extra></extra>",
    ))
    fig.update_layout(**_base_layout(t("chart_rain_vs_normal")))
    fig.update_yaxes(title="mm", gridcolor="#e8e3d9")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    return fig


def drought_spei_scales(s3, s6, s12):
    scales = ["SPEI-3", "SPEI-6", "SPEI-12"]
    values = [s3 or 0, s6 or 0, s12 or 0]
    colors = []
    for v in values:
        if v > 1: colors.append(BLUE)
        elif v > -1: colors.append(GREEN)
        elif v > -1.5: colors.append(AMBER)
        elif v > -2: colors.append("#ef6c00")
        else: colors.append(RED)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=scales, y=values, marker_color=colors,
        text=[f"{v:+.2f}" for v in values], textposition="outside",
        hovertemplate="%{x}: %{y:+.2f}<extra></extra>",
    ))
    fig.add_hline(y=-1.0, line_dash="dot", line_color=AMBER)
    fig.add_hline(y=-1.5, line_dash="dot", line_color="#ef6c00")
    fig.add_hline(y=-2.0, line_dash="dot", line_color=RED)
    fig.update_layout(**_base_layout(t("chart_spei_scales")))
    fig.update_yaxes(range=[-3, 1.5], gridcolor="#e8e3d9")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    return fig


# ============================================================
# CROP CHARTS
# ============================================================
def crop_water_balance(daily_df):
    if isinstance(daily_df, list):
        df = pd.DataFrame(daily_df)
    else:
        df = daily_df.copy()
    df["cum_rain"] = df["rain"].fillna(0).cumsum()
    df["cum_etc"] = df["etc"].fillna(0).cumsum()
    df["balance"] = df["cum_rain"] - df["cum_etc"]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["day"], y=df["cum_rain"], mode="lines+markers",
        name=t("leg_cum_rain"), line=dict(color=BLUE, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["day"], y=df["cum_etc"], mode="lines+markers",
        name=t("leg_cum_etc"), line=dict(color=RED, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["day"], y=df["balance"], mode="lines+markers",
        name=t("leg_net_balance"), line=dict(color=GREEN, width=3),
        fill="tozeroy", fillcolor="rgba(30,111,92,0.12)",
    ))
    fig.update_layout(**_base_layout(t("chart_water_balance")))
    fig.update_yaxes(title="mm", gridcolor="#e8e3d9")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    return fig


def crop_water_sources(rain_mm, irrigation_mm, etc_mm):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=["Supply", "Demand"], x=[rain_mm], orientation="h",
        name=t("leg_rain"), marker_color=BLUE,
    ))
    fig.add_trace(go.Bar(
        y=["Supply", "Demand"], x=[irrigation_mm], orientation="h",
        name=t("leg_irrigation"), marker_color=GREEN,
    ))
    fig.add_trace(go.Bar(
        y=["Demand", "Supply"], x=[etc_mm], orientation="h",
        name=t("leg_crop_need"), marker_color=RED,
    ))
    fig.update_layout(**_base_layout(t("chart_water_supply")), barmode="stack")
    fig.update_xaxes(title="mm", gridcolor="#e8e3d9")
    return fig


# ============================================================
# FLOOD CHARTS
# ============================================================
def flood_rainfall_forecast(daily_rain, threshold_5yr):
    days = [f"Day {i+1}" for i in range(len(daily_rain))]
    rain = [x if x is not None else 0 for x in daily_rain]
    max_rain = max(rain) if rain else 0

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=days, y=rain, marker_color=BLUE,
        name=t("leg_rainfall"),
        text=[f"{r:.1f}" if r > 0 else "" for r in rain],
        textposition="outside",
    ))

    # Only show threshold line if rain is meaningful
    if threshold_5yr and max_rain > 1:
        fig.add_hline(y=threshold_5yr, line_dash="dash", line_color=AMBER)

    # Set y-axis dynamically: either fit the rain or fit the threshold
    if max_rain < 1:
        y_max = 10  # flat empty chart with 10mm scale
        # Add a message
        fig.add_annotation(
            text="No rainfall forecast for the next 7 days",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=14, color="#888"),
        )
    else:
        y_max = max(max_rain * 1.3, (threshold_5yr or 0) * 1.1 if threshold_5yr else max_rain * 1.3)

    fig.update_layout(**_base_layout(t("chart_flood_rain")))
    fig.update_yaxes(title="mm", range=[0, y_max], gridcolor="#e8e3d9")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    return fig


def flood_discharge_trend(discharge_series, dates):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=discharge_series, mode="lines+markers",
        name=t("m_discharge"), line=dict(color=BLUE, width=2),
    ))
    fig.update_layout(**_base_layout(t("chart_flood_discharge")))
    fig.update_yaxes(title="m³/s", gridcolor="#e8e3d9")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    return fig


# ============================================================
# LANDSLIDE CHARTS
# ============================================================
def landslide_caine_curve(current_intensity, current_duration=24):
    durations = np.logspace(np.log10(0.5), np.log10(240), 60)
    threshold = [14.82 * (d ** -0.39) for d in durations]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=durations, y=threshold, mode="lines",
        name="Caine",
        line=dict(color=RED, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=[current_duration], y=[current_intensity],
        mode="markers", name=t("leg_measured"),
        marker=dict(size=16, color=GREEN, symbol="star",
                    line=dict(color="white", width=2)),
    ))
    fig.update_layout(**_base_layout(t("chart_landslide_caine")))
    fig.update_xaxes(title="Duration (hours)", type="log", gridcolor="#e8e3d9")
    fig.update_yaxes(title="Intensity (mm/h)", type="log", gridcolor="#e8e3d9")
    return fig


def landslide_5day_rain(daily_rain):
    days = [f"Day {i+1}" for i in range(len(daily_rain))]
    rain = [x if x is not None else 0 for x in daily_rain]
    cum = np.cumsum(rain)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=days, y=rain, name=t("leg_rain"), marker_color=BLUE,
    ))
    fig.add_trace(go.Scatter(
        x=days, y=cum, name=t("leg_net_balance"),
        mode="lines+markers", line=dict(color=RED, width=2),
    ))
    fig.add_hline(y=300, line_dash="dash", line_color=RED)
    fig.update_layout(**_base_layout(t("chart_landslide_5day")))
    fig.update_yaxes(title="mm", gridcolor="#e8e3d9")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0)")
    return fig


# ============================================================
# CLOUDBURST CHARTS
# ============================================================
def cloudburst_hourly_risk(times, scores, precip):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=times, y=scores, name=t("m_peak_score"),
        line=dict(color=RED, width=2),
        fill="tozeroy", fillcolor="rgba(198,40,40,0.1)", yaxis="y",
    ))
    fig.add_trace(go.Bar(
        x=times, y=precip, name=t("m_rainfall"),
        marker_color=BLUE, opacity=0.5, yaxis="y2",
    ))
    layout = _base_layout(t("chart_cloudburst_hourly"))
    layout.update(dict(
        yaxis=dict(title=t("m_peak_score"), range=[0, 100], gridcolor="#e8e3d9"),
        yaxis2=dict(title="mm/h", overlaying="y", side="right",
                    showgrid=False, range=[0, 60]),
        xaxis=dict(gridcolor="rgba(0,0,0,0)"),
    ))
    fig.update_layout(**layout)
    fig.add_hline(y=45, line_dash="dash", line_color=AMBER, yref="y")
    fig.add_hline(y=70, line_dash="dash", line_color=RED, yref="y")
    return fig