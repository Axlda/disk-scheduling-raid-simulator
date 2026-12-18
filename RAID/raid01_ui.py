import streamlit as st

from RAID import raid0, raid1
from RAID.drive import Drive


def render_raid01(level):

    # create a unique prefix for each raid level
    prefix = level.lower().replace(" ", "_")

    st.header(f"{level} Simulator")

    if level == "RAID 0":
        st.info(
            "Data is distributed across multiple disks. "
            "A single disk failure makes the array unavailable."
        )
        module = raid0

    else:
        st.info(
            "Data is mirrored across multiple disks. "
            "The array remains available while a working mirror survives."
        )
        module = raid1

    # 1. raid configuration
    st.subheader("1. RAID Configuration")

    left, right = st.columns(2)

    count = left.number_input(
        "Number of disks",
        min_value=2,
        max_value=8,
        value=2,
        step=1,
        key=f"{prefix}_count"
    )

    size = right.number_input(
        "Blocks per disk",
        min_value=1,
        max_value=64,
        value=4,
        step=1,
        key=f"{prefix}_size"
    )

    config = (count, size)

    array_key = f"{prefix}_array"
    config_key = f"{prefix}_config"

    reset = st.button(
        "Reset simulation",
        key=f"{prefix}_reset"
    )

    # create a new array when the configuration changes
    if reset or st.session_state.get(config_key) != config:

        drives = [Drive(size) for _ in range(count)]

        st.session_state[array_key] = module.create_array(drives)
        st.session_state[config_key] = config

    array = st.session_state[array_key]

    st.caption(
        "Changing the configuration starts a new simulation."
    )

    # 2. data input
    st.subheader("2. Write Data")

    text = st.text_input(
        "Data blocks (0-255)",
        "10, 20, 30, 40",
        key=f"{prefix}_data"
    )

    if st.button(
        "Write data",
        type="primary",
        disabled=not array.status()["available"],
        key=f"{prefix}_write"
    ):
        try:
            values = [
                int(x)
                for x in text.replace(",", " ").split()
            ]

            if not values or any(x < 0 or x > 255 for x in values):
                raise ValueError("Enter values between 0 and 255.")

            array.write(values)

            st.success(
                f"Successfully added {len(values)} blocks."
            )

        except (ValueError, RuntimeError) as error:
            st.error(str(error))

    # 3. disk failure and recovery
    st.subheader("3. Disk Failure and Recovery")

    index = st.selectbox(
        "Select disk",
        list(range(count)),
        format_func=lambda i: f"Disk {i + 1}",
        key=f"{prefix}_disk"
    )

    state = array.status()
    disk = state["drives"][index]
    active = state["available"]

    if st.button(
        "Fail disk",
        disabled=disk["failed"],
        key=f"{prefix}_fail"
    ):
        array.fail(index)
        st.rerun()

    # raid 1 supports replacement and rebuilding
    if level == "RAID 1":

        if st.button(
            "Replace disk",
            disabled=not (disk["failed"] and active),
            key=f"{prefix}_replace"
        ):
            array.replace(index, Drive(size))
            st.rerun()

        ready = (
            active
            and disk["needs_rebuild"]
            and not disk["failed"]
        )

        if st.button(
            "Rebuild disk",
            disabled=not ready,
            key=f"{prefix}_rebuild"
        ):
            array.rebuild(index)
            st.rerun()

    # 4. array information
    st.subheader("4. Array Overview")

    left, middle, right = st.columns(3)

    left.metric(
        "Raw capacity",
        f"{count * size} blocks"
    )

    middle.metric(
        "Usable capacity",
        f"{array.capacity} blocks"
    )

    right.metric(
        "Array state",
        state["recovery_state"].title()
    )

    # display individual disk status
    columns = st.columns(count)

    for drive, column in zip(state["drives"], columns):

        name = f"Disk {drive['index'] + 1}"

        if drive["failed"]:
            column.error(f"{name}\n\nFAILED")

        elif drive.get("needs_rebuild"):
            column.warning(f"{name}\n\nREBUILD REQUIRED")

        else:
            column.success(f"{name}\n\nHEALTHY")

    # 5. disk layout
    st.subheader("5. Disk Layout")

    layout = {"Slot": list(range(size))}

    for drive in state["drives"]:

        name = f"Disk {drive['index'] + 1}"

        if drive["failed"]:
            layout[name] = ["Failed"] * size

        elif drive.get("needs_rebuild"):
            layout[name] = ["Waiting for rebuild"] * size

        else:
            layout[name] = [
                str(x) if x is not None else "—"
                for x in drive["blocks"]
            ]

    st.table(layout)

    # 6. read the stored data
    if not active:

        st.error(
            "Data unavailable. Reset the simulation to start again."
        )

    elif array.blocks_written:

        data = [
            array.read(i)
            for i in range(array.blocks_written)
        ]

        st.subheader("Data read back in order")
        st.code(str(data))


# allow the simulator to run independently
if __name__ == "__main__":

    st.set_page_config(
        page_title="RAID Simulator",
        page_icon="💾",
        layout="wide"
    )

    st.title("RAID 0 and RAID 1 Simulator")

    tab0, tab1 = st.tabs(["RAID 0", "RAID 1"])

    with tab0:
        render_raid01("RAID 0")

    with tab1:
        render_raid01("RAID 1")