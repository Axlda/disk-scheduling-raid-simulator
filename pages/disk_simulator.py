import streamlit as st

from disk_scheduling import ui
from disk_scheduling.plots import plot_paths
from disk_scheduling.runner import ALGORITHMS
from disk_scheduling.paper_examples import paper_rows

st.title("Disk Scheduling Simulator")
name = st.selectbox("Algorithm", list(ALGORITHMS), key="algorithm")
queue, results = ui.controls([name], simulation=True)
result = results[name]

st.subheader(name)
total, average, count = st.columns(3)
total.metric("Total movement (cylinders)", f"{result.total:,}")
average.metric("Cylinders per request", f"{result.average:,.3f}")
count.metric("Requests", len(queue))
ui.sequence("Original queue", queue)
st.pyplot(plot_paths({name: result.head_path}))
ui.details(result)
with st.expander("Paper examples"):
    st.caption("Worked examples from the ODSA and Elnaas & Sullabi papers, run through our code.")
    st.dataframe(paper_rows(), hide_index=True)
