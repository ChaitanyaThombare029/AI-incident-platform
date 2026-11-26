
import os
import pandas as pd
import streamlit as st
import ollama

st.set_page_config(page_title="AI Copilot", page_icon="🤖", layout="wide")

st.title("🤖 AI Infrastructure Copilot")

METRICS="data/metrics.csv"
ANOMS="data/anomalies.csv"

if "messages" not in st.session_state:
    st.session_state.messages=[{
        "role":"assistant",
        "content":"Hello! Ask me about your infrastructure, incidents, anomalies or services."
    }]

metrics_summary=""
if os.path.exists(METRICS):
    m=pd.read_csv(METRICS)
    latest=(m.sort_values("timestamp")
              .groupby("service")
              .tail(1))
    metrics_summary=latest.to_markdown(index=False)

anomaly_summary="No anomalies."
if os.path.exists(ANOMS):
    a=pd.read_csv(ANOMS)
    if not a.empty:
        anomaly_summary=a.tail(20).to_markdown(index=False)

SYSTEM_PROMPT=f"""
You are an expert Site Reliability Engineer.

Answer questions about this infrastructure.

Latest Infrastructure Metrics:

{metrics_summary}

Recent Anomalies:

{anomaly_summary}

Provide concise, practical answers.
If asked for remediation, provide Docker commands when appropriate.
"""

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question=st.chat_input("Ask about your infrastructure...")

if question:
    st.session_state.messages.append(
        {"role":"user","content":question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    msgs=[{"role":"system","content":SYSTEM_PROMPT}]
    msgs.extend(st.session_state.messages)

    with st.chat_message("assistant"):
        placeholder=st.empty()

        try:
            response=ollama.chat(
                model="llama3.2",
                messages=msgs
            )

            answer=response["message"]["content"]

        except Exception as e:
            answer=f"Error communicating with Ollama:\n\n{e}"

        placeholder.markdown(answer)

    st.session_state.messages.append(
        {"role":"assistant","content":answer}
    )

st.sidebar.header("Quick Questions")

quick=[
    "Summarize the infrastructure health.",
    "What are the current critical incidents?",
    "Which service is using the most CPU?",
    "Which service is using the most memory?",
    "Recommend remediation for the latest incident.",
    "Explain the latest anomaly.",
    "Which containers look unhealthy?",
    "Give me today's SRE summary."
]

for q in quick:
    if st.sidebar.button(q):
        st.session_state.messages.append(
            {"role":"user","content":q}
        )
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("Data Sources")

st.sidebar.success("metrics.csv" if os.path.exists(METRICS) else "metrics.csv missing")
st.sidebar.success("anomalies.csv" if os.path.exists(ANOMS) else "anomalies.csv missing")

if st.sidebar.button("Clear Chat"):
    st.session_state.messages=[{
        "role":"assistant",
        "content":"Chat history cleared. Ask me anything about your infrastructure."
    }]
    st.rerun()
