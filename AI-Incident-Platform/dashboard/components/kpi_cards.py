"""
==========================================================
KPI CARDS COMPONENT

Reusable KPI cards for the AI Incident Response Platform

==========================================================
"""

from typing import Optional

import streamlit as st

from utils import (
    calculate_health,
    total_services,
    total_incidents,
    average_cpu,
    average_memory,
    severity_counts,
)

# ==========================================================
# COLORS
# ==========================================================

GREEN = "#00E676"
ORANGE = "#FFB300"
RED = "#FF5252"
BLUE = "#42A5F5"


# ==========================================================
# HELPERS
# ==========================================================

def _health_colour(value: float) -> str:

    if value >= 90:
        return GREEN

    if value >= 70:
        return ORANGE

    return RED


def _metric_card(
    title: str,
    value,
    icon: str,
    colour: str = BLUE,
    delta: Optional[str] = None,
):
    """
    Render a single KPI card.
    """

    delta_html = ""

    if delta:
        delta_html = f"""
        <div style="
            font-size:14px;
            color:#9CA3AF;
            margin-top:6px;
        ">
            {delta}
        </div>
        """

    st.markdown(
        f"""
<div style="
background:#161B22;
padding:18px;
border-radius:14px;
border:1px solid #30363D;
height:145px;
">

<div style="
font-size:18px;
margin-bottom:12px;
">

{icon} {title}

</div>

<div style="
font-size:34px;
font-weight:bold;
color:{colour};
">

{value}

</div>

{delta_html}

</div>
""",
        unsafe_allow_html=True,
    )


# ==========================================================
# MAIN KPI ROW
# ==========================================================

def render_kpi_cards():

    sev = severity_counts()

    critical = sev.get("CRITICAL", 0)
    high = sev.get("HIGH", 0)

    health = calculate_health()

    cols = st.columns(6)

    with cols[0]:

        _metric_card(
            "Health",
            f"{health:.1f}%",
            "❤️",
            _health_colour(health),
        )

    with cols[1]:

        _metric_card(
            "Services",
            total_services(),
            "📦",
            BLUE,
        )

    with cols[2]:

        _metric_card(
            "Critical",
            critical,
            "🚨",
            RED,
        )

    with cols[3]:

        _metric_card(
            "High",
            high,
            "⚠️",
            ORANGE,
        )

    with cols[4]:

        _metric_card(
            "CPU",
            f"{average_cpu():.1f}%",
            "⚡",
            ORANGE,
        )

    with cols[5]:

        _metric_card(
            "Memory",
            f"{average_memory():.1f}%",
            "💾",
            BLUE,
        )


# ==========================================================
# MINI KPI ROW
# ==========================================================

def render_mini_kpis():

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Services",
        total_services()
    )

    c2.metric(
        "CPU",
        f"{average_cpu():.1f}%"
    )

    c3.metric(
        "Memory",
        f"{average_memory():.1f}%"
    )


# ==========================================================
# INCIDENT KPIs
# ==========================================================

def render_incident_kpis():

    sev = severity_counts()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Critical",
        sev.get("CRITICAL", 0)
    )

    c2.metric(
        "High",
        sev.get("HIGH", 0)
    )

    c3.metric(
        "Medium",
        sev.get("MEDIUM", 0)
    )

    c4.metric(
        "Low",
        sev.get("LOW", 0)
    )


# ==========================================================
# SERVICE KPIs
# ==========================================================

def render_service_kpis(
    cpu: float,
    memory: float,
    health: str,
):

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "CPU",
        f"{cpu:.2f}%"
    )

    c2.metric(
        "Memory",
        f"{memory:.2f}%"
    )

    c3.metric(
        "Health",
        health
    )