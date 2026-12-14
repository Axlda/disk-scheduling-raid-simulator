"""Shared Streamlit controls and detail views for the two scheduling pages."""
import random

import streamlit as st

from .compare import movement_steps
from .runner import run
from .workloads import WORKLOADS


def load_inputs(preset=None):
    data = WORKLOADS[preset] if preset else next(iter(WORKLOADS.values()))
    st.session_state.queue = ", ".join(map(str, data["requests"]))
    for key in ("start_head", "max_track", "direction"):
        st.session_state[key] = data[key]


def randomize():
    maximum = st.session_state.max_track
    st.session_state.queue = ", ".join(str(random.randint(0, maximum)) for _ in range(10))


def controls(names, simulation=False):
    if "queue" not in st.session_state:
        load_inputs()
    text = st.text_input("Request queue", key="queue",
                         help="Use commas or spaces. Leave blank for an empty queue.")
    left, middle, right = st.columns(3)
    head = left.number_input("Starting cylinder", min_value=0, key="start_head")
    maximum = middle.number_input("Maximum cylinder", min_value=0, key="max_track")
    direction = right.selectbox("Initial direction", ["up", "down"], key="direction",
                                disabled=not {"SCAN", "C-SCAN"}.intersection(names))
    if "IFCFS" in names:
        st.warning("IFCFS is pending verification by Teammate 2.")
    if "C-SCAN" in names:
        st.caption("C-SCAN counts the full wrap between disk boundaries.")

    if simulation:
        left, middle, right = st.columns(3)
        submitted = left.button("Run Simulation", type="primary")
        middle.button("Random queue", on_click=randomize)
        right.button("Reset", on_click=reset)
    else:
        submitted = st.button("Run Comparison", type="primary")
    if not submitted:
        st.stop()
    if not simulation and len(names) < 2:
        st.error("Select at least two algorithms.")
        st.stop()
    try:
        queue = [int(value) for value in text.replace(",", " ").split()]
    except ValueError:
        st.error("Enter whole cylinder numbers separated by commas or spaces.")
        st.stop()

    results = {}
    for name in names:
        try:
            result = run(name, queue, head, max_track=maximum, direction=direction)
        except ValueError as error:
            st.error(str(error))
            st.stop()
        if result is None:
            st.info(f"{name} · Implementation pending")
        else:
            results[name] = result
    if not results:
        st.stop()
    return queue, results


def reset():
    load_inputs()
    st.session_state.algorithm = "FCFS"


def sequence(label, values):
    st.markdown(f"**{label}**  \n" + (" → ".join(map(str, values)) or "No requests"))


def details(result):
    sequence("Service order", result.service_order)
    sequence("Head path", result.head_path)
    steps = list(movement_steps(result, st.session_state.max_track, st.session_state.direction))
    if steps:
        st.caption("Distances and cumulative movement in cylinders")
        st.dataframe(steps, hide_index=True)
