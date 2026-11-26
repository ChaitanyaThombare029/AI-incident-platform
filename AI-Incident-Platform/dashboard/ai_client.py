"""
==========================================================
AI CLIENT
Enterprise AI Service Layer

Author: Chaitanya
==========================================================
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Dict, List, Optional

import ollama
import pandas as pd


# ==========================================================
# CONFIGURATION
# ==========================================================

CONFIG_PATH = (
    Path(__file__).parent.parent
    / "config"
    / "settings.json"
)

DEFAULT_MODEL = "gemma3:1b"

DEFAULT_TIMEOUT = 120

MAX_RETRIES = 3


# ==========================================================
# LOGGING
# ==========================================================

logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s"

)

logger = logging.getLogger("AI")


# ==========================================================
# LOAD SETTINGS
# ==========================================================

def load_settings():

    if CONFIG_PATH.exists():

        with open(CONFIG_PATH) as f:

            return json.load(f)

    return {
        "ollama_model": DEFAULT_MODEL
    }


SETTINGS = load_settings()

MODEL = SETTINGS.get(
    "ollama_model",
    DEFAULT_MODEL
)


# ==========================================================
# CONNECTION
# ==========================================================

def test_connection():

    try:

        ollama.list()

        return True

    except Exception:

        return False


# ==========================================================
# AVAILABLE MODELS
# ==========================================================

def available_models():

    try:

        models = ollama.list()

        return [

            model["model"]

            for model in models["models"]

        ]

    except Exception:

        return []


# ==========================================================
# CHAT
# ==========================================================

def chat(

    prompt: str,

    system: str = "",

    temperature: float = 0.2

):

    """
    Generic chat function.
    """

    messages = []

    if system:

        messages.append(

            {

                "role": "system",

                "content": system

            }

        )

    messages.append(

        {

            "role": "user",

            "content": prompt

        }

    )

    retries = 0

    while retries < MAX_RETRIES:

        try:

            response = ollama.chat(

                model=MODEL,

                messages=messages,

                options={

                    "temperature": temperature

                }

            )

            return response["message"]["content"]

        except Exception as e:

            retries += 1

            logger.warning(e)

            time.sleep(2)

    return "AI request failed."


# ==========================================================
# STREAMING
# ==========================================================

def stream_chat(

    prompt,

    system=""

):

    messages = []

    if system:

        messages.append(

            {

                "role": "system",

                "content": system

            }

        )

    messages.append(

        {

            "role": "user",

            "content": prompt

        }

    )

    stream = ollama.chat(

        model=MODEL,

        messages=messages,

        stream=True

    )

    for chunk in stream:

        yield chunk["message"]["content"]


# ==========================================================
# PROMPT TEMPLATES
# ==========================================================

SRE_SYSTEM = """
You are a Senior Site Reliability Engineer.

Always provide professional,
technical answers.

Keep responses structured.

Focus on:

- Infrastructure
- Docker
- Kubernetes
- Observability
- Incident Response
- Root Cause Analysis
- Performance
"""
# ==========================================================
# METRICS FORMATTING
# ==========================================================

def metrics_to_text(metrics: pd.DataFrame) -> str:
    """
    Convert metrics DataFrame into a clean prompt for the LLM.
    """

    if metrics.empty:
        return "No metrics available."

    lines = []

    for _, row in metrics.iterrows():

        health = row.get("health", "Unknown")
        state = row.get("state", "Unknown")

        lines.append(
            f"""
Service: {row['service']}
CPU: {row['cpu']:.2f}%
Memory: {row['memory']:.2f}%
State: {state}
Health: {health}
""".strip()
        )

    return "\n\n".join(lines)


# ==========================================================
# INCIDENT FORMATTING
# ==========================================================

def incident_to_text(incident) -> str:

    if isinstance(incident, pd.Series):
        incident = incident.to_dict()

    text = []

    for key, value in incident.items():
        text.append(f"{key}: {value}")

    return "\n".join(text)


# ==========================================================
# DASHBOARD SUMMARY
# ==========================================================

def dashboard_summary(metrics: pd.DataFrame) -> str:

    prompt = f"""
Current Infrastructure

{metrics_to_text(metrics)}

Write a dashboard summary.

Include:

• Overall health

• Critical services

• Risks

• Recommendations

Maximum 250 words.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# SERVICE ANALYSIS
# ==========================================================

def analyze_service(
    service_name: str,
    metrics: pd.DataFrame
):

    service = metrics[
        metrics["service"] == service_name
    ]

    prompt = f"""
Analyze this Docker service.

Service

{service_name}

Metrics

{metrics_to_text(service)}

Explain

1. Current Health

2. CPU Analysis

3. Memory Analysis

4. Risks

5. Recommendations
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# HEALTH SCORE
# ==========================================================

def ai_health_score(
    metrics: pd.DataFrame
):

    prompt = f"""
Review the following infrastructure.

{metrics_to_text(metrics)}

Give

Health Score (0-100)

Health Grade (A-F)

Reason

Recommendations
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# PERFORMANCE ANALYSIS
# ==========================================================

def performance_analysis(
    metrics: pd.DataFrame
):

    prompt = f"""
Analyze infrastructure performance.

Metrics

{metrics_to_text(metrics)}

Focus on

CPU

Memory

Resource utilization

Performance bottlenecks

Scaling opportunities
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# CAPACITY PLANNING
# ==========================================================

def capacity_planning(
    metrics: pd.DataFrame
):

    prompt = f"""
You are an Infrastructure Architect.

Review these metrics.

{metrics_to_text(metrics)}

Estimate

Current utilization

Future capacity

Scaling recommendations

Resource optimization
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# DAILY SUMMARY
# ==========================================================

def daily_summary(
    metrics: pd.DataFrame
):

    prompt = f"""
Generate today's infrastructure report.

Metrics

{metrics_to_text(metrics)}

Include

Executive Summary

Infrastructure Health

Most Busy Services

Most Idle Services

Recommendations
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# WEEKLY SUMMARY
# ==========================================================

def weekly_summary(
    metrics: pd.DataFrame
):

    prompt = f"""
Generate a weekly infrastructure summary.

{metrics_to_text(metrics)}

Provide

Summary

Performance

Reliability

Recommendations
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# EXECUTIVE SUMMARY
# ==========================================================

def executive_summary(
    metrics: pd.DataFrame
):

    prompt = f"""
Prepare an executive summary.

Metrics

{metrics_to_text(metrics)}

Audience

CTO

Engineering Manager

SRE Manager

Keep under 200 words.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )

# ==========================================================
# INCIDENT ANALYSIS
# ==========================================================

def analyze_incident(incident):
    """
    Analyze a single infrastructure incident.
    """

    prompt = f"""
You are a Senior Site Reliability Engineer.

Analyze this infrastructure incident.

Incident

{incident_to_text(incident)}

Provide:

1. Executive Summary

2. Severity Assessment

3. Possible Root Cause

4. Business Impact

5. Immediate Actions

6. Long-Term Recommendations

Respond using Markdown.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# ROOT CAUSE ANALYSIS
# ==========================================================

def root_cause_analysis(incident):

    prompt = f"""
You are performing a production Root Cause Analysis.

Incident

{incident_to_text(incident)}

Determine

• Most likely root cause

• Confidence level

• Supporting evidence

• Alternative explanations

• Recommended investigation steps
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# IMPACT ANALYSIS
# ==========================================================

def impact_analysis(incident):

    prompt = f"""
Analyze the business impact of this incident.

Incident

{incident_to_text(incident)}

Explain

• Infrastructure impact

• Customer impact

• Revenue impact

• Operational impact

• Risk level
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# REMEDIATION
# ==========================================================

def remediation_plan(incident):

    prompt = f"""
Generate a production-ready remediation plan.

Incident

{incident_to_text(incident)}

Provide

Immediate Actions

Validation Steps

Rollback Strategy

Long-Term Prevention

Monitoring Improvements

Format as Markdown.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# SHELL SCRIPT
# ==========================================================

def remediation_script(incident):

    prompt = f"""
Generate ONLY a Bash script.

Incident

{incident_to_text(incident)}

Rules

Only output shell commands.

No explanations.

Assume Docker environment.

Do not wrap inside markdown.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM,
        temperature=0
    )


# ==========================================================
# INCIDENT REPORT
# ==========================================================

def incident_report(incident):

    prompt = f"""
Write a professional Incident Report.

Incident

{incident_to_text(incident)}

Sections

Executive Summary

Timeline

Root Cause

Impact

Detection

Response

Recovery

Lessons Learned

Recommendations

Markdown format.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# POSTMORTEM
# ==========================================================

def postmortem(incident):

    prompt = f"""
Generate a blameless engineering postmortem.

Incident

{incident_to_text(incident)}

Include

Summary

Timeline

Root Cause

Contributing Factors

Recovery

Action Items

Lessons Learned
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# SEVERITY CLASSIFICATION
# ==========================================================

def classify_severity(incident):

    prompt = f"""
Determine the severity.

Incident

{incident_to_text(incident)}

Return ONLY one word.

CRITICAL

HIGH

MEDIUM

LOW
"""

    return chat(
        prompt,
        system=SRE_SYSTEM,
        temperature=0
    ).strip()


# ==========================================================
# INCIDENT TITLE
# ==========================================================

def incident_title(incident):

    prompt = f"""
Create a concise incident title.

Incident

{incident_to_text(incident)}

Maximum 10 words.

No punctuation.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM,
        temperature=0.3
    )


# ==========================================================
# TIMELINE
# ==========================================================

def incident_timeline(incident):

    prompt = f"""
Construct a probable incident timeline.

Incident

{incident_to_text(incident)}

Return

Detection

Escalation

Diagnosis

Mitigation

Recovery
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# ENGINEERING NOTES
# ==========================================================

def engineering_notes(incident):

    prompt = f"""
Generate engineering notes.

Incident

{incident_to_text(incident)}

Focus on

Technical findings

Logs

Metrics

Recommendations

Monitoring improvements
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )


# ==========================================================
# CUSTOMER COMMUNICATION
# ==========================================================

def customer_summary(incident):

    prompt = f"""
Write a customer-friendly incident summary.

Incident

{incident_to_text(incident)}

Avoid technical jargon.

Explain

What happened

Current status

Resolution

Next steps

Maximum 150 words.
"""

    return chat(
        prompt,
        system=SRE_SYSTEM
    )
# ==========================================================
# AI COPILOT
# ==========================================================

CHAT_HISTORY: List[Dict[str, str]] = []


def clear_history():
    """Clear the in-memory conversation history."""
    global CHAT_HISTORY
    CHAT_HISTORY = []


def get_history():
    """Return the current chat history."""
    return CHAT_HISTORY


def ai_copilot(question: str) -> str:
    """
    Context-aware infrastructure assistant.
    """

    global CHAT_HISTORY

    CHAT_HISTORY.append(
        {
            "role": "user",
            "content": question
        }
    )

    messages = [
        {
            "role": "system",
            "content": SRE_SYSTEM
        }
    ]

    messages.extend(CHAT_HISTORY)

    try:

        response = ollama.chat(
            model=MODEL,
            messages=messages
        )

        answer = response["message"]["content"]

        CHAT_HISTORY.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        return answer

    except Exception as e:

        logger.exception(e)

        return str(e)


# ==========================================================
# MULTI SERVICE ANALYSIS
# ==========================================================

def compare_services(metrics: pd.DataFrame):

    prompt = f"""
Compare every service.

Metrics

{metrics_to_text(metrics)}

Provide

• Strongest service

• Weakest service

• CPU comparison

• Memory comparison

• Recommendations
"""

    return chat(prompt, system=SRE_SYSTEM)


# ==========================================================
# INFRASTRUCTURE REVIEW
# ==========================================================

def infrastructure_review(metrics: pd.DataFrame):

    prompt = f"""
Perform a complete infrastructure review.

Metrics

{metrics_to_text(metrics)}

Evaluate

Reliability

Scalability

Availability

Fault tolerance

Resource usage

Security

Observability

Return Markdown.
"""

    return chat(prompt, system=SRE_SYSTEM)


# ==========================================================
# BOTTLENECK DETECTION
# ==========================================================

def bottleneck_analysis(metrics: pd.DataFrame):

    prompt = f"""
Identify bottlenecks.

Metrics

{metrics_to_text(metrics)}

Return

CPU bottlenecks

Memory bottlenecks

Network concerns

Storage concerns

Recommendations
"""

    return chat(prompt, system=SRE_SYSTEM)


# ==========================================================
# COST OPTIMIZATION
# ==========================================================

def cost_optimization(metrics: pd.DataFrame):

    prompt = f"""
Suggest cloud cost optimizations.

Metrics

{metrics_to_text(metrics)}

Focus on

CPU waste

Memory waste

Idle services

Overprovisioned containers

Scaling opportunities
"""

    return chat(prompt, system=SRE_SYSTEM)


# ==========================================================
# SECURITY REVIEW
# ==========================================================

def security_review(metrics: pd.DataFrame):

    prompt = f"""
Review infrastructure security.

Metrics

{metrics_to_text(metrics)}

Discuss

Container security

Configuration

Risks

Best practices

Recommendations
"""

    return chat(prompt, system=SRE_SYSTEM)


# ==========================================================
# OBSERVABILITY REVIEW
# ==========================================================

def observability_review(metrics: pd.DataFrame):

    prompt = f"""
Evaluate observability maturity.

Metrics

{metrics_to_text(metrics)}

Review

Logging

Tracing

Metrics

Alerting

Dashboards

Recommendations
"""

    return chat(prompt, system=SRE_SYSTEM)


# ==========================================================
# EXPORT HELPERS
# ==========================================================

def save_markdown(text: str, path: str):

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def save_report(report: str, filename: str):

    save_markdown(report, filename)


# ==========================================================
# MODEL INFORMATION
# ==========================================================

def current_model():

    return MODEL


def change_model(model_name: str):

    global MODEL

    MODEL = model_name


# ==========================================================
# MODEL DIAGNOSTICS
# ==========================================================

def diagnostics():

    return {
        "connected": test_connection(),
        "model": MODEL,
        "available_models": available_models(),
        "history_length": len(CHAT_HISTORY),
        "max_retries": MAX_RETRIES,
        "timeout": DEFAULT_TIMEOUT,
    }


# ==========================================================
# SELF TEST
# ==========================================================

def self_test():

    result = {}

    try:
        result["connection"] = test_connection()
    except Exception:
        result["connection"] = False

    try:
        result["models"] = available_models()
    except Exception:
        result["models"] = []

    try:
        response = chat(
            "Reply with exactly: AI OK",
            temperature=0
        )
        result["chat"] = response
    except Exception as e:
        result["chat"] = str(e)

    return result


# ==========================================================
# VERSION
# ==========================================================

AI_CLIENT_VERSION = "1.0.0"

logger.info(
    "AI Client loaded successfully "
    f"(Model: {MODEL})"
)