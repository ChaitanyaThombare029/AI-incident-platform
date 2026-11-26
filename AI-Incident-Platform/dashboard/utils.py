from pathlib import Path
import pandas as pd
import streamlit as st

# -------------------------------------------------
# Paths
# -------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

DATA_FOLDER = ROOT / "data"

METRICS_FILE = DATA_FOLDER / "metrics.csv"
ANOMALIES_FILE = DATA_FOLDER / "anomalies.csv"

# -------------------------------------------------
# Load Metrics
# -------------------------------------------------

@st.cache_data(ttl=5)
def load_metrics():

    if not METRICS_FILE.exists():
        return pd.DataFrame()

    df = pd.read_csv(METRICS_FILE)

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df


# -------------------------------------------------
# Load Anomalies
# -------------------------------------------------

@st.cache_data(ttl=5)
def load_anomalies():

    if not ANOMALIES_FILE.exists():
        return pd.DataFrame()

    df = pd.read_csv(ANOMALIES_FILE)

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df


# -------------------------------------------------
# Latest Snapshot
# -------------------------------------------------

def latest_metrics():

    df = load_metrics()

    if df.empty:
        return df

    latest = (
        df.sort_values("timestamp")
          .groupby("service")
          .tail(1)
          .reset_index(drop=True)
    )

    return latest


# -------------------------------------------------
# Overall Health
# -------------------------------------------------

def calculate_health():

    latest = latest_metrics()

    if latest.empty:
        return 0

    healthy = (
        latest["health"]
        .astype(str)
        .str.lower()
        .eq("healthy")
        .sum()
    )

    return round((healthy / len(latest)) * 100, 1)


# -------------------------------------------------
# Counts
# -------------------------------------------------

def total_services():

    return len(latest_metrics())


def total_records():

    return len(load_metrics())


def total_incidents():

    return len(load_anomalies())


# -------------------------------------------------
# Average Usage
# -------------------------------------------------

def average_cpu():

    latest = latest_metrics()

    if latest.empty:
        return 0

    return round(latest["cpu"].mean(), 2)


def average_memory():

    latest = latest_metrics()

    if latest.empty:
        return 0

    return round(latest["memory"].mean(), 2)


# -------------------------------------------------
# Severity Counts
# -------------------------------------------------

def severity_counts():

    df = load_anomalies()

    if df.empty:
        return {}

    return df["severity"].value_counts().to_dict()


# -------------------------------------------------
# Critical Incidents
# -------------------------------------------------

def critical_incidents():

    df = load_anomalies()

    if df.empty:
        return pd.DataFrame()

    return df[df["severity"] == "CRITICAL"]


# -------------------------------------------------
# Top CPU
# -------------------------------------------------

def top_cpu(n=10):

    latest = latest_metrics()

    if latest.empty:
        return latest

    return latest.sort_values(
        "cpu",
        ascending=False
    ).head(n)


# -------------------------------------------------
# Top Memory
# -------------------------------------------------

def top_memory(n=10):

    latest = latest_metrics()

    if latest.empty:
        return latest

    return latest.sort_values(
        "memory",
        ascending=False
    ).head(n)


# -------------------------------------------------
# Recent Metrics
# -------------------------------------------------

def recent_metrics(limit=20):

    df = load_metrics()

    if df.empty:
        return df

    return (
        df.sort_values("timestamp", ascending=False)
          .head(limit)
    )


# -------------------------------------------------
# Recent Incidents
# -------------------------------------------------

def recent_incidents(limit=20):

    df = load_anomalies()

    if df.empty:
        return df

    return (
        df.sort_values("timestamp", ascending=False)
          .head(limit)
    )


# -------------------------------------------------
# Color Helpers
# -------------------------------------------------

def cpu_color(cpu):

    if cpu >= 90:
        return "red"

    if cpu >= 70:
        return "orange"

    return "green"


def memory_color(mem):

    if mem >= 90:
        return "red"

    if mem >= 70:
        return "orange"

    return "green"


def health_color(value):

    value = str(value).lower()

    if value == "healthy":
        return "green"

    if value == "unhealthy":
        return "red"

    return "orange"