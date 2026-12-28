"""Streamlit controls shared by the standalone lab and university scenario."""
from pathlib import Path

import streamlit as st

from .experiment import DESCRIPTIONS, Experiment

cards = st.components.v2.component(
    "raid_cards", js=Path(__file__).with_name("drives.js").read_text(encoding="utf-8")
)


def operate(exp, key, action, *args):
    """Only widget callbacks mutate storage. Drawing a replay never writes."""
    state = st.session_state
    state.pop(key + "_animation", None)
    try:
        if action == "sample":
            index = args[0]
            exp.write(parse(state[key + "_data"]))
            exp.fail(index)
            exp.replace(index)
            exp.rebuild(index)
        elif action == "input":
            exp.write(parse(state[key + "_data"]))
        else:
            action(*args)
    except (ValueError, IndexError, RuntimeError) as error:
        exp.error, exp.message = True, str(error)
    else:
        if exp.events:
            state[key + "_animation"] = True


def parse(text):
    try:
        return [int(v) for v in text.replace(",", " ").split()]
    except ValueError:
        raise ValueError("Use whole numbers separated by spaces or commas.") from None


def metrics(exp):
    status = exp.status
    raw, usable, efficiency, active, health = st.columns([1, 1, 1, 1, 1.25])
    raw.metric("Raw blocks", exp.raw)
    usable.metric("Usable blocks", status["usable_capacity"], help="Total logical capacity before any writes.")
    efficiency.metric("Efficiency", f"{100 * exp.array.capacity / exp.raw:.1f}%")
    active.metric("Healthy drives", f"{exp.healthy} / {exp.count}")
    health.metric("Array status", status["recovery_state"].title())


def parity_details(exp):
    with st.expander("Inspect XOR parity by stripe"):
        st.caption("XOR combines the data in each stripe. An unwritten slot contributes zero.")
        status = exp.status
        rows = []
        for slot, parity in enumerate(status["parity_locations"]):
            cells = [None if d["failed"] or d.get("needs_rebuild") else d["blocks"][slot] or 0
                     for d in status["drives"]]
            missing = [i for i, value in enumerate(cells) if value is None]
            target = missing[0] if missing else parity
            terms = [v for i, v in enumerate(cells) if i != target]
            if len(missing) > 1:
                calculation = "Insufficient surviving blocks"
            else:
                # Demonstrate the same XOR on the readable values, without
                # claiming a replacement has been installed or written.
                value = 0
                for term in terms:
                    value ^= term
                calculation = " XOR ".join(map(str, terms)) + f" = {value}"
            rows.append({"Stripe": slot + 1, "Parity drive": parity + 1,
                         "Solve for drive": target + 1, "XOR calculation": calculation})
        st.dataframe(rows, hide_index=True)


def show_array(exp, key, index):
    metrics(exp)
    replay = st.session_state.pop(key + "_animation", False)
    if replay:
        st.caption("The operation has finished. The cards replay its recorded writes.")
    cards(key=key + "_cards", data={
        "level": exp.level, "drives": exp.status["drives"], "selected": index,
        "labels": exp.layout(), "action": exp.action, "sources": exp.sources,
        "before": exp.before if replay else [], "events": exp.events if replay else [],
    })
    if exp.message and not (exp.error and exp.action == "Read" and not exp.status["available"]):
        message = st.error if exp.error else st.success
        message(exp.message)
    if exp.level == "RAID 5" and exp.original:
        parity_details(exp)


def drive_select(exp, key, column):
    return column.selectbox("Select drive", range(exp.count), key=key + "_disk",
                            format_func=lambda i: f"Drive {i+1}")


def actions(exp, key, index, files=None):
    status = exp.status
    disk = status["drives"][index]
    guided = files is not None
    failed = exp.failed_index is not None
    if not exp.original:
        return
    if guided and not failed:
        st.caption("A student needs an assignment. Simulate an unexpected failure on the selected drive.")
    if not status["available"]:
        reason = {
            "RAID 0": "No redundant copy exists. A blank replacement cannot restore the data. Start over or restore a backup.",
            "RAID 1": "No readable mirror survives. The array cannot be rebuilt.",
            "RAID 5": "Two or more drives are missing. Single parity cannot recover those blocks.",
        }
        st.error("Data unavailable. " + reason[exp.level])
        if not guided and exp.action == "Read":
            st.caption(f"Read failed · {exp.message}")
    elif exp.healthy < exp.count:
        st.warning("Degraded · " + ("A surviving mirror can still serve reads." if exp.level == "RAID 1"
                                   else "Missing data can be read using surviving blocks and parity."))

    if not guided or not failed:
        fail_key = "raid5_simulate" if key == "raid5" else key + "_fail"
        st.button("Simulate Disk Failure", key=fail_key,
                  disabled=disk["failed"] or not status["available"],
                  on_click=operate, args=(exp, key, exp.fail, index))
    if guided and not failed:
        return

    # The guided experiment records retrieval during the failure, before repair.
    if not guided or (disk["failed"] and exp.recovery != "Verified"):
        choose, retrieve = st.columns([2, 1], vertical_alignment="bottom")
        block = choose.selectbox("Student assignment" if guided else "Logical block",
                                 range(len(exp.original)), key=key + "_block",
                                 format_func=lambda i: files[i] if guided else f"B{i+1}")
        retrieve.button("Retrieve Assignment" if guided else "Read block", key=key + "_read",
                        on_click=operate, args=(exp, key, exp.read, block), width="stretch")
    if guided and exp.retrieval:
        block, success = exp.retrieval
        if success:
            st.success(f"Assignment retrieved successfully during the failure · {files[block]}")
        else:
            st.error("The assignment could not be retrieved during the failure.")
    if exp.level == "RAID 0" or not status["available"] or (guided and not exp.retrieval):
        return
    if disk["failed"]:
        st.button("Replace disk", key=key + "_replace", on_click=operate,
                  args=(exp, key, exp.replace, index))
    elif disk.get("needs_rebuild"):
        st.button("Start rebuild", key=key + "_rebuild", type="primary", on_click=operate,
                  args=(exp, key, exp.rebuild, index))


@st.fragment
def standalone(level, key):
    state = st.session_state
    old = state.get(key + "_experiment")
    minimum = 3 if level == "RAID 5" else 2
    st.caption(DESCRIPTIONS[level] + " Changing drive count or block capacity initializes an empty array.")
    with st.container(border=True):
        drives, blocks, data = st.columns([1, 1, 2])
        count = drives.number_input("Number of disks", minimum, 8, old.count if old else minimum,
                                    key=key + "_count")
        size = blocks.number_input("Blocks per disk", 1, 64, old.size if old else 4, key=key + "_size")
        sample = "10, 20, 30, 40, 50, 60" if level == "RAID 5" else "10, 20, 30, 40"
        data.text_input("Data blocks (0-255)", sample, key=key + "_data")
        select, write, reset = st.columns([1, 1, 1.3], vertical_alignment="bottom")
        clear = reset.button("Reset simulation", key=key + "_reset", width="stretch")
        if clear or old is None or (old.count, old.size) != (count, size):
            old = Experiment(level, count, size)
            state[key + "_experiment"] = old
            state[key + "_array"] = old.array
            state.pop(key + "_animation", None)
            state.pop(key + "_disk", None)
            state.pop(key + "_block", None)
        exp = old
        index = drive_select(exp, key, select)
        writable = exp.status["available"] and (level != "RAID 5" or exp.healthy == count)
        write.button("Write data", key=key + "_write", type="primary", width="stretch",
                     disabled=not writable, on_click=operate, args=(exp, key, "input"))

    show_array(exp, key, index)
    actions(exp, key, index)
    if level == "RAID 5" and not exp.original:
        st.button("Run sample failure and recovery", key="raid5_fail", on_click=operate,
                  args=(exp, key, "sample", index),
                  help="Write the entered data, fail the selected drive, replace it and verify the rebuild.")
    with st.expander("Storage details"):
        st.write(f"{len(exp.original)} of {exp.array.capacity} logical blocks written · "
                 f"{exp.array.capacity - len(exp.original)} unallocated")
        if level == "RAID 5":
            gb = st.number_input("Capacity per disk (GB)", min_value=1, value=100, step=10, key="raid5_capacity")
            st.caption(f"Equivalent storage · {count*gb} GB raw · {exp.array.capacity*gb/size:g} GB usable "
                       "· tolerates one drive failure")
        if exp.original and exp.status["available"]:
            st.write("Data read back in order")
            st.code(str([exp.array.read(i) for i in range(len(exp.original))]))
            exp.log.clear()
