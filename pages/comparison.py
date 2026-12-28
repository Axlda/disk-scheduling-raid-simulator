import csv
from io import StringIO

import streamlit as st

from disk_scheduling import ui, animation
from disk_scheduling.compare import difference, interpretation
from disk_scheduling.head_explorer import head_totals, plot_heads, position_step, totals_at, verdict
from disk_scheduling.timeline import Comparison
from disk_scheduling.university import MAXIMUM
from disk_scheduling.plots import plot_paths, plot_totals
from disk_scheduling.runner import ALGORITHMS
from disk_scheduling.workloads import WORKLOADS
from disk_scheduling.multi_workload import plot_workloads, workload_totals
PRESETS = {
    "FCFS vs. IFCFS": ["FCFS", "IFCFS"],
    "SCAN vs. Elnaas & Sullabi (2024)": ["SCAN", "Elnaas & Sullabi (2024)"],
    "SSTF vs. SCAN vs. ODSA": ["SSTF", "SCAN", "ODSA"],
}


state = st.session_state
CAMPUS = "University scenario"


def select_workload():
    if state.workload == CAMPUS:
        state.queue = ", ".join(map(str, state.university.queue))
        state.start_head, state.max_track, state.direction = state.university.head, MAXIMUM, "up"
    elif state.workload != "Custom":
        ui.load_inputs(state.workload)


def random_queue():
    ui.randomize()
    state.workload = "Custom"


st.title("Comparisons & Reports")
campus = state.get("university")
workloads = ["Custom", *WORKLOADS]
if campus and campus.queue:
    workloads.insert(1, CAMPUS)
if "comparison_choice" not in state and "comparison_inputs" in state:
    state.update(state.comparison_inputs)
    if state.workload not in workloads:
        state.workload = "Custom"
    elif state.workload == CAMPUS and state.get("loaded_queue") != (campus.queue, campus.head):
        select_workload()

with st.container(border=True, key="settings"):
    choice_col, base_col, load_col = st.columns([1.5, 1, 1.5])
    choice = choice_col.selectbox("Comparison", ["Custom", *PRESETS], key="comparison_choice")
    if choice == "Custom":
        if "comparison_names" not in state:
            state.comparison_names = list(ALGORITHMS)[:4]
        names = st.multiselect("Algorithms", list(ALGORITHMS), key="comparison_names")
    else:
        names = PRESETS[choice]
    baseline = base_col.selectbox("Baseline", names, key="comparison_base")
    preset = load_col.selectbox("Load workload", workloads, key="workload", on_change=select_workload)
    if preset in WORKLOADS:
        st.caption(f"[Source]({WORKLOADS[preset]['source']}) · Inputs below are editable.")
    elif preset == CAMPUS:
        state.loaded_queue = campus.queue, campus.head
        st.caption("Editable copy of the university queue. Scenario results stay separate.")
    # Invalidate playback even if the new input fails validation.
    signature = (tuple(names), state.get("queue"), state.get("start_head"),
                 state.get("max_track"), state.get("direction"))
    if state.get("compare_signature") != signature:
        state.pop("compare_player", None)
        state.pop("compare_static", None)
    queue, results = ui.controls(names)
    fields = ("comparison_choice", "comparison_names", "comparison_base", "workload",
              "queue", "start_head", "max_track", "direction")
    state.comparison_inputs = {k: state[k] for k in fields if k in state}
    state.compare_signature = (tuple(names), state.queue, state.start_head, state.max_track, state.direction)
    animated = 2 <= len(results) <= 3
    with st.container():
        finish, random, note = st.columns([1.2, 1, 2.8], vertical_alignment="center")
        complete = finish.button("Show Complete Results" if animated else "Run Comparison",
                                 key="compare_finish", type="secondary" if animated else "primary")
        random.button("Random queue", on_click=random_queue)
        note.caption("Equal simulated speed in cylinders. This is not measured execution time."
                     if animated else "Select two or three algorithms to animate the comparison.")

if animated:
    if "compare_player" not in state:
        state.compare_player = Comparison(results, queue, state.max_track, state.direction)
    player = state.compare_player
    if complete:
        player.seek(player.end_step)
    animation.compare_tracks(player)
    if not player.finished:
        if not player.playing and (player.step or player.elapsed):
            st.pyplot(plot_paths({n: r.head_path[:player.at(n).step+1] for n, r in results.items()}))
        st.stop()
elif complete:
    state.compare_static = True
elif not state.get("compare_static"):
    st.stop()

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
st.success(interpretation(totals, baseline))
ui.sequence("Shared queue", queue)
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
chosen = st.multiselect("Workloads", list(WORKLOADS), list(WORKLOADS), key="workload_filter")
if chosen:
    workload_rows = workload_totals(list(results), chosen)
    st.table(workload_rows)
    st.altair_chart(plot_workloads(workload_rows, list(results)), width="stretch")
else:
    st.info("Select at least one workload to compare.")


@st.fragment
def explore_heads():
    start, maximum, direction = state.start_head, state.max_track, state.direction
    st.caption("ODSA and Elnaas & Sullabi (2024) on the current queue and direction. "
               "Moving the slider leaves the inputs above unchanged.")
    head = 0
    if maximum:
        # The key makes the slider start again when the page's head or disk size changes.
        head = st.slider("Starting head to explore", 0, maximum, start,
                         key=f"explorer_head_{start}_{maximum}")
    else:
        st.caption("This disk has one cylinder, so 0 is the only starting head.")
    explored = totals_at(queue, head, maximum, direction)
    for column, (name, total) in zip(st.columns(2), explored.items()):
        column.metric(f"{name} (cylinders)", f"{total:,}")
    st.info(verdict(explored, head) if queue else "The queue is empty, so both algorithms tie at 0 cylinders.")
    step = position_step(maximum)
    if step > 1:
        st.caption(f"Large disk: the chart shows one starting head in every {step:,}.")
    st.altair_chart(plot_heads(head_totals(queue, maximum, direction), head, list(results)),
                    width="stretch")


st.subheader("Head position explorer")
explore_heads()
