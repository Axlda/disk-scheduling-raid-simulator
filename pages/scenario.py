import csv
from io import StringIO

import streamlit as st

from RAID.experiment import DESCRIPTIONS, LEVELS
from RAID.visualization import actions, drive_select, operate, show_array
from disk_scheduling.compare import difference, interpretation
from disk_scheduling.plots import plot_totals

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
            for key in list(state):
                if key.startswith("campus_raid"):
                    del state[key]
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


def try_another():
    levels = list(LEVELS)
    level = levels[(levels.index(scenario.experiment.level) + 1) % len(levels)]
    state.campus_raid_level = level
    scenario.storage(level, fresh=True)
    state.pop("campus_raid_animation", None)


def disk_failure():
    st.write(f"{scenario.selected.name} serviced {len(scenario.queue)} requests. Can students retrieve "
             "their uploads after a drive fails? RAID determines placement independently of the scheduling order.")
    current = scenario.experiment
    levels = list(LEVELS)
    select, description = st.columns([1, 2.5], vertical_alignment="bottom")
    level = select.selectbox("RAID level", levels, index=levels.index(current.level) if current else 0,
                             key="campus_raid_level")
    description.caption(DESCRIPTIONS[level] + " Three drives · four blocks per drive.")
    exp = scenario.storage(level)
    if current is not exp:
        state.pop("campus_raid_animation", None)
    with st.expander(f"{len(scenario.files)} assignments · one simulated block per upload"):
        for i, file in enumerate(scenario.files):
            st.write(f"B{i+1} · {file}")
        st.caption("Each block stores the numeric request ID. All RAID levels use the same files.")
    if not exp.original:
        st.button("Store Student Files", type="primary", key="campus_raid_store",
                  on_click=operate, args=(exp, "campus_raid", exp.write, scenario.payload))
    index = exp.failed_index
    if index is None:
        index = drive_select(exp, "campus_raid", st) if exp.original else 0
    show_array(exp, "campus_raid", index)
    actions(exp, "campus_raid", index, scenario.files)
    if exp.original and index == exp.failed_index:
        st.caption(f"Drive {index+1} failed in this experiment · Recovery · {exp.recovery}")
    back, retry, report = st.columns([1, 1.4, 1.5])
    back.button("Back", on_click=go, args=(2,))
    retry.button("Try Another RAID Level", on_click=try_another, disabled=not exp.retrieval)
    report.button("Continue to Final Report", type="primary", on_click=go, args=(4,),
                  disabled=not scenario.raid_results())
    if not exp.retrieval:
        st.caption("Attempt retrieval after a failure to include this experiment in the report.")


def final_report():
    raids = scenario.raid_results()
    totals = {}
    runs = []
    baseline = next(iter(scenario.results.values()))
    for (name, direction), result in scenario.results.items():
        label = f"{name} ({direction})" if name in animation.DIRECTIONAL else name
        totals[label] = result.total
        runs.append({"Algorithm": label, "Movement": result.total, "Cylinders/request": round(result.average, 3),
                     "Completed": len(result.service_order), "Change vs. first run": difference(baseline.total, result.total)})
    names = list(dict.fromkeys(r.name for r in scenario.results.values()))
    levels = list(dict.fromkeys(r["RAID level"] for r in raids))
    st.subheader("Final Report")
    st.write(f"**{scenario.level} workload** · {len(scenario.queue)} requests · Starting cylinder {scenario.head} "
             f"· {len(names)} {'algorithm' if len(names) == 1 else 'algorithms'} · {', '.join(levels)}")
    st.subheader("Disk scheduling")
    st.table(runs)
    st.write(interpretation(totals, runs[0]["Algorithm"]))
    if len(runs) > 1:
        with st.expander("Compare head movement"):
            st.pyplot(plot_totals(totals))

    st.subheader("Availability after a single drive failure")
    st.dataframe(raids, hide_index=True, column_order=[k for k in raids[0] if k != "Assignment"])
    successful = sum(row["Retrieval"] == "Success" for row in raids)
    rebuilt = sum(row["Recovery"] == "Verified" for row in raids)
    maintained = list(dict.fromkeys(row["RAID level"] for row in raids if row["Retrieval"] == "Success"))
    if maintained:
        st.write(f"{', '.join(maintained)} maintained access during a failure. "
                 f"Successful reads · **{successful}/{len(raids)}** · Verified rebuilds · **{rebuilt}**")
    else:
        st.write("No assignment could be read after the failures in these trials.")
    st.caption("Scheduling changes how far the head travels. RAID uses mirrors or parity to protect "
               "access at the cost of usable space. Each array here had 12 raw blocks.")
    output = StringIO()
    rows = [{"Stage": "Scheduling", **row} for row in runs] + [{"Stage": "RAID", **row} for row in raids]
    writer = csv.DictWriter(output, fieldnames=["Workload", "Requests", "Initial head", "Stage", *runs[0], *raids[0]])
    writer.writeheader()
    for row in rows:
        writer.writerow({"Workload": scenario.level, "Requests": len(scenario.queue),
                         "Initial head": scenario.head, **row})
    back, export, disk, raid = st.columns([.6, 1, 1.5, 1.3])
    back.button("Back", on_click=go, args=(3,))
    export.download_button("Download CSV", output.getvalue(), "deadline.csv", "text/csv", on_click="ignore")
    disk.page_link("pages/disk_simulator.py", label="Explore Disk Scheduling")
    raid.page_link("pages/raid_simulator.py", label="Explore RAID Simulator")


header()
(incoming, scheduling, disk_failure, final_report)[scenario.stage - 1]()
