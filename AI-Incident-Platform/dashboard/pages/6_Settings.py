
import os
import json
import subprocess
import streamlit as st

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

st.title("⚙️ Platform Settings")

CONFIG_DIR = "config"
CONFIG_FILE = os.path.join(CONFIG_DIR, "settings.json")

DEFAULT = {
    "ollama_model": "llama3.2",
    "refresh_interval": 5,
    "cpu_threshold": 80,
    "memory_threshold": 80,
    "metrics_path": "data/metrics.csv",
    "anomalies_path": "data/anomalies.csv",
    "reports_path": "reports",
    "theme": "Dark",
    "auto_refresh": True,
    "allow_remediation_execution": False
}

os.makedirs(CONFIG_DIR, exist_ok=True)

if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        settings = json.load(f)
else:
    settings = DEFAULT.copy()

st.header("General")

c1, c2 = st.columns(2)

with c1:
    settings["ollama_model"] = st.text_input(
        "Ollama Model",
        value=settings.get("ollama_model", "llama3.2")
    )

    settings["refresh_interval"] = st.slider(
        "Dashboard Refresh (seconds)",
        2, 60,
        int(settings.get("refresh_interval", 5))
    )

    settings["auto_refresh"] = st.toggle(
        "Enable Auto Refresh",
        value=settings.get("auto_refresh", True)
    )

with c2:
    settings["theme"] = st.selectbox(
        "Theme",
        ["Dark", "Light"],
        index=0 if settings.get("theme") == "Dark" else 1
    )

    settings["allow_remediation_execution"] = st.toggle(
        "Allow Remediation Command Execution",
        value=settings.get("allow_remediation_execution", False)
    )

st.header("Alert Thresholds")

t1, t2 = st.columns(2)

with t1:
    settings["cpu_threshold"] = st.slider(
        "CPU Threshold (%)",
        50, 100,
        int(settings.get("cpu_threshold", 80))
    )

with t2:
    settings["memory_threshold"] = st.slider(
        "Memory Threshold (%)",
        50, 100,
        int(settings.get("memory_threshold", 80))
    )

st.header("Paths")

settings["metrics_path"] = st.text_input(
    "Metrics CSV",
    settings.get("metrics_path")
)

settings["anomalies_path"] = st.text_input(
    "Anomalies CSV",
    settings.get("anomalies_path")
)

settings["reports_path"] = st.text_input(
    "Reports Folder",
    settings.get("reports_path")
)

st.divider()

st.header("Diagnostics")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Test Ollama"):
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                st.success("Ollama is available.")
                st.code(result.stdout)
            else:
                st.error(result.stderr)
        except Exception as e:
            st.error(str(e))

with col2:
    if st.button("Test Docker"):
        try:
            result = subprocess.run(
                ["docker", "ps"],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                st.success("Docker is running.")
                st.code(result.stdout)
            else:
                st.error(result.stderr)
        except Exception as e:
            st.error(str(e))

with col3:
    if st.button("Check Files"):
        checks = [
            settings["metrics_path"],
            settings["anomalies_path"],
            settings["reports_path"]
        ]
        for item in checks:
            if os.path.exists(item):
                st.success(f"Found: {item}")
            else:
                st.warning(f"Missing: {item}")

st.divider()

left, right = st.columns(2)

with left:
    if st.button("💾 Save Settings", type="primary"):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=4)
        st.success(f"Saved to {CONFIG_FILE}")

with right:
    if st.button("↩ Restore Defaults"):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT, f, indent=4)
        st.success("Default settings restored.")
        st.rerun()

st.divider()

st.subheader("Current Configuration")
st.json(settings)

st.caption("AI Incident Response Platform • Settings")
