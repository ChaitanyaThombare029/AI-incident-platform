"""
==========================================================
HEADER COMPONENT

Reusable header for every page.

==========================================================
"""

from datetime import datetime

import streamlit as st

from utils import (
    calculate_health,
    total_services
)

from ai_client import current_model


# ======================================================
# HELPERS
# ======================================================

def _status_colour(health: float):

    if health >= 90:
        return "#00E676"

    if health >= 70:
        return "#FFC107"

    return "#FF5252"


# ======================================================
# HEADER
# ======================================================

def render_header(
    page_title: str,
    page_icon: str = "🚨"
):
    """
    Render the application header.

    Parameters
    ----------
    page_title : str
        Title displayed on the page.

    page_icon : str
        Emoji displayed beside the title.
    """

    health = calculate_health()

    services = total_services()

    model = current_model()

    now = datetime.now().strftime(
        "%d %b %Y  •  %H:%M:%S"
    )

    colour = _status_colour(
        health
    )

    st.markdown(
        f"""
<div
style="
padding:18px;
border-radius:14px;
background:#161B22;
border:1px solid #30363D;
">

<h1 style="margin-bottom:0;">
{page_icon} {page_title}
</h1>

<p style="
margin-top:4px;
color:#9CA3AF;
">

Enterprise AI Incident Response Platform

</p>

</div>
""",
        unsafe_allow_html=True,
    )

    st.write("")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.markdown(
            f"""
<div style="
padding:15px;
border-radius:12px;
background:#1F2937;
">

### ❤️ Health

<span style="
font-size:26px;
font-weight:bold;
color:{colour};
">

{health:.1f}%

</span>

</div>
""",
            unsafe_allow_html=True,
        )

    with col2:

        st.markdown(
            f"""
<div style="
padding:15px;
border-radius:12px;
background:#1F2937;
">

### 📦 Services

<span style="
font-size:26px;
font-weight:bold;
">

{services}

</span>

</div>
""",
            unsafe_allow_html=True,
        )

    with col3:

        st.markdown(
            f"""
<div style="
padding:15px;
border-radius:12px;
background:#1F2937;
">

### 🤖 AI Model

<span style="
font-size:18px;
font-weight:bold;
">

{model}

</span>

</div>
""",
            unsafe_allow_html=True,
        )

    with col4:

        st.markdown(
            f"""
<div style="
padding:15px;
border-radius:12px;
background:#1F2937;
">

### 🟢 Status

<span style="
font-size:18px;
font-weight:bold;
color:#00E676;
">

ONLINE

</span>

<br>

<small>

{now}

</small>

</div>
""",
            unsafe_allow_html=True,
        )

    st.divider()