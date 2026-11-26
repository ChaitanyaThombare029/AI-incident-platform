"""
==========================================================
SERVICE CARDS COMPONENT

Reusable service cards for the AI Incident Response Platform.
==========================================================
"""

import streamlit as st
import pandas as pd

from utils import latest_metrics
from ai_client import (
    analyze_service,
    remediation_plan,
)

# ==========================================================
# COLORS
# ==========================================================

GREEN = "#00E676"
YELLOW = "#FFC107"
RED = "#FF5252"


# ==========================================================
# HELPERS
# ==========================================================

def _progress_colour(value):

    if value >= 90:
        return RED

    if value >= 70:
        return YELLOW

    return GREEN


def _status_icon(health):

    h = str(health).lower()

    if h == "healthy":
        return "🟢"

    if h == "warning":
        return "🟡"

    return "🔴"


# ==========================================================
# SINGLE CARD
# ==========================================================

def render_service_card(row: pd.Series):

    service = row["service"]

    cpu = float(row["cpu"])

    memory = float(row["memory"])

    health = row.get("health", "Unknown")

    state = row.get("state", "Unknown")

    timestamp = row.get("timestamp", "")

    with st.container(border=True):

        st.subheader(
            f"{_status_icon(health)} {service}"
        )

        left, right = st.columns(2)

        with left:

            st.metric(
                "CPU",
                f"{cpu:.1f}%"
            )

        with right:

            st.metric(
                "Memory",
                f"{memory:.1f}%"
            )

        st.progress(cpu / 100)

        st.caption("CPU Usage")

        st.progress(memory / 100)

        st.caption("Memory Usage")

        st.write(
            f"**Health:** {health}"
        )

        st.write(
            f"**State:** {state}"
        )

        if timestamp != "":
            st.caption(
                f"Updated: {timestamp}"
            )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "🤖 Analyze",
                key=f"analyse_{service}",
                use_container_width=True,
            ):

                with st.spinner(
                    "Analyzing..."
                ):

                    df = latest_metrics()

                    analysis = analyze_service(
                        service,
                        df
                    )

                st.markdown(analysis)

        with col2:

            if st.button(
                "🛠 Remediation",
                key=f"fix_{service}",
                use_container_width=True,
            ):

                with st.spinner(
                    "Generating..."
                ):

                    remediation = remediation_plan(
                        row
                    )

                st.markdown(remediation)

        with st.expander("Details"):

            st.json(
                row.to_dict()
            )


# ==========================================================
# GRID
# ==========================================================

def render_service_grid():

    latest = latest_metrics()

    if latest.empty:

        st.warning(
            "No services found."
        )

        return

    cols = st.columns(3)

    for index, (_, row) in enumerate(
        latest.iterrows()
    ):

        with cols[index % 3]:

            render_service_card(row)


# ==========================================================
# SINGLE SERVICE
# ==========================================================

def render_single_service(service_name):

    latest = latest_metrics()

    service = latest[
        latest["service"] == service_name
    ]

    if service.empty:

        st.error(
            "Service not found."
        )

        return

    render_service_card(
        service.iloc[0]
    )