"""Shared Streamlit controls and detail views for the two scheduling pages."""
import random

import streamlit as st

from .compare import movement_steps
from .runner import run
from .workloads import WORKLOADS


def load_inputs(preset=None, prefix=""):
    data = WORKLOADS[preset] if preset else next(iter(WORKLOADS.values()))
    st.session_state[prefix + "queue"] = ", ".join(map(str, data["requests"]))
    for key in ("start_head", "max_track", "direction"):
        st.session_state[prefix + key] = data[key]


def randomize(prefix=""):
    maximum = st.session_state[prefix + "max_track"]
    st.session_state[prefix + "queue"] = ", ".join(str(random.randint(0, maximum)) for _ in range(10))


def parse_queue(text):
    try:
        return [int(value) for value in text.replace(",", " ").split()]
    except ValueError:
        raise ValueError("Enter whole cylinder numbers separated by commas or spaces.") from None


def controls(names):
    if "queue" not in st.session_state:
        load_inputs()
    row = st.columns([2.6, 1, 1, 1])
    text = row[0].text_input("Request queue", key="queue",
                             help="Use commas or spaces. Leave blank for an empty queue.")
    head = row[1].number_input("Starting cylinder", min_value=0, key="start_head")
    maximum = row[2].number_input("Maximum cylinder", min_value=0, key="max_track")
    direction = row[3].selectbox("Initial direction", ["up", "down"], key="direction",
                                 disabled=not set(names).difference({"FCFS", "IFCFS", "SSTF"}),
                                 help="Also resolves direction ties in the research algorithms.")
    if len(names) < 2:
        st.error("Select at least two algorithms.")
        st.stop()
    try:
        queue = parse_queue(text)
    except ValueError as error:
        st.error(str(error))
        st.button("Random queue", on_click=randomize)
        st.stop()

    results = {}
    for name in names:
        try:
            result = run(name, queue, head, max_track=maximum, direction=direction)
        except ValueError as error:
            st.error(str(error))
            if head <= maximum:
                st.button("Random queue", on_click=randomize)
            st.stop()
        if result is None:
            st.info(f"{name} · Implementation pending")
        else:
            results[name] = result
    if not results:
        st.stop()
    return queue, results


def sequence(label, values):
    st.markdown(f"**{label}**  \n" + (" → ".join(map(str, values)) or "No requests"))


def details(result):
    sequence("Service order", result.service_order)
    sequence("Head path", result.head_path)
    steps = list(movement_steps(result, st.session_state.max_track, st.session_state.direction))
    if steps:
        st.caption("Distances and cumulative movement in cylinders")
        st.dataframe(steps, hide_index=True)
