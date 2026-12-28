import streamlit as st

from disk_scheduling import animation
from disk_scheduling.university import MAXIMUM, SIZES, Scenario

state = st.session_state
scenario = state.setdefault("university", Scenario())
STAGES = ("Incoming Requests", "Disk Scheduling", "Disk Failure", "Final Report")


def restart():
    for key in list(state):
        if key.startswith("campus_"):
            del state[key]
    state.university = Scenario()


def go(stage):
    if "campus_player" in state:
        state.campus_player.pause()
    scenario.stage = stage


def header():
    title, restart_col = st.columns([4, 1], vertical_alignment="center")
    title.title("The Assignment Deadline")
    restart_col.button("Restart Scenario", on_click=restart, icon=":material/restart_alt:")
    parts = []
    for i, label in enumerate(STAGES, 1):
        color = "#087956" if i < scenario.stage else "#205ccc" if i == scenario.stage else "#64748b"
        number = "✓" if i < scenario.stage else i
        parts.append(f'<div style="flex:1;border-bottom:3px solid {color};padding:6px 0;'
                     f'color:{color};font-weight:600;font-size:.9rem">{number} &nbsp; {label}</div>')
    st.html('<div style="display:flex;gap:12px">' + "".join(parts) + "</div>")


def request_table(statuses):
    rows = []
    for request, status in zip(scenario.requests, statuses):
        rows.append(f'<tr class="{status}"><td>{request.id}</td><td>{request.student}</td>'
                    f'<td>{request.file}</td><td>{request.operation}</td>'
                    f'<td>{request.cylinder}</td><td>● {status}</td></tr>')
    st.html("""
    <style>
        .requests {max-height:290px; overflow:auto; border:1px solid #d9e2ee; border-radius:10px}
        .requests table {width:100%; border-collapse:collapse; background:white; font-size:.9rem}
        .requests td,.requests th {padding:7px 14px; text-align:left; border:0; border-bottom:1px solid #edf1f6}
        .requests th {position:sticky; top:0; background:#e9eff8; font-weight:600}
        .requests .Active {background:#fff3e4}
        .requests .Active td:last-child {color:#a43e00;font-weight:600}
        .requests .Completed td:last-child {color:#087956}
        .requests .Pending td:last-child {color:#205ccc}
    </style>
    <div class="requests"><table><thead><tr><th>ID</th><th>Student</th><th>File</th>
    <th>Operation</th><th>Cylinder</th><th>Status</th></tr></thead><tbody>
    """ + "".join(rows) + "</tbody></table></div>")


def incoming():
    st.markdown("**11:55 PM** · Students are uploading assignments, downloading lectures and opening "
                "files before midnight. As the university server administrator, schedule their requests "
                "and plan how to keep files available if a drive fails.")
    with st.container(border=True, key="workload"):
        size, start, generate = st.columns([2, 2, 1.4], vertical_alignment="bottom")
        level = size.selectbox("Server workload", list(SIZES), list(SIZES).index(scenario.level),
                               format_func=lambda x: f"{x} · {SIZES[x]} requests", key="campus_level")
        head = start.number_input("Initial head position", 0, MAXIMUM, scenario.head, key="campus_head")
        if generate.button("Generate Requests", type="primary", width="stretch"):
            scenario.generate(level, head)
            state.pop("campus_player", None)
        st.caption("Simplified mechanical disk · 200 cylinders (0–199) · Each file operation targets one cylinder.")

    changed = (level, head) != (scenario.level, scenario.head)
    if scenario.queue and changed:
        st.info("Generate requests to apply these settings. The original queue and results are still saved.")

    @st.fragment(run_every=0.12 if scenario.visible < len(scenario.queue) else None)
    def arrivals():
        if scenario.visible < len(scenario.queue):
            scenario.visible = min(len(scenario.queue), scenario.visible + (2 if len(scenario.queue) > 12 else 1))
            if scenario.visible == len(scenario.queue):
                st.rerun()
        server, received, pending, initial = st.columns(4)
        server.container(key="server").metric("Server status", "Online")
        received.metric("Requests received", f"{scenario.visible} / {len(scenario.queue) or SIZES[level]}")
        pending.metric("Pending requests", scenario.visible)
        initial.metric("Initial head", scenario.head if scenario.queue else head)
        if scenario.visible < len(scenario.queue):
            if st.button("Skip to full queue"):
                scenario.visible = len(scenario.queue)
                st.rerun()
        else:
            if st.button("Continue to Disk Scheduling", type="primary",
                         disabled=not scenario.queue or changed):
                go(2)
                st.rerun()
        if scenario.visible:
            request_table([row.status for row in scenario.requests[:scenario.visible]])
        else:
            st.caption("Generate requests to see where student files are located on the disk.")

    arrivals()


def scheduling():
    st.write("Choose a service order for the server. Compare algorithms on the same queue.")
    name, direction = animation.select_algorithm("campus")
    player = animation.prepare("campus", name, scenario.queue, scenario.head, MAXIMUM, direction)
    animation.simulate("campus", player, request_table)
    if player.finished:
        scenario.selected = player.trace.result
        scenario.results[name, direction] = scenario.selected
    if scenario.results:
        st.subheader("Completed runs on this queue")
        st.dataframe([{
            "Algorithm": algorithm,
            "Direction / tie break": d if algorithm in animation.DIRECTIONAL else "—",
            "Total movement (cylinders)": result.total,
            "Cylinders per request": round(result.average, 3),
        } for (algorithm, d), result in scenario.results.items()], hide_index=True)
    back, onward = st.columns([1, 3])
    back.button("Back", on_click=go, args=(1,))
    onward.button("Continue to Disk Failure", type="primary", disabled=not player.finished,
                  on_click=go, args=(3,))


def disk_failure():
    st.subheader("Disk Failure")
    st.write(f"The server finished {len(scenario.queue)} requests using {scenario.selected.name}. "
             "Would students still have access to their files if a drive failed?")
    st.info("Part 2 will use this queue and scheduling result for the RAID exercise and final report.")
    st.button("Back", on_click=go, args=(2,))


def final_report():
    st.info("The final report will be available after the RAID exercise in Part 2.")
    st.button("Back", on_click=go, args=(3,))


header()
(incoming, scheduling, disk_failure, final_report)[scenario.stage - 1]()
