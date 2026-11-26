"""
==========================================================
HEALTH GAUGE COMPONENT

Reusable Plotly gauges for the AI Incident Response Platform.

==========================================================
"""

import plotly.graph_objects as go
import streamlit as st

from utils import (
    calculate_health,
    average_cpu,
    average_memory,
)


# ==========================================================
# COLORS
# ==========================================================

GREEN = "#00E676"
YELLOW = "#FFC107"
RED = "#FF5252"
BLUE = "#42A5F5"

BACKGROUND = "#161B22"


# ==========================================================
# INTERNAL
# ==========================================================

def _create_gauge(
    value: float,
    title: str,
    color: str,
    maximum: int = 100,
):

    fig = go.Figure()

    fig.add_trace(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={
                "suffix": "%",
                "font": {
                    "size": 42
                },
            },
            title={
                "text": f"<b>{title}</b>",
                "font": {
                    "size": 22
                },
            },
            gauge={
                "axis": {
                    "range": [0, maximum]
                },
                "bar": {
                    "color": color,
                    "thickness": 0.35,
                },
                "steps": [
                    {
                        "range": [0, 60],
                        "color": "#4CAF50"
                    },
                    {
                        "range": [60, 80],
                        "color": "#FFC107"
                    },
                    {
                        "range": [80, maximum],
                        "color": "#E53935"
                    },
                ],
                "threshold": {
                    "line": {
                        "color": "white",
                        "width": 4,
                    },
                    "thickness": 0.8,
                    "value": value,
                },
            },
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=320,
        margin=dict(
            l=20,
            r=20,
            t=50,
            b=20,
        ),
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,
        font=dict(
            color="white"
        ),
    )

    return fig


# ==========================================================
# HEALTH
# ==========================================================

def render_health_gauge():

    value = calculate_health()

    if value >= 90:
        colour = GREEN
    elif value >= 70:
        colour = YELLOW
    else:
        colour = RED

    st.plotly_chart(
        _create_gauge(
            value=value,
            title="Infrastructure Health",
            color=colour,
        ),
        use_container_width=True,
    )


# ==========================================================
# CPU
# ==========================================================

def render_cpu_gauge():

    value = average_cpu()

    if value >= 90:
        colour = RED
    elif value >= 70:
        colour = YELLOW
    else:
        colour = GREEN

    st.plotly_chart(
        _create_gauge(
            value=value,
            title="Average CPU",
            color=colour,
        ),
        use_container_width=True,
    )


# ==========================================================
# MEMORY
# ==========================================================

def render_memory_gauge():

    value = average_memory()

    if value >= 90:
        colour = RED
    elif value >= 70:
        colour = YELLOW
    else:
        colour = BLUE

    st.plotly_chart(
        _create_gauge(
            value=value,
            title="Average Memory",
            color=colour,
        ),
        use_container_width=True,
    )


# ==========================================================
# CUSTOM
# ==========================================================

def render_custom_gauge(
    title: str,
    value: float,
    maximum: int = 100,
):

    if value >= maximum * 0.9:
        colour = RED
    elif value >= maximum * 0.7:
        colour = YELLOW
    else:
        colour = GREEN

    st.plotly_chart(
        _create_gauge(
            value=value,
            title=title,
            color=colour,
            maximum=maximum,
        ),
        use_container_width=True,
    )


# ==========================================================
# DASHBOARD PANEL
# ==========================================================

def render_health_panel():

    col1, col2, col3 = st.columns(3)

    with col1:
        render_health_gauge()

    with col2:
        render_cpu_gauge()

    with col3:
        render_memory_gauge()