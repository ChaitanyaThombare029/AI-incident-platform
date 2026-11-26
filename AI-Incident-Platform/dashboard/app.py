
# AI Incident Platform Dashboard
# dashboard/app.py

import os
import glob
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

try:
    from streamlit_autorefresh import st_autorefresh
    AUTO = True
except Exception:
    AUTO = False

st.set_page_config(
    page_title="AI Incident Response Platform",
    page_icon="🚨",
    layout="wide"
)

refresh = 5
if AUTO:
    refresh = st.sidebar.slider("Refresh (seconds)",2,30,5)
    st_autorefresh(interval=refresh*1000,key="refresh")

st.title("🚨 AI Incident Response Platform")
st.sidebar.title("Navigation")

METRICS="data/metrics.csv"
ANOMS="data/anomalies.csv"
REPORTS="reports"

if not os.path.exists(METRICS):
    st.error("data/metrics.csv not found")
    st.stop()

df=pd.read_csv(METRICS)
df["timestamp"]=pd.to_datetime(df["timestamp"])

latest=(df.sort_values("timestamp")
          .groupby("service")
          .tail(1))

health=max(
    0,
    round(
        100-latest["cpu"].mean()*0.4-latest["memory"].mean()*0.4,
        1
    )
)

critical=0
anoms=pd.DataFrame()
if os.path.exists(ANOMS):
    anoms=pd.read_csv(ANOMS)
    if len(anoms) and "severity" in anoms.columns:
        critical=(anoms["severity"]=="CRITICAL").sum()

c1,c2,c3,c4,c5=st.columns(5)
c1.metric("Health",f"{health}%")
c2.metric("Services",latest["service"].nunique())
c3.metric("Records",len(df))
c4.metric("Avg CPU",round(df["cpu"].mean(),2))
c5.metric("Critical",critical)

if len(anoms):
    last=anoms.iloc[-1]
    sev=last.get("severity","")
    msg=f"{sev}: {last['service']}"
    if sev=="CRITICAL":
        st.error(msg)
    elif sev=="HIGH":
        st.warning(msg)
    else:
        st.info(msg)

st.header("Current Containers")
cols=["service","cpu","memory"]
for x in ["state","health"]:
    if x in latest.columns:
        cols.append(x)
st.dataframe(latest[cols],use_container_width=True)

st.header("Infrastructure Gauges")
g1,g2=st.columns(2)

with g1:
    fig=go.Figure(go.Indicator(
        mode="gauge+number",
        value=float(latest["cpu"].mean()),
        title={"text":"Average CPU"},
        gauge={"axis":{"range":[0,100]}}
    ))
    st.plotly_chart(fig,width="stretch")

with g2:
    fig=go.Figure(go.Indicator(
        mode="gauge+number",
        value=float(latest["memory"].mean()),
        title={"text":"Average Memory"},
        gauge={"axis":{"range":[0,100]}}
    ))
    st.plotly_chart(fig,width="stretch")

st.header("CPU Timeline")
fig=px.line(df,x="timestamp",y="cpu",color="service")
st.plotly_chart(fig,width="stretch")

st.header("Memory Timeline")
fig=px.line(df,x="timestamp",y="memory",color="service")
st.plotly_chart(fig,width="stretch")

st.header("Per-Service Analysis")
svc=st.selectbox("Service",sorted(df["service"].unique()))
sdf=df[df["service"]==svc]
l,r=st.columns(2)
with l:
    st.plotly_chart(px.line(sdf,x="timestamp",y="cpu",title="CPU"),width="stretch")
with r:
    st.plotly_chart(px.line(sdf,x="timestamp",y="memory",title="Memory"),width="stretch")

st.header("Top Consumers")
l,r=st.columns(2)
with l:
    st.plotly_chart(px.bar(latest.sort_values("cpu",ascending=False).head(10),
                           x="service",y="cpu",
                           title="Top CPU"),width="stretch")
with r:
    st.plotly_chart(px.bar(latest.sort_values("memory",ascending=False).head(10),
                           x="service",y="memory",
                           title="Top Memory"),width="stretch")

if len(anoms):
    st.header("Incident Analytics")
    a1,a2=st.columns(2)
    with a1:
        if "severity" in anoms.columns:
            st.plotly_chart(px.pie(anoms,names="severity",
                                   title="Severity"),width="stretch")
    with a2:
        if all(c in anoms.columns for c in ["timestamp","service","cpu"]):
            anoms["timestamp"]=pd.to_datetime(anoms["timestamp"])
            color="severity" if "severity" in anoms.columns else None
            st.plotly_chart(px.scatter(anoms,x="timestamp",y="service",
                                       color=color,size="cpu",
                                       title="Incident Timeline"),
                            width="stretch")
    st.subheader("Recent Incidents")
    st.dataframe(anoms.tail(20),use_container_width=True)

st.header("AI Reports")
reports=sorted(glob.glob(os.path.join(REPORTS,"*.md")),reverse=True)
if reports:
    rep=st.selectbox("Report",reports)
    with open(rep,encoding="utf-8") as f:
        st.markdown(f.read())
else:
    st.info("No reports found.")

st.header("Remediation Scripts")
scripts=sorted(glob.glob(os.path.join(REPORTS,"*.sh")),reverse=True)
if scripts:
    scr=st.selectbox("Script",scripts)
    with open(scr,encoding="utf-8") as f:
        st.code(f.read(),language="bash")
else:
    st.info("No remediation scripts found.")

st.sidebar.markdown("---")
st.sidebar.success("Platform Online")
