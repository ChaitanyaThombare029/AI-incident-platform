"""
==========================================================
SIDEBAR COMPONENT

Reusable sidebar for the AI Incident Response Platform.

==========================================================
"""

from datetime import datetime
import streamlit as st

from utils import (
    calculate_health,
    total_services,
    total_incidents
)

from ai_client import (
    current_model,
    diagnostics
)


# ======================================================
# SIDEBAR
# ======================================================

def render_sidebar():

    with st.sidebar:

        st.title("🚨 AI Platform")

        st.caption("Enterprise AIOps Dashboard")

        st.divider()

        # =====================================
        # Platform Status
        # =====================================

        health = calculate_health()

        if health >= 90:
            st.success("🟢 Platform Healthy")
        elif health >= 70:
            st.warning("🟡 Platform Warning")
        else:
            st.error("🔴 Platform Critical")

        st.metric(
            "Infrastructure Health",
            f"{health:.1f}%"
        )

        st.metric(
            "Services",
            total_services()
        )

        st.metric(
            "Incidents",
            total_incidents()
        )

        st.divider()

        # =====================================
        # AI
        # =====================================

        st.subheader("🤖 AI")

        st.write(
            f"**Model:** `{current_model()}`"
        )

        diag = diagnostics()

        if diag["connected"]:
            st.success("Ollama Connected")
        else:
            st.error("Ollama Offline")

        st.divider()

        # =====================================
        # Dashboard Settings
        # =====================================

        st.subheader("⚙ Dashboard")

        refresh = st.slider(
            "Refresh Interval (sec)",
            2,
            60,
            5,
            key="refresh_interval"
        )

        auto_refresh = st.toggle(
            "Auto Refresh",
            value=True,
            key="auto_refresh"
        )

        st.session_state["refresh_interval"] = refresh
        st.session_state["auto_refresh"] = auto_refresh

        st.divider()

        # =====================================
        # Filters
        # =====================================

        st.subheader("🔍 Global Filters")

        cpu_threshold = st.slider(
            "CPU Alert %",
            50,
            100,
            80,
            key="cpu_threshold"
        )

        memory_threshold = st.slider(
            "Memory Alert %",
            50,
            100,
            80,
            key="memory_threshold"
        )

        st.session_state["cpu_threshold"] = cpu_threshold
        st.session_state["memory_threshold"] = memory_threshold

        st.divider()

        # =====================================
        # Quick Actions
        # =====================================

        st.subheader("⚡ Quick Actions")

        if st.button(
            "🔄 Refresh Data",
            use_container_width=True
        ):
            st.cache_data.clear()
            st.rerun()

        if st.button(
            "🧹 Clear AI Cache",
            use_container_width=True
        ):
            if "chat_history" in st.session_state:
                st.session_state["chat_history"] = []
            st.success("AI chat history cleared.")

        st.divider()

        # =====================================
        # Diagnostics
        # =====================================

        st.subheader("🩺 Diagnostics")

        st.write(
            f"**AI Client:** {'✅' if diag['connected'] else '❌'}"
        )

        st.write(
            f"**Model:** {diag['model']}"
        )

        st.write(
            f"**Retries:** {diag['max_retries']}"
        )

        st.write(
            f"**History:** {diag['history_length']}"
        )

        st.divider()

        # =====================================
        # Footer
        # =====================================

        st.caption(
            f"Updated: {datetime.now().strftime('%H:%M:%S')}"
        )

        st.caption("Version 2.0")