import os
from datetime import datetime

import pandas as pd
import ollama

from remediation_engine import create_remediation_script


def load_latest_incident():
    df = pd.read_csv("data/anomalies.csv")

    if len(df) == 0:
        return None

    return df.iloc[-1]


def generate_incident_report(incident):

    prompt = f"""
You are a Senior Site Reliability Engineer.

Analyze the following infrastructure incident.

Service: {incident['service']}
CPU Usage: {incident['cpu']}%
Memory Usage: {incident['memory']}%
State: {incident['state']}
Health: {incident['health']}
Severity: {incident['severity']}

Provide:

1. Incident Summary
2. Severity Assessment
3. Probable Root Cause
4. Business Impact
5. Recommended Actions

Keep the report concise and professional.
"""

    response = ollama.chat(
        model="gemma3:1b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


def save_report(report, incident):

    os.makedirs("reports", exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = (
        f"reports/"
        f"{incident['service']}_{timestamp}.md"
    )

    with open(filename, "w", encoding="utf-8") as f:

        f.write("# AI Incident Report\n\n")

        f.write(
            f"Generated: "
            f"{datetime.now()}\n\n"
        )

        f.write("## Incident Details\n\n")

        f.write(
            f"- Service: "
            f"{incident['service']}\n"
        )

        f.write(
            f"- CPU: "
            f"{incident['cpu']}%\n"
        )

        f.write(
            f"- Memory: "
            f"{incident['memory']}%\n"
        )

        f.write(
            f"- State: "
            f"{incident['state']}\n"
        )

        f.write(
            f"- Health: "
            f"{incident['health']}\n"
        )

        f.write(
            f"- Severity: "
            f"{incident['severity']}\n\n"
        )

        f.write("## Analysis\n\n")
        f.write(report)

    return filename


def print_incident_summary(incident):

    print("=" * 70)
    print("INCIDENT DETECTED")
    print("=" * 70)

    print(f"Service   : {incident['service']}")
    print(f"CPU       : {incident['cpu']}%")
    print(f"Memory    : {incident['memory']}%")
    print(f"State     : {incident['state']}")
    print(f"Health    : {incident['health']}")
    print(f"Severity  : {incident['severity']}")

    print("=" * 70)


def main():

    incident = load_latest_incident()

    if incident is None:

        print("No incidents found.")
        return

    print_incident_summary(incident)

    print("\nGenerating AI report...\n")

    report = generate_incident_report(
        incident
    )

    report_path = save_report(
        report,
        incident
    )

    remediation_script, script_path = (
        create_remediation_script(
            incident
        )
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

    print(f"Report : {report_path}")
    print(f"Script : {script_path}")


if __name__ == "__main__":
    main()