import csv
from io import StringIO

import streamlit as st

from disk_scheduling import ui
from disk_scheduling.compare import improvement
from disk_scheduling.plots import plot_paths, plot_totals
from disk_scheduling.runner import ALGORITHMS
from disk_scheduling.workloads import WORKLOADS
from disk_scheduling.multi_workload import plot_workloads, workload_totals
PRESETS = {
    "FCFS vs. IFCFS": ["FCFS", "IFCFS"],
    "SCAN vs. Elnaas & Sullabi (2024)": ["SCAN", "Elnaas & Sullabi (2024)"],
    "SSTF vs. SCAN vs. ODSA": ["SSTF", "SCAN", "ODSA"],
}


def difference(baseline, total):
    change = improvement(baseline, total)
    if change is None:
        return "N/A (zero baseline)"
    if not change:
        return "0% (equal)"
    return f"{abs(change):.2f}% " + ("decrease" if change > 0 else "increase")


def select_workload():
    if st.session_state.workload != "Custom":
        ui.load_inputs(st.session_state.workload)


st.title("Comparisons & Reports")
choice = st.selectbox("Comparison", ["Custom", *PRESETS])
if choice == "Custom":
    names = st.multiselect("Algorithms", list(ALGORITHMS), default=list(ALGORITHMS)[:4])
else:
    names = PRESETS[choice]
baseline = st.selectbox("Baseline", names)
preset = st.selectbox("Load workload", ["Custom", *WORKLOADS], key="workload",
                      on_change=select_workload)
if preset != "Custom":
    st.caption(f"[Source]({WORKLOADS[preset]['source']}) · Inputs below are editable.")

queue, results = ui.controls(names)
ui.sequence("Shared queue", queue)
if baseline not in results:
    baseline = next(iter(results))
    st.info(f"Selected baseline pending. Showing differences relative to {baseline}.")
base = results[baseline].total
totals = {name: result.total for name, result in results.items()}
rows = [{
    "Algorithm": r.name,
    "Total (cylinders)": r.total,
    "Cylinders/request": round(r.average, 3),
    f"Movement vs. {baseline}": difference(base, r.total),
} for r in results.values()]

st.subheader("Performance")
st.table(rows)
if len(results) > 1:
    best = min(totals.values())
    winners = [name for name, total in totals.items() if total == best]
    label = "Tied for lowest movement" if len(winners) > 1 else "Lowest movement"
    st.success(f"{label} among completed runs · {', '.join(winners)} · "
               f"{best:,} cylinders · {difference(base, best)} vs. {baseline}")
else:
    st.caption("Only one result is available. A ranking requires two or more.")

output = StringIO()
writer = csv.DictWriter(output, fieldnames=rows[0].keys())
writer.writeheader()
writer.writerows(rows)
st.download_button("Download CSV", output.getvalue(), "movement.csv", "text/csv",
                   on_click="ignore")


st.pyplot(plot_paths({name: r.head_path for name, r in results.items()}))
st.pyplot(plot_totals(totals))
st.subheader("Movement details")
for name, result in results.items():
    with st.expander(name):
        ui.details(result)

st.subheader("All workloads")
workload_rows = workload_totals(names)
st.table(workload_rows)
st.pyplot(plot_workloads(workload_rows, names))