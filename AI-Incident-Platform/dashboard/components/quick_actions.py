"""
==========================================================
QUICK ACTIONS COMPONENT

Reusable operational actions for the AI Incident
Response Platform.

==========================================================
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from ai_client import (
    clear_history,
    self_test,
)

from utils import (
    reload_metrics,
    reload_anomalies,
)


# ==========================================================
# REFRESH
# ==========================================================

def _refresh():

    reload_metrics()

    reload_anomalies()

    st.cache_data.clear()

    st.toast(
        "Dashboard refreshed.",
        icon="✅"
    )

    st.rerun()


# ==========================================================
# AI RESET
# ==========================================================

def _clear_ai():

    clear_history()

    st.toast(
        "AI history cleared.",
        icon="🤖"
    )


# ==========================================================
# DIAGNOSTICS
# ==========================================================

def _diagnostics():

    with st.spinner("Running diagnostics..."):

        result = self_test()

    st.session_state["diagnostics"] = result

    st.toast(
        "Diagnostics completed.",
        icon="🩺"
    )


# ==========================================================
# MAIN PANEL
# ==========================================================

def render_quick_actions():

    st.subheader("⚡ Quick Actions")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        if st.button(
            "🔄 Refresh",
            use_container_width=True,
        ):
            _refresh()

    with c2:

        if st.button(
            "🤖 Reset AI",
            use_container_width=True,
        ):
            _clear_ai()

    with c3:

        if st.button(
            "🩺 Diagnostics",
            use_container_width=True,
        ):
            _diagnostics()

    with c4:

        if st.button(
            "📄 Reports",
            use_container_width=True,
        ):
            st.switch_page(
                "pages/5_Reports.py"
            )

    st.write("")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        if st.button(
            "📊 Infrastructure",
            use_container_width=True,
        ):
            st.switch_page(
                "pages/1_Infrastructure.py"
            )

    with c2:

        if st.button(
            "🚨 Incidents",
            use_container_width=True,
        ):
            st.switch_page(
                "pages/2_Incidents.py"
            )

    with c3:

        if st.button(
            "🤖 AI Copilot",
            use_container_width=True,
        ):
            st.switch_page(
                "pages/3_AI_Copilot.py"
            )

    with c4:

        if st.button(
            "🛠 Remediation",
            use_container_width=True,
        ):
            st.switch_page(
                "pages/4_Remediation.py"
            )

    st.divider()

    if "diagnostics" in st.session_state:

        with st.expander(
            "Latest Diagnostics"
        ):

            st.json(
                st.session_state["diagnostics"]
            )


# ==========================================================
# COMPACT VERSION
# ==========================================================

def render_compact_actions():

    c1, c2 = st.columns(2)

    with c1:

        if st.button(
            "🔄 Refresh",
            use_container_width=True,
        ):
            _refresh()

    with c2:

        if st.button(
            "🩺 Diagnostics",
            use_container_width=True,
        ):
            _diagnostics()


# ==========================================================
# SIDEBAR VERSION
# ==========================================================

def render_sidebar_actions():

    st.sidebar.markdown("---")

    st.sidebar.subheader("⚡ Quick Actions")

    if st.sidebar.button(
        "🔄 Refresh"
    ):
        _refresh()

    if st.sidebar.button(
        "🤖 Reset AI"
    ):
        _clear_ai()

    if st.sidebar.button(
        "🩺 Diagnostics"
    ):
        _diagnostics()


# ==========================================================
# FOOTER
# ==========================================================

def render_footer_actions():

    st.caption(
        f"Last Updated: {datetime.now().strftime('%H:%M:%S')}"
    )