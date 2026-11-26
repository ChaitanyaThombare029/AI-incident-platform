"""
==========================================================
CHART PANELS

Reusable chart layouts for every page.

==========================================================
"""

import streamlit as st

from charts import (
    cpu_bar_chart,
    memory_bar_chart,
    cpu_trend,
    memory_trend,
    cpu_memory_heatmap,
    cpu_memory_scatter,
    severity_pie,
    incident_timeline,
    health_pie,
    cpu_gauge,
    memory_gauge,
    critical_services_chart,
)


# ==========================================================
# EXECUTIVE DASHBOARD
# ==========================================================

def executive_panel():

    st.subheader("📊 Executive Overview")

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            cpu_gauge(),
            use_container_width=True,
        )

    with col2:

        st.plotly_chart(
            memory_gauge(),
            use_container_width=True,
        )

    st.plotly_chart(
        cpu_trend(),
        use_container_width=True,
    )

    st.plotly_chart(
        memory_trend(),
        use_container_width=True,
    )


# ==========================================================
# INFRASTRUCTURE
# ==========================================================

def infrastructure_panel():

    st.subheader("Infrastructure Usage")

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            cpu_bar_chart(),
            use_container_width=True,
        )

    with col2:

        st.plotly_chart(
            memory_bar_chart(),
            use_container_width=True,
        )

    st.plotly_chart(
        cpu_memory_scatter(),
        use_container_width=True,
    )

    st.plotly_chart(
        cpu_memory_heatmap(),
        use_container_width=True,
    )


# ==========================================================
# INCIDENTS
# ==========================================================

def incidents_panel():

    st.subheader("Incident Analytics")

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            severity_pie(),
            use_container_width=True,
        )

    with col2:

        st.plotly_chart(
            critical_services_chart(),
            use_container_width=True,
        )

    st.plotly_chart(
        incident_timeline(),
        use_container_width=True,
    )


# ==========================================================
# HEALTH
# ==========================================================

def health_panel():

    st.subheader("Platform Health")

    st.plotly_chart(
        health_pie(),
        use_container_width=True,
    )


# ==========================================================
# SERVICE DETAILS
# ==========================================================

def service_panel():

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            cpu_bar_chart(),
            use_container_width=True,
        )

    with col2:

        st.plotly_chart(
            memory_bar_chart(),
            use_container_width=True,
        )

    st.plotly_chart(
        cpu_trend(),
        use_container_width=True,
    )

    st.plotly_chart(
        memory_trend(),
        use_container_width=True,
    )


# ==========================================================
# REPORTS
# ==========================================================

def reports_panel():

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            severity_pie(),
            use_container_width=True,
        )

    with col2:

        st.plotly_chart(
            health_pie(),
            use_container_width=True,
        )

    st.plotly_chart(
        incident_timeline(),
        use_container_width=True,
    )


# ==========================================================
# ALL CHARTS
# ==========================================================

def full_dashboard():

    executive_panel()

    st.divider()

    infrastructure_panel()

    st.divider()

    incidents_panel()

    st.divider()

    health_panel()