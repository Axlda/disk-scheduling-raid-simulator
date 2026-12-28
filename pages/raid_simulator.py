import streamlit as st

from RAID.comparison_ui import render_comparison
from RAID.visualization import standalone

st.title("RAID Simulator")
tab0, tab1, tab5, comparison_tab = st.tabs([
    "RAID 0", "RAID 1", "RAID 5", "Performance & Reliability"
])
with tab0:
    standalone("RAID 0", "raid_0")
with tab1:
    standalone("RAID 1", "raid_1")
with tab5:
    standalone("RAID 5", "raid5")
with comparison_tab:
    render_comparison()
