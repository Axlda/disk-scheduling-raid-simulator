import streamlit as st

from disk_scheduling import animation, ui
from disk_scheduling.plots import plot_paths
from disk_scheduling.paper_examples import paper_rows
from disk_scheduling.workloads import WORKLOADS

state = st.session_state


def load_preset():
    if state.disk_preset != "Custom":
        ui.load_inputs(state.disk_preset, "disk_")


def defaults():
    ui.load_inputs(prefix="disk_")
    state.disk_algorithm = "FCFS"
    state.disk_preset = "Custom"
    state.disk_settings = {}
    state.pop("disk_player", None)


def random_queue():
    ui.randomize("disk_")
    state.disk_preset = "Custom"


st.title("Disk Scheduling Simulator")
if "disk_queue" not in state:
    if "disk_inputs" in state:
        state.update(state.disk_inputs)
    else:
        ui.load_inputs(prefix="disk_")

with st.container(border=True, key="settings"):
    name, direction = animation.select_algorithm("disk")
    left, center, right = st.columns([2, 1, 1])
    text = left.text_input("Request queue", key="disk_queue",
                           help="Separate cylinder numbers with spaces or commas. An empty queue is valid.")
    head = center.number_input("Initial head position", min_value=0, key="disk_start_head")
    maximum = right.number_input("Maximum cylinder", min_value=0, key="disk_max_track",
                                 help="Cylinder numbering starts at zero. Enter 199 for a 200-cylinder disk.")
    preset, random, reset = st.columns([2, 1, 1])
    preset.selectbox("Load workload", ["Custom", *WORKLOADS], key="disk_preset",
                     on_change=load_preset, label_visibility="collapsed")
    random.button("Random queue", on_click=random_queue, width="stretch")
    reset.button("Restore defaults", on_click=defaults, width="stretch")

# Widget keys expire on navigation. Keep the editable inputs with the saved run.
state.disk_inputs = {k: state[k] for k in ("disk_queue", "disk_start_head", "disk_max_track", "disk_preset")}
try:
    queue = ui.parse_queue(text)
except ValueError as error:
    state.pop("disk_player", None)
    st.error(str(error))
    st.stop()

player = animation.prepare("disk", name, queue, head, maximum, direction)
animation.simulate("disk", player)
if not player.playing:
    result = player.trace.result
    path = result.head_path[:player.step + 1]
    if player.step:
        st.subheader("Head movement")
        st.pyplot(plot_paths({name: path}))
    with st.expander("Detailed calculations"):
        ui.sequence("Original queue", queue)
        ui.sequence("Head path", path)
        if player.step:
            rows = [{key: value for key, value in step.items() if key != "request"}
                    for step in player.trace.steps[:player.step]]
            st.dataframe(rows, hide_index=True)
        else:
            st.caption("Step forward to see movement in cylinders.")
    with st.expander("Paper examples"):
        st.caption("Worked examples from the ODSA and Elnaas & Sullabi papers, run through our code.")
        st.dataframe(paper_rows(), hide_index=True)
else:
    st.caption("Pause to inspect the movement graph and step calculations.")
