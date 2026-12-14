import streamlit as st

st.set_page_config(page_title="Disk scheduling & RAID", layout="centered")
page = st.navigation([
    st.Page("pages/disk_simulator.py", title="Disk Scheduling Simulator"),
    st.Page("pages/comparison.py", title="Comparisons & Reports"),
    st.Page("pages/raid_simulator.py", title="RAID Simulator"),
])
page.run()
