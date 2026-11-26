
import os
import glob
import pandas as pd
import streamlit as st
import plotly.express as px

try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=5000, key="incidents_refresh")
except Exception:
    pass

st.set_page_config(page_title="Incident Management", page_icon="🚨", layout="wide")

st.title("🚨 Incident Management")

ANOMALIES = "data/anomalies.csv"
REPORTS = "reports"

if not os.path.exists(ANOMALIES):
    st.warning("No anomalies.csv found.")
    st.stop()

df = pd.read_csv(ANOMALIES)

if df.empty:
    st.success("No incidents detected.")
    st.stop()

if "timestamp" in df.columns:
    df["timestamp"] = pd.to_datetime(df["timestamp"])

st.sidebar.header("Filters")

if "severity" in df.columns:
    severities = sorted(df["severity"].unique())
    selected_severity = st.sidebar.multiselect(
        "Severity",
        severities,
        default=severities
    )
    filtered = df[df["severity"].isin(selected_severity)]
else:
    filtered = df

services = sorted(filtered["service"].unique())
selected_services = st.sidebar.multiselect(
    "Services",
    services,
    default=services
)

filtered = filtered[filtered["service"].isin(selected_services)]

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Incidents", len(filtered))

if "severity" in filtered.columns:
    c2.metric("Critical",
              int((filtered["severity"] == "CRITICAL").sum()))
    c3.metric("High",
              int((filtered["severity"] == "HIGH").sum()))
    c4.metric("Medium",
              int((filtered["severity"] == "MEDIUM").sum()))

st.header("Latest Incident")

latest = filtered.sort_values("timestamp").iloc[-1]

left, right = st.columns([2,3])

with left:
    st.metric("Service", latest["service"])
    if "severity" in latest:
        st.metric("Severity", latest["severity"])
    st.metric("CPU", f"{latest['cpu']:.2f}%")
    st.metric("Memory", f"{latest['memory']:.2f}%")

    if "health" in latest:
        st.metric("Health", latest["health"])

with right:
    reports = sorted(glob.glob(os.path.join(REPORTS, "*.md")), reverse=True)

    if reports:
        with open(reports[0], encoding="utf-8") as f:
            st.markdown(f.read())
    else:
        st.info("No AI report available.")

st.header("Incident Timeline")

color = "severity" if "severity" in filtered.columns else None

fig = px.scatter(
    filtered,
    x="timestamp",
    y="service",
    color=color,
    size="cpu",
    hover_data=["memory"],
    title="Incident Timeline"
)

st.plotly_chart(fig, use_container_width=True)

if "severity" in filtered.columns:
    st.header("Severity Distribution")

    fig = px.pie(
        filtered,
        names="severity",
        title="Severity Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

st.header("Incident Cards")

for _, row in filtered.sort_values("timestamp", ascending=False).head(20).iterrows():

    sev = row["severity"] if "severity" in row else "UNKNOWN"

    if sev == "CRITICAL":
        st.error(
            f"🚨 {row['service']} | CPU {row['cpu']:.1f}% | Memory {row['memory']:.1f}%"
        )
    elif sev == "HIGH":
        st.warning(
            f"⚠ {row['service']} | CPU {row['cpu']:.1f}% | Memory {row['memory']:.1f}%"
        )
    else:
        st.info(
            f"ℹ {row['service']} | CPU {row['cpu']:.1f}% | Memory {row['memory']:.1f}%"
        )

    with st.expander(f"View details - {row['service']}"):

        st.write(f"**Timestamp:** {row['timestamp']}")
        st.write(f"**CPU:** {row['cpu']:.2f}%")
        st.write(f"**Memory:** {row['memory']:.2f}%")

        if "state" in row:
            st.write(f"**State:** {row['state']}")

        if "health" in row:
            st.write(f"**Health:** {row['health']}")

        if "severity" in row:
            st.write(f"**Severity:** {row['severity']}")

        scripts = sorted(
            glob.glob(os.path.join(REPORTS, "remediation*.sh")),
            reverse=True
        )

        if scripts:
            st.markdown("### Latest Remediation Script")
            with open(scripts[0], encoding="utf-8") as f:
                st.code(f.read(), language="bash")

st.header("Incident Table")
st.dataframe(filtered.sort_values("timestamp", ascending=False),
             use_container_width=True)

st.caption("Incident Management • Isolation Forest • Ollama • Streamlit")
