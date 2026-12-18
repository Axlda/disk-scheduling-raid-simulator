import streamlit as st

from RAID.raid01_ui import render_raid01
from RAID.raid5_ui import render_raid5
from RAID.comparison_ui import render_comparison


# main raid simulator page
st.title("RAID Simulator")

st.write(
    "Explore data distribution, disk failures, recovery, "
    "storage efficiency and performance across RAID levels."
)

# create separate tabs for each simulator
tab0, tab1, tab5, comparison_tab = st.tabs([
    "RAID 0",
    "RAID 1",
    "RAID 5",
    "Performance & Reliability"
])


# display raid 0
with tab0:
    render_raid01("RAID 0")


# display raid 1
with tab1:
    render_raid01("RAID 1")


# display raid 5
with tab5:
    render_raid5()


# display comparison charts
with comparison_tab:
    render_comparison()