# ============================================================
# 1_Infrastructure.py
# Part 1/4
# ============================================================

import os
from datetime import datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

try:
    from streamlit_autorefresh import st_autorefresh
    AUTO_REFRESH = True
except ImportError:
    AUTO_REFRESH = False


# ------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------

st.set_page_config(
    page_title="Infrastructure",
    page_icon="📈",
    layout="wide"
)

if AUTO_REFRESH:
    st_autorefresh(
        interval=5000,
        key="infra_refresh"
    )


# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

METRICS_FILE = "data/metrics.csv"
ANOMALIES_FILE = "data/anomalies.csv"


# ------------------------------------------------------------
# CUSTOM CSS
# ------------------------------------------------------------

st.markdown("""
<style>

.main{
    background:#0E1117;
}

.metric-card{
    background:#161B22;
    padding:15px;
    border-radius:15px;
    border:1px solid #2F3542;
}

.status-good{
    color:#00E676;
}

.status-warning{
    color:#FFC107;
}

.status-critical{
    color:#FF5252;
}

div[data-testid="metric-container"]{
    background:#161B22;
    border-radius:12px;
    padding:12px;
}

</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------

@st.cache_data(ttl=5)
def load_metrics():

    if not os.path.exists(METRICS_FILE):
        return pd.DataFrame()

    df = pd.read_csv(METRICS_FILE)

    if len(df):

        df["timestamp"] = pd.to_datetime(
            df["timestamp"]
        )

    return df


@st.cache_data(ttl=5)
def load_anomalies():

    if not os.path.exists(ANOMALIES_FILE):
        return pd.DataFrame()

    df = pd.read_csv(ANOMALIES_FILE)

    if len(df):

        if "timestamp" in df.columns:

            df["timestamp"] = pd.to_datetime(
                df["timestamp"]
            )

    return df


def calculate_health(latest_df, anomaly_count):

    if len(latest_df) == 0:
        return 0

    cpu = latest_df["cpu"].mean()
    mem = latest_df["memory"].mean()

    score = (
        100
        - cpu * 0.4
        - mem * 0.4
        - anomaly_count * 5
    )

    return max(0, round(score, 1))


# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

metrics = load_metrics()

if metrics.empty:

    st.error("metrics.csv not found or empty.")

    st.stop()

anomalies = load_anomalies()

latest = (
    metrics
    .sort_values("timestamp")
    .groupby("service")
    .tail(1)
)

health_score = calculate_health(
    latest,
    len(anomalies)
)

services = sorted(
    metrics["service"].unique()
)


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

st.sidebar.title("Infrastructure")

st.sidebar.success("🟢 Live Monitoring")

selected_services = st.sidebar.multiselect(

    "Services",

    services,

    default=services

)

hours = st.sidebar.slider(

    "History (Hours)",

    1,

    24,

    6

)

show_only_running = st.sidebar.toggle(

    "Only Running Containers",

    value=False

)

refresh = st.sidebar.slider(

    "Refresh (Seconds)",

    2,

    30,

    5

)

st.sidebar.markdown("---")

st.sidebar.info(

"""
Monitoring Sources

• Docker

• OpenTelemetry

• Isolation Forest

• Ollama
"""

)


# ------------------------------------------------------------
# FILTER DATA
# ------------------------------------------------------------

filtered = metrics[
    metrics["service"].isin(selected_services)
]

latest_filtered = (
    filtered
    .sort_values("timestamp")
    .groupby("service")
    .tail(1)
)

if show_only_running:

    if "state" in latest_filtered.columns:

        latest_filtered = latest_filtered[
            latest_filtered["state"] == "running"
        ]

# ============================================================
# EXECUTIVE OVERVIEW
# ============================================================

st.title("📈 Infrastructure Monitoring")

st.caption(
    "Real-time monitoring of Docker containers, infrastructure health, "
    "resource utilization and AI-powered observability."
)

# ------------------------------------------------------------
# KPI CARDS
# ------------------------------------------------------------

total_services = latest_filtered["service"].nunique()

avg_cpu = round(latest_filtered["cpu"].mean(), 2)

avg_memory = round(latest_filtered["memory"].mean(), 2)

critical = 0
high = 0
medium = 0

if len(anomalies):

    if "severity" in anomalies.columns:

        critical = len(
            anomalies[
                anomalies["severity"] == "CRITICAL"
            ]
        )

        high = len(
            anomalies[
                anomalies["severity"] == "HIGH"
            ]
        )

        medium = len(
            anomalies[
                anomalies["severity"] == "MEDIUM"
            ]
        )


col1, col2, col3, col4, col5, col6 = st.columns(6)

col1.metric(
    "❤️ Health",
    f"{health_score}%"
)

col2.metric(
    "📦 Services",
    total_services
)

col3.metric(
    "🚨 Critical",
    critical
)

col4.metric(
    "⚠ High",
    high
)

col5.metric(
    "CPU",
    f"{avg_cpu}%"
)

col6.metric(
    "Memory",
    f"{avg_memory}%"
)

st.divider()

# ------------------------------------------------------------
# HEALTH GAUGE
# ------------------------------------------------------------

g1, g2 = st.columns([1, 2])

with g1:

    gauge = go.Figure(
        go.Indicator(

            mode="gauge+number",

            value=health_score,

            title={
                "text":"Infrastructure Health"
            },

            gauge={

                "axis":{
                    "range":[0,100]
                },

                "bar":{
                    "color":"limegreen"
                },

                "steps":[

                    {
                        "range":[0,40],
                        "color":"#8B0000"
                    },

                    {
                        "range":[40,70],
                        "color":"#B8860B"
                    },

                    {
                        "range":[70,100],
                        "color":"#006400"
                    }

                ]
            }
        )
    )

    st.plotly_chart(
        gauge,
        use_container_width=True
    )


with g2:

    st.subheader("Infrastructure Summary")

    if health_score >= 85:

        st.success(
            "Infrastructure is healthy."
        )

    elif health_score >= 60:

        st.warning(
            "Infrastructure is under moderate load."
        )

    else:

        st.error(
            "Infrastructure health is poor."
        )

    st.markdown(f"""

**Current Status**

- Active Services: **{total_services}**
- Average CPU: **{avg_cpu}%**
- Average Memory: **{avg_memory}%**
- Critical Incidents: **{critical}**
- High Incidents: **{high}**
- Medium Incidents: **{medium}**

""")

st.divider()

# ------------------------------------------------------------
# ACTIVE INCIDENT
# ------------------------------------------------------------

st.subheader("🚨 Active Incident")

if len(anomalies):

    latest_incident = anomalies.sort_values(
        "timestamp"
    ).iloc[-1]

    left, right = st.columns([1,2])

    with left:

        st.metric(
            "Service",
            latest_incident["service"]
        )

        if "severity" in latest_incident:

            st.metric(
                "Severity",
                latest_incident["severity"]
            )

        st.metric(
            "CPU",
            f"{latest_incident['cpu']:.2f}%"
        )

        st.metric(
            "Memory",
            f"{latest_incident['memory']:.2f}%"
        )

        if "health" in latest_incident:

            st.metric(
                "Health",
                latest_incident["health"]
            )

    with right:

        if "severity" in latest_incident:

            severity = latest_incident["severity"]

            if severity == "CRITICAL":

                st.error(
                    "Immediate intervention recommended."
                )

            elif severity == "HIGH":

                st.warning(
                    "High resource utilization detected."
                )

            else:

                st.info(
                    "Monitor this service."
                )

        st.markdown(f"""

### AI Summary

The latest incident occurred on **{latest_incident['service']}**.

Current CPU utilization is **{latest_incident['cpu']:.2f}%**
while memory utilization is **{latest_incident['memory']:.2f}%**.

Review AI analysis from the **Incidents**
page for complete root-cause analysis.

""")

else:

    st.success(
        "No active incidents detected."
    )

st.divider()

# ------------------------------------------------------------
# LIVE SERVICE CARDS
# ------------------------------------------------------------

st.subheader("📦 Live Services")

cards = st.columns(3)

for index, (_, row) in enumerate(
    latest_filtered.iterrows()
):

    card = cards[index % 3]

    with card:

        status = "🟢"

        if row["cpu"] > 80:

            status = "🟡"

        if row["cpu"] > 95:

            status = "🔴"

        st.markdown(f"""
### {status} {row['service']}

**CPU**

{row['cpu']:.2f}%

**Memory**

{row['memory']:.2f}%
""")

        if "state" in row:

            st.write(
                f"State: {row['state']}"
            )

        if "health" in row:

            st.write(
                f"Health: {row['health']}"
            )

st.divider()

# ============================================================
# RESOURCE ANALYTICS
# ============================================================

st.header("📊 Resource Analytics")

left, right = st.columns(2)

# ------------------------------------------------------------
# CPU Timeline
# ------------------------------------------------------------

with left:

    cpu_fig = px.line(
        filtered,
        x="timestamp",
        y="cpu",
        color="service",
        markers=False,
        title="CPU Usage Over Time"
    )

    cpu_fig.update_layout(
        height=420,
        hovermode="x unified",
        legend_title="Service"
    )

    cpu_fig.update_yaxes(
        title="CPU (%)"
    )

    st.plotly_chart(
        cpu_fig,
        use_container_width=True
    )


# ------------------------------------------------------------
# Memory Timeline
# ------------------------------------------------------------

with right:

    mem_fig = px.line(
        filtered,
        x="timestamp",
        y="memory",
        color="service",
        markers=False,
        title="Memory Usage Over Time"
    )

    mem_fig.update_layout(
        height=420,
        hovermode="x unified",
        legend_title="Service"
    )

    mem_fig.update_yaxes(
        title="Memory (%)"
    )

    st.plotly_chart(
        mem_fig,
        use_container_width=True
    )


st.divider()


# ============================================================
# TOP RESOURCE CONSUMERS
# ============================================================

st.header("🔥 Top Resource Consumers")

cpu_col, mem_col = st.columns(2)


# ------------------------------------------------------------
# TOP CPU
# ------------------------------------------------------------

with cpu_col:

    cpu_latest = latest_filtered.sort_values(
        "cpu",
        ascending=False
    ).head(10)

    fig = px.bar(

        cpu_latest,

        x="cpu",

        y="service",

        orientation="h",

        color="cpu",

        title="Top CPU Consumers",

        color_continuous_scale="Reds"

    )

    fig.update_layout(height=500)

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ------------------------------------------------------------
# TOP MEMORY
# ------------------------------------------------------------

with mem_col:

    mem_latest = latest_filtered.sort_values(

        "memory",

        ascending=False

    ).head(10)

    fig = px.bar(

        mem_latest,

        x="memory",

        y="service",

        orientation="h",

        color="memory",

        title="Top Memory Consumers",

        color_continuous_scale="Blues"

    )

    fig.update_layout(height=500)

    st.plotly_chart(

        fig,

        use_container_width=True

    )


st.divider()


# ============================================================
# RESOURCE HEATMAP
# ============================================================

st.header("🌡 Infrastructure Heatmap")

heatmap = latest_filtered.copy()

heatmap = heatmap.set_index(
    "service"
)[["cpu","memory"]]

fig = px.imshow(

    heatmap,

    text_auto=".1f",

    aspect="auto",

    color_continuous_scale="Turbo",

    title="CPU / Memory Heatmap"

)

fig.update_layout(

    height=500

)

st.plotly_chart(

    fig,

    use_container_width=True

)


st.divider()


# ============================================================
# SERVICE RESOURCE DISTRIBUTION
# ============================================================

st.header("📦 Service Resource Distribution")

service = st.selectbox(

    "Select Service",

    sorted(filtered["service"].unique())

)

service_df = filtered[

    filtered["service"] == service

]

left, right = st.columns(2)

with left:

    fig = px.area(

        service_df,

        x="timestamp",

        y="cpu",

        title=f"{service} CPU History"

    )

    fig.update_layout(

        height=350

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )


with right:

    fig = px.area(

        service_df,

        x="timestamp",

        y="memory",

        title=f"{service} Memory History"

    )

    fig.update_layout(

        height=350

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )


st.divider()


# ============================================================
# RESOURCE STATISTICS
# ============================================================

st.header("📈 Resource Statistics")

stats = latest_filtered[

    [

        "service",

        "cpu",

        "memory"

    ]

].copy()

stats["CPU Rank"] = stats["cpu"].rank(

    ascending=False

)

stats["Memory Rank"] = stats["memory"].rank(

    ascending=False

)

stats["Resource Score"] = (

    stats["cpu"] * 0.5 +

    stats["memory"] * 0.5

).round(2)

stats = stats.sort_values(

    "Resource Score",

    ascending=False

)

st.dataframe(

    stats,

    use_container_width=True,

    height=450

)

st.divider()

# ============================================================
# INCIDENT TIMELINE
# ============================================================

st.header("🚨 Incident Timeline")

if not anomalies.empty:

    if "severity" in anomalies.columns:

        fig = px.scatter(

            anomalies,

            x="timestamp",

            y="service",

            color="severity",

            size="cpu",

            hover_data=[
                "memory"
            ],

            title="Detected Incidents"

        )

    else:

        fig = px.scatter(

            anomalies,

            x="timestamp",

            y="service",

            size="cpu",

            title="Detected Incidents"

        )

    fig.update_layout(
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.success("No anomalies detected.")


st.divider()


# ============================================================
# LIVE CONTAINER STATUS
# ============================================================

st.header("📋 Live Container Status")

status_table = latest_filtered.copy()

columns = [
    "service",
    "cpu",
    "memory"
]

for extra in [
    "state",
    "health",
    "status"
]:

    if extra in status_table.columns:

        columns.append(extra)

status_table = status_table[
    columns
].sort_values(
    "cpu",
    ascending=False
)

st.dataframe(
    status_table,
    use_container_width=True,
    height=400
)


st.divider()


# ============================================================
# AI INSIGHTS
# ============================================================

st.header("🤖 AI Infrastructure Insights")

cpu_avg = latest_filtered["cpu"].mean()
mem_avg = latest_filtered["memory"].mean()

messages = []

if cpu_avg > 80:
    messages.append(
        "High average CPU usage detected across services."
    )

if mem_avg > 80:
    messages.append(
        "High memory utilization detected."
    )

if critical > 0:
    messages.append(
        f"{critical} critical incidents require immediate attention."
    )

if high > 0:
    messages.append(
        f"{high} high-severity incidents should be investigated."
    )

if not messages:
    messages.append(
        "Infrastructure is operating normally."
    )

for item in messages:

    st.info(item)

st.markdown("""

### Recommended Actions

- Review services with CPU usage above 80%
- Check memory utilization trends
- Investigate recurring anomalies
- Review AI-generated incident reports
- Validate container health before scaling
- Monitor infrastructure continuously

""")


st.divider()


# ============================================================
# INFRASTRUCTURE FLOW
# ============================================================

st.header("🌐 Infrastructure Flow")

flow = """
```text
Docker Containers
        │
        ▼
Metrics Collector
        │
        ▼
metrics.csv
        │
        ▼
Isolation Forest ML
        │
        ▼
anomalies.csv
        │
        ▼
Ollama AI Analysis
        │
        ▼
Remediation Engine
        │
        ▼
Streamlit Dashboard
```
"""