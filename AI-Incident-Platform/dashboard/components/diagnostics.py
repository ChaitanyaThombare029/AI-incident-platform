"""
==========================================================
DIAGNOSTICS COMPONENT

Reusable diagnostics panel for the
AI Incident Response Platform.

==========================================================
"""

from datetime import datetime

import streamlit as st

from ai_client import diagnostics
from utils import (
    total_services,
    total_incidents,
    calculate_health,
)


# ==========================================================
# STATUS BADGE
# ==========================================================

def _status(value: bool):

    if value:
        st.success("Connected")

    else:
        st.error("Offline")


# ==========================================================
# MAIN
# ==========================================================

def render_diagnostics():

    diag = diagnostics()

    left, right = st.columns(2)

    with left:

        st.markdown("### 🤖 AI")

        _status(diag["connected"])

        st.metric(
            "Model",
            diag["model"]
        )

        st.metric(
            "Conversation Length",
            diag["history_length"]
        )

        st.metric(
            "Retry Limit",
            diag["max_retries"]
        )

    with right:

        st.markdown("### 📦 Platform")

        st.metric(
            "Services",
            total_services()
        )

        st.metric(
            "Incidents",
            total_incidents()
        )

        st.metric(
            "Health",
            f"{calculate_health():.1f}%"
        )

        st.metric(
            "Updated",
            datetime.now().strftime("%H:%M:%S")
        )

    st.divider()

    with st.expander(
        "Advanced Diagnostics"
    ):

        st.json(diag)


# ==========================================================
# COMPACT
# ==========================================================

def render_compact():

    diag = diagnostics()

    cols = st.columns(4)

    cols[0].metric(
        "AI",
        "Online" if diag["connected"] else "Offline"
    )

    cols[1].metric(
        "Model",
        diag["model"]
    )

    cols[2].metric(
        "Services",
        total_services()
    )

    cols[3].metric(
        "Health",
        f"{calculate_health():.1f}%"
    )