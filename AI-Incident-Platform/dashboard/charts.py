"""
==========================================================
CHARTS

Reusable Plotly charts for the AI Incident Response Platform

Author: Chaitanya

==========================================================
"""

from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ==========================================================
# THEME
# ==========================================================

BACKGROUND = "#0E1117"

CARD = "#161B22"

TEXT = "#FFFFFF"

GRID = "#30363D"

GREEN = "#00E676"

YELLOW = "#FFC107"

ORANGE = "#FF9800"

RED = "#FF5252"

BLUE = "#42A5F5"

PURPLE = "#AB47BC"

CYAN = "#26C6DA"


# ==========================================================
# COMMON LAYOUT
# ==========================================================

def apply_theme(fig):

    fig.update_layout(

        template="plotly_dark",

        paper_bgcolor=BACKGROUND,

        plot_bgcolor=BACKGROUND,

        font=dict(

            color=TEXT,

            size=14

        ),

        title_font=dict(

            size=22

        ),

        margin=dict(

            l=20,

            r=20,

            t=60,

            b=20

        ),

        legend=dict(

            orientation="h",

            y=1.02,

            x=0

        ),

        hovermode="closest"

    )

    fig.update_xaxes(

        gridcolor=GRID,

        zeroline=False

    )

    fig.update_yaxes(

        gridcolor=GRID,

        zeroline=False

    )

    return fig


# ==========================================================
# EMPTY FIGURE
# ==========================================================

def empty_chart(message="No data available"):

    fig = go.Figure()

    fig.add_annotation(

        text=message,

        x=0.5,

        y=0.5,

        showarrow=False,

        font=dict(

            size=22

        )

    )

    fig.update_xaxes(

        visible=False

    )

    fig.update_yaxes(

        visible=False

    )

    return apply_theme(fig)


# ==========================================================
# SORT
# ==========================================================

def latest_snapshot(

    metrics: pd.DataFrame

):

    if metrics.empty:

        return metrics

    return (

        metrics

        .sort_values(

            "timestamp"

        )

        .groupby(

            "service"

        )

        .tail(1)

        .reset_index(drop=True)

    )


# ==========================================================
# HEALTH COLOUR
# ==========================================================

def health_colour(

    value

):

    if isinstance(value, str):

        value = value.lower()

        if value == "healthy":

            return GREEN

        if value == "warning":

            return YELLOW

        return RED

    if value >= 90:

        return GREEN

    if value >= 70:

        return YELLOW

    return RED


# ==========================================================
# CPU COLOUR
# ==========================================================

def cpu_colour(

    cpu

):

    if cpu >= 90:

        return RED

    if cpu >= 70:

        return ORANGE

    return GREEN


# ==========================================================
# MEMORY COLOUR
# ==========================================================

def memory_colour(

    memory

):

    if memory >= 90:

        return RED

    if memory >= 70:

        return ORANGE

    return BLUE


# ==========================================================
# COMMON BAR
# ==========================================================

def base_bar(

    df,

    x,

    y,

    title,

    colour=None,

):

    if df.empty:

        return empty_chart()

    fig = px.bar(

        df,

        x=x,

        y=y,

        color=colour,

        title=title,

    )

    return apply_theme(fig)


# ==========================================================
# COMMON LINE
# ==========================================================

def base_line(

    df,

    x,

    y,

    title,

    colour=None,

):

    if df.empty:

        return empty_chart()

    fig = px.line(

        df,

        x=x,

        y=y,

        color=colour,

        title=title,

        markers=True,

    )

    return apply_theme(fig)


# ==========================================================
# COMMON PIE
# ==========================================================

def base_pie(

    df,

    names,

    values,

    title,

):

    if df.empty:

        return empty_chart()

    fig = px.pie(

        df,

        names=names,

        values=values,

        title=title,

    )

    return apply_theme(fig)


# ==========================================================
# COMMON SCATTER
# ==========================================================

def base_scatter(

    df,

    x,

    y,

    title,

    colour=None,

):

    if df.empty:

        return empty_chart()

    fig = px.scatter(

        df,

        x=x,

        y=y,

        color=colour,

        title=title,

    )

    return apply_theme(fig)

# ==========================================================
# CPU BAR CHART
# ==========================================================

def cpu_bar_chart(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest = latest.sort_values(
        "cpu",
        ascending=False
    )

    fig = px.bar(
        latest,
        x="service",
        y="cpu",
        color="cpu",
        title="Current CPU Usage",
        color_continuous_scale="Reds"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    fig.update_yaxes(
        title="CPU (%)"
    )

    return apply_theme(fig)


# ==========================================================
# MEMORY BAR CHART
# ==========================================================

def memory_bar_chart(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest = latest.sort_values(
        "memory",
        ascending=False
    )

    fig = px.bar(
        latest,
        x="service",
        y="memory",
        color="memory",
        title="Current Memory Usage",
        color_continuous_scale="Blues"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    fig.update_yaxes(
        title="Memory (%)"
    )

    return apply_theme(fig)


# ==========================================================
# CPU TREND
# ==========================================================

def cpu_trend(metrics: pd.DataFrame):

    if metrics.empty:
        return empty_chart()

    fig = px.line(
        metrics,
        x="timestamp",
        y="cpu",
        color="service",
        markers=True,
        title="CPU Usage Over Time"
    )

    fig.update_yaxes(
        title="CPU (%)"
    )

    return apply_theme(fig)


# ==========================================================
# MEMORY TREND
# ==========================================================

def memory_trend(metrics: pd.DataFrame):

    if metrics.empty:
        return empty_chart()

    fig = px.line(
        metrics,
        x="timestamp",
        y="memory",
        color="service",
        markers=True,
        title="Memory Usage Over Time"
    )

    fig.update_yaxes(
        title="Memory (%)"
    )

    return apply_theme(fig)


# ==========================================================
# CPU VS MEMORY
# ==========================================================

def cpu_memory_scatter(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    colour_column = (
        "health"
        if "health" in latest.columns
        else None
    )

    fig = px.scatter(
        latest,
        x="cpu",
        y="memory",
        color=colour_column,
        hover_name="service",
        size="memory",
        title="CPU vs Memory"
    )

    fig.update_xaxes(
        title="CPU (%)"
    )

    fig.update_yaxes(
        title="Memory (%)"
    )

    return apply_theme(fig)


# ==========================================================
# CPU / MEMORY HEATMAP
# ==========================================================

def cpu_memory_heatmap(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    heatmap = latest.set_index(
        "service"
    )[["cpu", "memory"]]

    fig = px.imshow(
        heatmap,
        text_auto=".1f",
        aspect="auto",
        title="Infrastructure Heatmap",
        color_continuous_scale="Turbo"
    )

    return apply_theme(fig)

# ==========================================================
# BASE GAUGE
# ==========================================================

def base_gauge(
    value: float,
    title: str,
    maximum: int = 100,
    colour: Optional[str] = None,
):

    if colour is None:

        if value >= maximum * 0.9:
            colour = RED

        elif value >= maximum * 0.7:
            colour = YELLOW

        else:
            colour = GREEN

    fig = go.Figure()

    fig.add_trace(

        go.Indicator(

            mode="gauge+number",

            value=value,

            number={

                "suffix": "%",

                "font": {

                    "size": 42

                }

            },

            title={

                "text": title,

                "font": {

                    "size": 22

                }

            },

            gauge={

                "axis": {

                    "range": [0, maximum]

                },

                "bar": {

                    "color": colour,

                    "thickness": 0.35

                },

                "steps": [

                    {

                        "range": [0, maximum * 0.6],

                        "color": "#2E7D32"

                    },

                    {

                        "range": [

                            maximum * 0.6,

                            maximum * 0.8

                        ],

                        "color": "#F9A825"

                    },

                    {

                        "range": [

                            maximum * 0.8,

                            maximum

                        ],

                        "color": "#C62828"

                    }

                ],

                "threshold": {

                    "line": {

                        "color": "white",

                        "width": 4

                    },

                    "value": value

                }

            }

        )

    )

    fig.update_layout(

        template="plotly_dark",

        height=320,

        paper_bgcolor=BACKGROUND,

        plot_bgcolor=BACKGROUND,

        font=dict(

            color=TEXT

        ),

        margin=dict(

            l=20,

            r=20,

            t=50,

            b=20

        )

    )

    return fig


# ==========================================================
# HEALTH GAUGE
# ==========================================================

def health_gauge(
    health_score: float,
):

    return base_gauge(

        value=health_score,

        title="Infrastructure Health"

    )


# ==========================================================
# CPU GAUGE
# ==========================================================

def cpu_gauge(
    metrics: pd.DataFrame
):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    value = latest["cpu"].mean()

    return base_gauge(

        value=value,

        title="Average CPU"

    )


# ==========================================================
# MEMORY GAUGE
# ==========================================================

def memory_gauge(
    metrics: pd.DataFrame
):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    value = latest["memory"].mean()

    return base_gauge(

        value=value,

        title="Average Memory",

        colour=BLUE

    )


# ==========================================================
# AI CONFIDENCE
# ==========================================================

def ai_confidence_gauge(
    confidence: float
):

    return base_gauge(

        value=confidence,

        title="AI Confidence",

        colour=PURPLE

    )


# ==========================================================
# CUSTOM GAUGE
# ==========================================================

def custom_gauge(

    title: str,

    value: float,

    maximum: int = 100,

):

    return base_gauge(

        value=value,

        title=title,

        maximum=maximum

    )

# ==========================================================
# TOP CPU CONSUMERS
# ==========================================================

def top_cpu_services(
    metrics: pd.DataFrame,
    limit: int = 10,
):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest = (
        latest
        .sort_values("cpu", ascending=False)
        .head(limit)
    )

    fig = px.bar(
        latest,
        x="cpu",
        y="service",
        orientation="h",
        color="cpu",
        color_continuous_scale="Reds",
        title=f"Top {limit} CPU Consumers"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    fig.update_xaxes(
        title="CPU (%)"
    )

    fig.update_yaxes(
        title=""
    )

    return apply_theme(fig)


# ==========================================================
# TOP MEMORY CONSUMERS
# ==========================================================

def top_memory_services(
    metrics: pd.DataFrame,
    limit: int = 10,
):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest = (
        latest
        .sort_values("memory", ascending=False)
        .head(limit)
    )

    fig = px.bar(
        latest,
        x="memory",
        y="service",
        orientation="h",
        color="memory",
        color_continuous_scale="Blues",
        title=f"Top {limit} Memory Consumers"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    fig.update_xaxes(
        title="Memory (%)"
    )

    fig.update_yaxes(
        title=""
    )

    return apply_theme(fig)


# ==========================================================
# RESOURCE UTILIZATION
# ==========================================================

def resource_utilization(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    melted = latest.melt(
        id_vars="service",
        value_vars=["cpu", "memory"],
        var_name="resource",
        value_name="usage"
    )

    fig = px.bar(
        melted,
        x="service",
        y="usage",
        color="resource",
        barmode="group",
        title="CPU vs Memory Utilization"
    )

    fig.update_yaxes(
        title="Usage (%)"
    )

    return apply_theme(fig)


# ==========================================================
# RESOURCE DISTRIBUTION
# ==========================================================

def resource_distribution(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    fig = px.box(
        latest,
        y=["cpu", "memory"],
        title="Resource Distribution"
    )

    return apply_theme(fig)


# ==========================================================
# SERVICE UTILIZATION
# ==========================================================

def service_utilization(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest["utilization"] = (
        latest["cpu"] + latest["memory"]
    ) / 2

    fig = px.bar(
        latest.sort_values(
            "utilization",
            ascending=False
        ),
        x="service",
        y="utilization",
        color="utilization",
        color_continuous_scale="Turbo",
        title="Overall Service Utilization"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    fig.update_yaxes(
        title="Utilization (%)"
    )

    return apply_theme(fig)


# ==========================================================
# HEALTH DISTRIBUTION
# ==========================================================

def health_distribution(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    if "health" not in latest.columns:
        return empty_chart("Health column missing")

    counts = (
        latest["health"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "health",
        "count"
    ]

    fig = px.pie(
        counts,
        names="health",
        values="count",
        title="Service Health Distribution"
    )

    return apply_theme(fig)


# ==========================================================
# SERVICE STATES
# ==========================================================

def service_states(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    if "state" not in latest.columns:
        return empty_chart("State column missing")

    counts = (
        latest["state"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "state",
        "count"
    ]

    fig = px.bar(
        counts,
        x="state",
        y="count",
        color="count",
        title="Container States"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    return apply_theme(fig)


# ==========================================================
# CPU / MEMORY CORRELATION
# ==========================================================

def cpu_memory_correlation(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    fig = px.scatter(
        latest,
        x="cpu",
        y="memory",
        hover_name="service",
        trendline="ols",
        title="CPU / Memory Correlation"
    )

    fig.update_xaxes(
        title="CPU (%)"
    )

    fig.update_yaxes(
        title="Memory (%)"
    )

    return apply_theme(fig)

# ==========================================================
# INCIDENT SEVERITY DISTRIBUTION
# ==========================================================

def severity_distribution(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    counts = (
        anomalies["severity"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "severity",
        "count"
    ]

    fig = px.pie(
        counts,
        names="severity",
        values="count",
        title="Incident Severity Distribution",
        hole=0.45,
    )

    return apply_theme(fig)


# ==========================================================
# INCIDENT TIMELINE
# ==========================================================

def incident_timeline(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    timeline = (
        anomalies
        .groupby(
            anomalies["timestamp"].dt.floor("min")
        )
        .size()
        .reset_index(name="incidents")
    )

    fig = px.line(
        timeline,
        x="timestamp",
        y="incidents",
        markers=True,
        title="Incident Timeline"
    )

    fig.update_yaxes(
        title="Incident Count"
    )

    return apply_theme(fig)


# ==========================================================
# INCIDENTS PER SERVICE
# ==========================================================

def incidents_by_service(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    counts = (
        anomalies["service"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "service",
        "count"
    ]

    fig = px.bar(
        counts,
        x="service",
        y="count",
        color="count",
        title="Incidents by Service",
        color_continuous_scale="Reds"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    return apply_theme(fig)


# ==========================================================
# CRITICAL SERVICES
# ==========================================================

def critical_services(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    critical = anomalies[
        anomalies["severity"] == "CRITICAL"
    ]

    if critical.empty:
        return empty_chart(
            "No Critical Incidents"
        )

    counts = (
        critical["service"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "service",
        "count"
    ]

    fig = px.bar(
        counts,
        x="service",
        y="count",
        color="count",
        color_continuous_scale="Reds",
        title="Critical Services"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    return apply_theme(fig)


# ==========================================================
# INCIDENT HEATMAP
# ==========================================================

def incident_heatmap(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    heat = (
        anomalies
        .groupby(
            [
                anomalies["timestamp"].dt.hour,
                "service"
            ]
        )
        .size()
        .reset_index(name="count")
    )

    heat.columns = [
        "hour",
        "service",
        "count"
    ]

    pivot = heat.pivot(
        index="service",
        columns="hour",
        values="count"
    ).fillna(0)

    fig = px.imshow(
        pivot,
        text_auto=True,
        aspect="auto",
        title="Incident Heatmap"
    )

    return apply_theme(fig)


# ==========================================================
# DAILY INCIDENTS
# ==========================================================

def daily_incidents(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    daily = (
        anomalies
        .groupby(
            anomalies["timestamp"].dt.date
        )
        .size()
        .reset_index(name="count")
    )

    daily.columns = [
        "date",
        "count"
    ]

    fig = px.line(
        daily,
        x="date",
        y="count",
        markers=True,
        title="Daily Incidents"
    )

    return apply_theme(fig)


# ==========================================================
# INCIDENT TYPES
# ==========================================================

def incident_types(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    if "incident_type" not in anomalies.columns:

        return empty_chart(
            "No incident_type column"
        )

    counts = (
        anomalies["incident_type"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "type",
        "count"
    ]

    fig = px.bar(
        counts,
        x="type",
        y="count",
        title="Incident Types"
    )

    return apply_theme(fig)

# ==========================================================
# OPEN VS RESOLVED INCIDENTS
# ==========================================================

def incident_status_distribution(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    if "status" not in anomalies.columns:
        return empty_chart("Status column missing")

    counts = (
        anomalies["status"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "status",
        "count"
    ]

    fig = px.pie(
        counts,
        names="status",
        values="count",
        title="Incident Status",
        hole=0.45,
    )

    return apply_theme(fig)


# ==========================================================
# INCIDENTS PER DAY OF WEEK
# ==========================================================

def incidents_by_weekday(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    data = anomalies.copy()

    data["weekday"] = (
        data["timestamp"]
        .dt.day_name()
    )

    order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]

    counts = (
        data["weekday"]
        .value_counts()
        .reindex(order, fill_value=0)
        .reset_index()
    )

    counts.columns = [
        "weekday",
        "count",
    ]

    fig = px.bar(
        counts,
        x="weekday",
        y="count",
        title="Incidents by Weekday"
    )

    return apply_theme(fig)


# ==========================================================
# INCIDENTS BY HOUR
# ==========================================================

def incidents_by_hour(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    data = anomalies.copy()

    data["hour"] = (
        data["timestamp"]
        .dt.hour
    )

    counts = (
        data["hour"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    counts.columns = [
        "hour",
        "count",
    ]

    fig = px.line(
        counts,
        x="hour",
        y="count",
        markers=True,
        title="Incidents by Hour"
    )

    fig.update_xaxes(
        dtick=1
    )

    return apply_theme(fig)


# ==========================================================
# SEVERITY OVER TIME
# ==========================================================

def severity_trend(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    grouped = (
        anomalies
        .groupby(
            [
                anomalies["timestamp"].dt.floor("H"),
                "severity",
            ]
        )
        .size()
        .reset_index(name="count")
    )

    grouped.columns = [
        "timestamp",
        "severity",
        "count",
    ]

    fig = px.line(
        grouped,
        x="timestamp",
        y="count",
        color="severity",
        markers=True,
        title="Severity Trend"
    )

    return apply_theme(fig)


# ==========================================================
# INCIDENT FREQUENCY
# ==========================================================

def incident_frequency(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    freq = (
        anomalies
        .groupby(
            anomalies["timestamp"].dt.floor("30min")
        )
        .size()
        .reset_index(name="count")
    )

    fig = px.area(
        freq,
        x="timestamp",
        y="count",
        title="Incident Frequency"
    )

    return apply_theme(fig)


# ==========================================================
# SERVICE RISK SCORE
# ==========================================================

def service_risk_score(anomalies: pd.DataFrame):

    if anomalies.empty:
        return empty_chart()

    severity_weight = {
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3,
        "CRITICAL": 5,
    }

    data = anomalies.copy()

    data["risk"] = (
        data["severity"]
        .map(severity_weight)
        .fillna(1)
    )

    scores = (
        data
        .groupby("service")["risk"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        scores.sort_values(
            "risk",
            ascending=False,
        ),
        x="service",
        y="risk",
        color="risk",
        color_continuous_scale="Reds",
        title="Service Risk Score"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    return apply_theme(fig)


# ==========================================================
# TOP INCIDENT SERVICES
# ==========================================================

def top_incident_services(
    anomalies: pd.DataFrame,
    limit: int = 10,
):

    if anomalies.empty:
        return empty_chart()

    counts = (
        anomalies["service"]
        .value_counts()
        .head(limit)
        .reset_index()
    )

    counts.columns = [
        "service",
        "count",
    ]

    fig = px.bar(
        counts,
        x="count",
        y="service",
        orientation="h",
        title=f"Top {limit} Incident Services"
    )

    return apply_theme(fig)

# ==========================================================
# EXECUTIVE HEALTH TREND
# ==========================================================

def executive_health_trend(metrics: pd.DataFrame):

    if metrics.empty:
        return empty_chart()

    health = (
        metrics.groupby("timestamp")["health"]
        .apply(lambda x: (x == "Healthy").mean() * 100)
        .reset_index(name="health_score")
    )

    fig = px.line(
        health,
        x="timestamp",
        y="health_score",
        markers=True,
        title="Infrastructure Health Trend"
    )

    fig.update_yaxes(
        title="Health (%)",
        range=[0, 100]
    )

    return apply_theme(fig)


# ==========================================================
# EXECUTIVE KPI SUMMARY
# ==========================================================

def executive_summary_chart(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    summary = pd.DataFrame({
        "Metric": [
            "Average CPU",
            "Average Memory",
            "Healthy Services"
        ],
        "Value": [
            latest["cpu"].mean(),
            latest["memory"].mean(),
            (latest["health"] == "Healthy").sum()
        ]
    })

    fig = px.bar(
        summary,
        x="Metric",
        y="Value",
        color="Metric",
        title="Executive KPI Summary"
    )

    return apply_theme(fig)


# ==========================================================
# SERVICE HEALTH SCORE
# ==========================================================

def service_health_score(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest = latest.copy()

    latest["score"] = (
        100
        - (latest["cpu"] * 0.4)
        - (latest["memory"] * 0.4)
    )

    latest["score"] = latest["score"].clip(0, 100)

    fig = px.bar(
        latest.sort_values(
            "score",
            ascending=False
        ),
        x="service",
        y="score",
        color="score",
        color_continuous_scale="RdYlGn",
        title="Service Health Score"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    return apply_theme(fig)


# ==========================================================
# CAPACITY PLANNING
# ==========================================================

def capacity_planning(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest = latest.copy()

    latest["remaining_capacity"] = (
        100 -
        (
            latest["cpu"] +
            latest["memory"]
        ) / 2
    )

    fig = px.bar(
        latest,
        x="service",
        y="remaining_capacity",
        color="remaining_capacity",
        title="Remaining Capacity"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    return apply_theme(fig)


# ==========================================================
# RESOURCE FORECAST
# ==========================================================

def resource_forecast(metrics: pd.DataFrame):

    if metrics.empty:
        return empty_chart()

    trend = (
        metrics.groupby("timestamp")[["cpu", "memory"]]
        .mean()
        .reset_index()
    )

    fig = px.line(
        trend,
        x="timestamp",
        y=["cpu", "memory"],
        title="Infrastructure Trend"
    )

    return apply_theme(fig)


# ==========================================================
# COST OPTIMIZATION
# ==========================================================

def cost_optimization(metrics: pd.DataFrame):

    latest = latest_snapshot(metrics)

    if latest.empty:
        return empty_chart()

    latest = latest.copy()

    latest["estimated_cost"] = (
        latest["cpu"] * 0.6 +
        latest["memory"] * 0.4
    )

    fig = px.bar(
        latest.sort_values(
            "estimated_cost",
            ascending=False
        ),
        x="service",
        y="estimated_cost",
        color="estimated_cost",
        title="Estimated Resource Cost"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    return apply_theme(fig)


# ==========================================================
# AI CONFIDENCE TREND
# ==========================================================

def ai_confidence_trend(ai_results: pd.DataFrame):

    if ai_results.empty:
        return empty_chart()

    if "confidence" not in ai_results.columns:
        return empty_chart(
            "Confidence column missing"
        )

    fig = px.line(
        ai_results,
        x="timestamp",
        y="confidence",
        markers=True,
        title="AI Confidence Trend"
    )

    fig.update_yaxes(
        range=[0, 100],
        title="Confidence (%)"
    )

    return apply_theme(fig)


# ==========================================================
# AI PREDICTION DISTRIBUTION
# ==========================================================

def ai_prediction_distribution(ai_results: pd.DataFrame):

    if ai_results.empty:
        return empty_chart()

    if "prediction" not in ai_results.columns:
        return empty_chart(
            "Prediction column missing"
        )

    counts = (
        ai_results["prediction"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "prediction",
        "count"
    ]

    fig = px.pie(
        counts,
        names="prediction",
        values="count",
        title="AI Prediction Distribution"
    )

    return apply_theme(fig)


# ==========================================================
# EXECUTIVE DASHBOARD PANEL
# ==========================================================

def executive_dashboard(metrics, anomalies):

    figures = {

        "health": executive_health_trend(metrics),

        "summary": executive_summary_chart(metrics),

        "service_scores": service_health_score(metrics),

        "capacity": capacity_planning(metrics),

        "forecast": resource_forecast(metrics),

        "cost": cost_optimization(metrics),

        "severity": severity_distribution(anomalies),

        "timeline": incident_timeline(anomalies),

        "risk": service_risk_score(anomalies)

    }

    return figures
