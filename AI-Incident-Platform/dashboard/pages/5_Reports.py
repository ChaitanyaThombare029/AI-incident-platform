
import os
import glob
from datetime import datetime
import streamlit as st

st.set_page_config(page_title="Reports", page_icon="📄", layout="wide")

st.title("📄 AI Incident Reports")

REPORTS_DIR="reports"

os.makedirs(REPORTS_DIR, exist_ok=True)

reports=sorted(glob.glob(os.path.join(REPORTS_DIR,"*.md")), reverse=True)

c1,c2,c3=st.columns(3)
c1.metric("Total Reports", len(reports))

today=datetime.now().date()
today_count=0
for r in reports:
    if datetime.fromtimestamp(os.path.getmtime(r)).date()==today:
        today_count+=1
c2.metric("Today's Reports", today_count)
c3.metric("Directory", REPORTS_DIR)

st.sidebar.header("Filters")

search=st.sidebar.text_input("Search filename")

filtered=[]
for r in reports:
    name=os.path.basename(r)
    if search.lower() in name.lower():
        filtered.append(r)

if not filtered:
    st.info("No reports found.")
    st.stop()

selected=st.sidebar.selectbox(
    "Choose Report",
    filtered,
    format_func=lambda x: os.path.basename(x)
)

left,right=st.columns([1,3])

with left:
    st.subheader("Report Details")

    st.write("**Filename**")
    st.code(os.path.basename(selected))

    st.write("**Created**")
    st.write(
        datetime.fromtimestamp(
            os.path.getmtime(selected)
        )
    )

    with open(selected,"rb") as f:
        st.download_button(
            "⬇ Download",
            data=f,
            file_name=os.path.basename(selected),
            mime="text/markdown"
        )

with right:
    st.subheader("Report Viewer")
    with open(selected,encoding="utf-8") as f:
        st.markdown(f.read())

st.divider()

st.subheader("Report Library")

library=[]

for f in filtered:
    library.append({
        "Filename":os.path.basename(f),
        "Created":datetime.fromtimestamp(
            os.path.getmtime(f)
        ),
        "Size (KB)":round(os.path.getsize(f)/1024,2)
    })

st.dataframe(library,use_container_width=True)

st.divider()

st.subheader("Quick Preview")

for report in filtered[:10]:

    with st.expander(os.path.basename(report)):

        with open(report,encoding="utf-8") as f:
            lines=f.readlines()

        preview="".join(lines[:20])

        st.markdown(preview)

st.caption("AI Incident Response Platform • Reports Center")
