import streamlit as st

st.title("RAID Simulator")
st.info("Implementation pending · Configure an example below. Disk actions are disabled.")
level, count, size = st.columns(3)
level.selectbox("RAID level", ["RAID 0", "RAID 1", "RAID 5"])
count.number_input("Number of disks", min_value=2, value=3)
size.number_input("Capacity per disk (GB)", min_value=1, value=100)
st.text_area("Data")
for actions in (["Write data", "Simulate disk failure", "Replace failed disk"],
                ["Rebuild disk", "Reset simulation"]):
    for column, action in zip(st.columns(3), actions):
        column.button(action, disabled=True)

st.subheader("Array overview")
for column, label in zip(st.columns(3), ["Usable capacity", "Data availability", "Recovery status"]):
    column.metric(label, "—")
for title in ["Disk blocks and status", "Data distribution and parity", "RAID performance comparison"]:
    with st.expander(title):
        st.caption("Implementation pending")
