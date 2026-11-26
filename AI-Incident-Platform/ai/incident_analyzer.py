import os
from datetime import datetime

import pandas as pd
import ollama


def generate_incident_report(incident):

    prompt = f"""
You are a Senior Site Reliability Engineer (SRE).

Analyze the following infrastructure incident.

Service: {incident['service']}
CPU Usage: {incident['cpu']}%
Memory Usage: {incident['memory']}%
Container State: {incident['state']}
Container Health: {incident['health']}
Severity: {incident['severity']}

Provide:

1. Incident Summary
2. Severity Assessment
3. Likely Root Cause
4. Business Impact
5. Recommended Actions
6. Auto Remediation Commands

For Auto Remediation Commands, provide realistic Docker commands.

Examples:
docker logs <service> --tail 100
docker inspect <service>
docker restart <service>
docker compose restart <service>

Keep the response professional and concise.
"""

    response = ollama.chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


def generate_remediation_script(incident):

    service = incident["service"]

    script = f"""#!/bin/bash

echo "===== INCIDENT REMEDIATION ====="

echo "Inspecting container..."
docker inspect {service}

echo ""
echo "Fetching recent logs..."
docker logs {service} --tail 100

echo ""
echo "Restarting service..."
docker restart {service}

echo ""
echo "Checking status..."
docker ps
"""

    return script


def save_report(report, incident):

    os.makedirs("reports", exist_ok=True)

    filename = (
        f"reports/"
        f"{incident['service']}_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    )

    with open(filename, "w", encoding="utf-8") as file:

        file.write("# AI Incident Report\n\n")
        file.write(f"Generated: {datetime.now()}\n\n")

        file.write(f"Service: {incident['service']}\n")
        file.write(f"CPU: {incident['cpu']}%\n")
        file.write(f"Memory: {incident['memory']}%\n")
        file.write(f"State: {incident['state']}\n")
        file.write(f"Health: {incident['health']}\n")
        file.write(f"Severity: {incident['severity']}\n\n")

        file.write("---\n\n")
        file.write(report)

    return filename


def save_remediation_script(script, service):

    os.makedirs("reports", exist_ok=True)

    filename = (
        f"reports/"
        f"remediation_{service}_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.sh"
    )

    with open(filename, "w", encoding="utf-8") as file:
        file.write(script)

    return filename


def main():

    anomaly_file = "data/anomalies.csv"

    if not os.path.exists(anomaly_file):
        print("No anomalies.csv found.")
        return

    anomalies = pd.read_csv(anomaly_file)

    if anomalies.empty:
        print("No anomalies found.")
        return

    incident = anomalies.iloc[-1]

    print("\nAnalyzing incident with Ollama...\n")

    report = generate_incident_report(incident)

    remediation_script = generate_remediation_script(incident)

    report_path = save_report(
        report,
        incident
    )

    script_path = save_remediation_script(
        remediation_script,
        incident["service"]
    )

    print("=" * 70)
    print("AI INCIDENT REPORT")
    print("=" * 70)

    print(report)

    print("\n" + "=" * 70)
    print("REMEDIATION SCRIPT")
    print("=" * 70)

    print(remediation_script)

    print("\n" + "=" * 70)
    print("FILES CREATED")
    print("=" * 70)

    print(f"Report: {report_path}")
    print(f"Script: {script_path}")


if __name__ == "__main__":
    main()