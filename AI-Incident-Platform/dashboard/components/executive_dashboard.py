"""
==========================================================
EXECUTIVE DASHBOARD

Enterprise Executive Dashboard

This component assembles the reusable UI components into
the main dashboard shown on app.py.

==========================================================
"""

from __future__ import annotations

import streamlit as st

from components.kpi_cards import render_kpi_cards
from components.health_gauge import render_health_panel
from components.service_cards import render_service_grid
from components.diagnostics import render_diagnostics
from components.quick_actions import render_quick_actions

from charts import (
    executive_dashboard,
)

from ai_client import (
    dashboard_summary,
)

from utils import (
    latest_metrics,
    load_anomalies,
)


# ==========================================================
# MAIN DASHBOARD
# ==========================================================

def render_executive_dashboard():

    metrics = latest_metrics()

    anomalies = load_anomalies()

    render_kpi_section()

    st.divider()

    render_health_section()

    st.divider()

    render_ai_section(metrics)

    st.divider()

    render_chart_section(
        metrics,
        anomalies
    )

    st.divider()

    render_service_section()

    st.divider()

    render_incident_section(
        anomalies
    )

    st.divider()

    render_diagnostics_section()

    st.divider()

    render_actions()


# ==========================================================
# KPI SECTION
# ==========================================================

def render_kpi_section():

    st.subheader("Executive KPIs")

    render_kpi_cards()


# ==========================================================
# HEALTH SECTION
# ==========================================================

def render_health_section():

    st.subheader("Infrastructure Health")

    render_health_panel()


# ==========================================================
# AI SUMMARY
# ==========================================================

def render_ai_section(metrics):

    st.subheader("AI Executive Summary")

    if metrics.empty:

        st.warning(
            "No metrics available."
        )

        return

    with st.spinner(
        "Generating AI Summary..."
    ):

        summary = dashboard_summary(
            metrics
        )

    st.markdown(summary)


# ==========================================================
# CHARTS
# ==========================================================

def render_chart_section(
    metrics,
    anomalies,
):

    st.subheader("Executive Analytics")

    charts = executive_dashboard(
        metrics,
        anomalies
    )

    row1 = st.columns(2)

    with row1[0]:

        st.plotly_chart(
            charts["health"],
            use_container_width=True,
        )

    with row1[1]:

        st.plotly_chart(
            charts["summary"],
            use_container_width=True,
        )

    row2 = st.columns(2)

    with row2[0]:

        st.plotly_chart(
            charts["service_scores"],
            use_container_width=True,
        )

    with row2[1]:

        st.plotly_chart(
            charts["capacity"],
            use_container_width=True,
        )

    row3 = st.columns(2)

    with row3[0]:

        st.plotly_chart(
            charts["severity"],
            use_container_width=True,
        )

    with row3[1]:

        st.plotly_chart(
            charts["timeline"],
            use_container_width=True,
        )


# ==========================================================
# SERVICES
# ==========================================================

def render_service_section():

    st.subheader(
        "Services"
    )

    render_service_grid()


# ==========================================================
# INCIDENTS
# ==========================================================

def render_incident_section(
    anomalies,
):

    st.subheader(
        "Recent Incidents"
    )

    if anomalies.empty:

        st.success(
            "No incidents."
        )

        return

    display = anomalies.sort_values(
        "timestamp",
        ascending=False
    ).head(10)

    st.dataframe(
        display,
        use_container_width=True,
    )


# ==========================================================
# DIAGNOSTICS
# ==========================================================

def render_diagnostics_section():

    st.subheader(
        "Platform Diagnostics"
    )

    render_diagnostics()


# ==========================================================
# QUICK ACTIONS
# ==========================================================

def render_actions():

    st.subheader(
        "Quick Actions"
    )

    render_quick_actions()
    