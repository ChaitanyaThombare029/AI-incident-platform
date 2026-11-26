
import os
import glob
import subprocess
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Remediation Center", page_icon="🛠️", layout="wide")

st.title("🛠️ AI Remediation Center")

ANOMS = "data/anomalies.csv"
REPORTS = "reports"

if not os.path.exists(ANOMS):
    st.warning("No anomalies.csv found.")
    st.stop()

df = pd.read_csv(ANOMS)

if df.empty:
    st.success("No incidents requiring remediation.")
    st.stop()

incident = df.sort_values("timestamp").iloc[-1]

st.subheader("Latest Incident")

c1,c2,c3,c4 = st.columns(4)
c1.metric("Service", incident["service"])
c2.metric("Severity", incident.get("severity","UNKNOWN"))
c3.metric("CPU", f"{incident['cpu']:.1f}%")
c4.metric("Memory", f"{incident['memory']:.1f}%")

st.divider()

scripts = sorted(glob.glob(os.path.join(REPORTS,"remediation*.sh")), reverse=True)

st.subheader("Generated Remediation Script")

selected_script = None
if scripts:
    selected_script = st.selectbox("Available Scripts", scripts)

    with open(selected_script, encoding="utf-8") as f:
        script = f.read()

    st.code(script, language="bash")
else:
    st.info("No remediation scripts found.")

st.divider()

st.subheader("Recommended Actions")

actions = []

sev = incident.get("severity","")

if sev == "CRITICAL":
    actions = [
        "Restart affected container",
        "Inspect recent logs",
        "Verify downstream dependencies",
        "Monitor CPU & memory after restart"
    ]
elif sev == "HIGH":
    actions = [
        "Inspect container logs",
        "Check recent deployments",
        "Monitor resource usage"
    ]
else:
    actions = [
        "Continue monitoring",
        "Collect additional metrics"
    ]

for action in actions:
    st.checkbox(action, value=False)

st.divider()

st.subheader("Docker Commands")

service = incident["service"]

commands = [
    f"docker logs {service} --tail 100",
    f"docker inspect {service}",
    f"docker restart {service}",
    "docker ps"
]

selected = st.selectbox("Command", commands)
st.code(selected, language="bash")

st.warning("Execution is disabled by default for safety.")

enable = st.toggle("Enable command execution (advanced)")

if st.button("Execute Selected Command", type="primary"):

    if not enable:
        st.error("Enable execution first.")
    else:
        try:
            result = subprocess.run(
                selected.split(),
                capture_output=True,
                text=True
            )

            st.success("Command executed.")

            st.text_area(
                "Output",
                result.stdout if result.stdout else result.stderr,
                height=250
            )

        except Exception as e:
            st.error(str(e))

st.divider()

st.subheader("Remediation History")

history = []

for file in scripts:
    history.append({
        "Script": os.path.basename(file),
        "Created": os.path.getctime(file)
    })

if history:
    st.dataframe(history, use_container_width=True)
else:
    st.info("No remediation history available.")

st.caption("AI Incident Response Platform • Remediation Center")
