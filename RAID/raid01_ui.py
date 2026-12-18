import streamlit as st

from RAID import raid0, raid1
from RAID.drive import Drive


# configure the page
st.set_page_config(
    page_title="RAID 0 and RAID 1 Simulator",
    page_icon="💾",
    layout="wide"
)

st.title("💾 RAID 0 and RAID 1 Simulator")

st.write("Data striping, mirroring, disk failure and recovery")


# 1. raid configuration
st.header("1. RAID Configuration")

left, middle, right = st.columns(3)

level = left.selectbox(
    "RAID level",
    ["RAID 0", "RAID 1"]
)

count = middle.number_input(
    "Number of disks",
    min_value=2,
    max_value=8,
    value=2,
    step=1
)

size = right.number_input(
    "Blocks per disk",
    min_value=1,
    max_value=64,
    value=4,
    step=1
)


# explain the selected raid level
if level == "RAID 0":
    st.info(
        "RAID 0 distributes data across multiple disks. "
        "A single disk failure makes the array unavailable."
    )
else:
    st.info(
        "RAID 1 stores identical copies of data across disks. "
        "Data remains accessible while a working mirror survives."
    )


# keep the array between button clicks
config = (level, count, size)

reset = st.button("Reset simulation")

if reset or st.session_state.get("config") != config:

    module = raid0 if level == "RAID 0" else raid1

    drives = [Drive(size) for _ in range(count)]

    st.session_state.array = module.create_array(drives)
    st.session_state.config = config

array = st.session_state.array

st.caption(
    "Changing the RAID configuration starts a new simulation."
)


# 2. data input
st.header("2. Write Data")

text = st.text_input(
    "Data blocks (0-255)",
    "10, 20, 30, 40"
)

if st.button(
    "Write data",
    type="primary",
    disabled=not array.status()["available"]
):
    try:
        # convert the input into integer blocks
        values = [
            int(x)
            for x in text.replace(",", " ").split()
        ]

        # validate the input values
        if not values or any(x < 0 or x > 255 for x in values):
            raise ValueError("Enter values between 0 and 255.")

        array.write(values)

        st.success(f"Successfully added {len(values)} blocks.")

    except (ValueError, RuntimeError) as error:
        st.error(str(error))


# 3. disk failure and recovery
st.header("3. Disk Failure and Recovery")

index = st.selectbox(
    "Select disk",
    range(count),
    format_func=lambda i: f"Disk {i + 1}"
)

state = array.status()
disk = state["drives"][index]
active = state["available"]


# simulate a disk failure
if st.button(
    "Fail disk",
    disabled=disk["failed"]
):
    array.fail(index)
    st.rerun()


# replacement and rebuilding are supported by raid 1
if level == "RAID 1":

    if st.button(
        "Replace disk",
        disabled=not (disk["failed"] and active)
    ):
        array.replace(index, Drive(size))
        st.rerun()

    # rebuilding requires a surviving mirror
    ready = (
        active
        and disk["needs_rebuild"]
        and not disk["failed"]
    )

    if st.button(
        "Rebuild disk",
        disabled=not ready
    ):
        array.rebuild(index)
        st.rerun()


# 4. array information
st.header("4. Array Overview")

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


# 5. disk layout
st.header("5. Disk Layout")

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


# 6. display the original data in logical order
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