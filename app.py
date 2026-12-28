import streamlit as st

st.set_page_config(page_title="Disk Scheduling & RAID Simulator", layout="wide")
page = st.navigation([
    st.Page("pages/scenario.py", title="University Server Scenario", icon=":material/school:"),
    st.Page("pages/disk_simulator.py", title="Disk Scheduling Simulator", icon=":material/linear_scale:"),
    st.Page("pages/comparison.py", title="Comparisons & Reports", icon=":material/bar_chart:"),
    st.Page("pages/raid_simulator.py", title="RAID Simulator", icon=":material/storage:"),
])

st.html("""
<style>
.stMainBlockContainer {padding: 3.6rem 3.5vw 3rem; max-width: 1440px}
.stMain h1 {font-size: 1.85rem; padding: .2rem 0}
.stMain h2 {font-size: 1.35rem}
.stMain h3 {font-size: 1.12rem; padding: .1rem 0}
.stMain .st-key-comparison_tracks, .stMain .st-key-workload, .stMain .st-key-settings, .stMain .st-key-disk_live_track, .stMain .st-key-campus_live_track,
.stMain [data-testid="stMetric"] {background: white}
.stMain [data-testid="stMetricValue"] {font-size: 1.45rem; font-weight: 600}
.stMain [data-testid="stMetric"] {padding: .5rem .9rem; border-radius: .6rem; border: 1px solid #d9e2ee}
.stMain .stButton button p {font-size: .9rem}
.stMain .st-key-server [data-testid="stMetricValue"] {color: #087956}
</style>
""")
with st.sidebar:
    st.divider()
    st.markdown("**CS307 · Operating Systems**")
    st.caption("Storage systems lab")

# Leaving either page suspends its clock, including time spent on other pages.
for scope, route in (("campus", ""), ("disk", "disk_simulator"), ("compare", "comparison")):
    player = st.session_state.get(scope + "_player")
    if player and player.playing and page.url_path != route:
        player.pause()

page.run()
