"""Shared controls and read-only track for a runner result."""
from collections import Counter
from pathlib import Path

import streamlit as st

from . import ui
from .playback import DESCRIPTIONS, Playback, Trace, explain
from .runner import ALGORITHMS, run

track = st.components.v2.component(
    "disk_track", js=Path(__file__).with_name("track.js").read_text(encoding="utf-8")
)
DIRECTIONAL = {"SCAN", "C-SCAN", "ODSA", "Elnaas & Sullabi (2024)"}


def select_algorithm(scope):
    settings = st.session_state.setdefault(scope + "_settings", {})
    left, right = st.columns(2)
    names = list(ALGORITHMS)
    name = left.selectbox("Algorithm", names, index=names.index(settings.get("name", names[0])),
                          key=scope + "_algorithm")
    settings["name"] = name
    direction = "up"
    if name in DIRECTIONAL:
        label = "Initial direction" if name in ("SCAN", "C-SCAN") else "Direction for ties"
        direction = right.selectbox(label, ["up", "down"], int(settings.get("direction") == "down"),
                                    key=scope + "_direction")
        settings["direction"] = direction
    return name, direction


def prepare(scope, name, queue, head, maximum, direction):
    state = st.session_state
    key = scope + "_player"
    config = name, tuple(queue), head, maximum, direction
    if state.get(scope + "_config") != config or key not in state:
        state.pop(key, None)
        try:
            result = run(name, queue, head, max_track=maximum, direction=direction)
        except ValueError as error:
            st.error(str(error))
            st.stop()
        if result is None:
            st.info(f"{name} · Implementation pending")
            st.stop()
        state[key] = Playback(Trace.build(result, queue, maximum, direction))
        state[scope + "_config"] = config
    st.caption(f"**{name}** · {DESCRIPTIONS.get(name, 'Follow the service order below.')}")
    return state[key]


def controls(scope, player, *, comparison=False):
    speed_key = scope + "_speed"
    speeds = [0.5, 1.0, 2.0, 4.0]
    state = st.session_state
    # A new trace inherits the selected display speed, never the old cursor.
    if speed_key in state and state[speed_key] != player.speed:
        player.set_speed(state[speed_key])
    first, prev, nxt, reset, finish, speed = st.columns([1.4, 1.2, 1, 1.4, 1.8, .85], gap="small")
    label = "Start comparison" if comparison else "Start Simulation"
    if player.playing:
        label = "Pause"
    elif player.step or player.elapsed:
        label = "Play"
    first.button(label, type="primary", key=scope + "_play", disabled=player.finished,
                 on_click=player.pause if player.playing else player.play, width="stretch")
    prev.button("Previous Step", disabled=not (player.step or player.moving),
                on_click=player.previous, key=scope + "_prev", width="stretch")
    nxt.button("Next Step", disabled=player.finished, on_click=player.advance,
               key=scope + "_next", width="stretch")
    reset.button("Reset Simulation", on_click=player.seek, args=(0,), key=scope + "_reset",
                 width="stretch")
    if comparison:
        finish.caption("Shared distance clock")
    else:
        finish.button("Show Complete Results", disabled=player.finished, on_click=player.seek,
                      args=(player.end_step,), key=scope + "_finish", width="stretch")
    speed.selectbox("Playback Speed", speeds, speeds.index(player.speed),
                    format_func=lambda value: f"{value:g}×", key=speed_key,
                    label_visibility="collapsed", help="Playback speed")


def track_data(player, frame, *, compact=False):
    position, _, statuses = frame
    trace = player.trace
    pending = Counter(n for n, s in zip(trace.queue, statuses) if s != "Completed")
    done = Counter(n for n, s in zip(trace.queue, statuses) if s == "Completed")
    event = player.event
    origin = event["From"] if event else position
    target = event["To"] if event else position
    remaining = 0
    if player.playing:
        remaining = 1000 * (player.duration - player.elapsed) / player.speed
        position = origin + (target - origin) * player.elapsed / player.duration
    return {
        "compact": compact, "name": trace.result.name, "finished": player.finished,
        "initial": trace.result.head_path[0], "maximum": trace.maximum,
        "origin": origin, "target": target, "position": position, "remaining": remaining,
        "baseDistance": event["Cumulative"] - event["Distance"] if event else 0,
        "completed": statuses.count("Completed"), "count": len(statuses),
        "markers": [(n, pending[n], done[n]) for n in sorted(pending.keys() | done.keys())],
    }


def simulate(scope, player, request_table=None):
    controls(scope, player)

    @st.fragment(run_every=0.12 if player.playing else None)
    def live():
        if player.playing:
            player.tick()
            if player.finished:
                st.rerun()  # Remove the timer and render final results once.
        frame = player.frame()
        with st.container(border=True, key=scope + "_live_track"):
            track(key=scope + "_track", data=track_data(player, frame))
            st.markdown(f"**Step {player.step} / {len(player.trace.steps)}** · {explain(player)}")
        if request_table:
            request_table(frame[2])

    live()
    if player.finished:
        result = player.trace.result
        total, average, count = st.columns(3)
        total.metric("Total movement (cylinders)", f"{result.total:,}")
        average.metric("Cylinders per request", f"{result.average:,.3f}")
        count.metric("Requests serviced", len(result.service_order))
        ui.sequence("Service order", result.service_order)


def compare_tracks(player):
    controls("compare", player, comparison=True)

    @st.fragment(run_every=0.3 if player.playing else None)
    def live():
        if player.playing:
            player.tick()
            if player.finished:
                st.rerun()
        with st.container(border=True, key="comparison_tracks"):
            tracks = []
            for name in player.traces:
                view = player.at(name)
                row = track_data(view, view.frame(), compact=True)
                # Supply path events for interpolation between Python updates.
                if player.playing:
                    row["path"] = [
                        (s["From"], s["To"], s["Cumulative"], s["request"] is not None)
                        for s in view.trace.steps[view.step:]
                    ]
                tracks.append(row)
            track(key="comparison_track", data={
                "tracks": tracks, "distance": player.distance,
                "rate": player.rate * player.speed if player.playing else 0,
            })
            st.caption(f"Event {player.step} of {player.end_step}  ·  Blue pending  ·  Green serviced  ·  "
                       "Orange head  ·  Dashed start")

    live()
