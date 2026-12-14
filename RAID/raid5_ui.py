
import streamlit as st
from raid5 import create_raid5, recover_disk

st.set_page_config(
    page_title="RAID 5 Simulator",
    page_icon="💾",
    layout="wide"
)

st.title("💾 RAID 5 Simulator")
st.write("Data Striping | Distributed Parity | Disk Failure & Recovery")

# -----------------------------------
# 1. USER INPUT
# -----------------------------------

st.header("1. RAID Configuration")

disk_count = st.number_input(
    "Number of disks",
    min_value=3,
    max_value=8,
    value=3,
    step=1
)

data_text = st.text_input(
    "Data blocks (numbers 0-255)",
    value="10, 20, 30, 40, 50, 60"
)

try:
    data = [
        int(x)
        for x in data_text.replace(",", " ").split()
    ]
except ValueError:
    st.error("Please enter whole numbers only.")
    st.stop()

if not data or any(x < 0 or x > 255 for x in data):
    st.error("Enter data blocks between 0 and 255.")
    st.stop()

# Create the RAID 5 disk layout
layout = create_raid5(data, int(disk_count))

# -----------------------------------
# 2. DISK LAYOUT
# -----------------------------------

st.header("2. RAID 5 Disk Layout")

st.info(
    "Data blocks are distributed across disks. "
    "Parity is calculated using XOR and rotates between disks."
)

# Display disk status
disk_columns = st.columns(int(disk_count))

for i, column in enumerate(disk_columns):
    with column:
        st.success(f"💾 Disk {i + 1}\n\nHEALTHY")

# Build the disk layout table
normal_table = []

for stripe_index, stripe in enumerate(layout):
    row = {"Stripe": stripe_index + 1}

    for disk_index, block in enumerate(stripe):
        block_type, value = block
        row[f"Disk {disk_index + 1}"] = (
            f"{block_type}: {value}"
        )

    normal_table.append(row)

st.table(normal_table)

# -----------------------------------
# 3. DISK FAILURE
# -----------------------------------

st.header("3. Disk Failure Simulation")

failed_disk = st.selectbox(
    "Choose a disk to fail",
    options=list(range(int(disk_count))),
    format_func=lambda x: f"Disk {x + 1}"
)

if st.button("Simulate Disk Failure", type="primary"):

    st.error(f"❌ Disk {failed_disk + 1} has FAILED!")

    # Show which disk is damaged
    status_columns = st.columns(int(disk_count))

    for i, column in enumerate(status_columns):
        with column:
            if i == failed_disk:
                st.error(f"💥 Disk {i + 1}\n\nFAILED")
            else:
                st.success(f"💾 Disk {i + 1}\n\nHEALTHY")

    # Show the disk layout after failure
    st.subheader("Disk Layout After Failure")

    failed_table = []

    for stripe_index, stripe in enumerate(layout):
        row = {"Stripe": stripe_index + 1}

        for disk_index, block in enumerate(stripe):

            if disk_index == failed_disk:
                row[f"Disk {disk_index + 1}"] = "❌ LOST"
            else:
                block_type, value = block
                row[f"Disk {disk_index + 1}"] = (
                    f"{block_type}: {value}"
                )

        failed_table.append(row)

    st.table(failed_table)

    # -----------------------------------
    # 4. XOR RECOVERY
    # -----------------------------------

    st.header("4. Data Recovery Using XOR")

    st.write(
        "The missing blocks are reconstructed "
        "using only the surviving disks."
    )

    recovered = recover_disk(layout, failed_disk)

    recovery_table = []

    for stripe_index, stripe in enumerate(layout):

        # Collect only surviving block values
        surviving_values = []

        for disk_index, block in enumerate(stripe):
            if disk_index != failed_disk:
                surviving_values.append(block[1])

        recovered_value = recovered[stripe_index]

        # Show the XOR calculation
        calculation = " XOR ".join(
            str(value) for value in surviving_values
        )

        block_type = stripe[failed_disk][0]

        st.write(
            f"**Stripe {stripe_index + 1}:** "
            f"{calculation} = {recovered_value}"
        )

        recovery_table.append({
            "Stripe": stripe_index + 1,
            "Recovered Type": block_type,
            "Recovered Value": recovered_value
        })

    st.subheader("Recovered Disk Blocks")
    st.table(recovery_table)

    # Verify recovery by comparing with original blocks
    successful = all(
        recovered[i] == layout[i][failed_disk][1]
        for i in range(len(layout))
    )

    if successful:
        st.success(
            f"✅ Recovery successful! "
            f"Disk {failed_disk + 1} has been reconstructed."
        )
    else:
        st.error("Recovery failed!")

# -----------------------------------
# 5. CAPACITY INFORMATION
# -----------------------------------

st.header("5. RAID 5 Capacity & Fault Tolerance")

disk_capacity = st.number_input(
    "Capacity per disk (GB)",
    min_value=1,
    value=100,
    step=10
)

total_capacity = int(disk_count) * disk_capacity

usable_capacity = (
    int(disk_count) - 1
) * disk_capacity

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Raw Capacity",
    f"{total_capacity} GB"
)

col2.metric(
    "Usable Capacity",
    f"{usable_capacity} GB"
)

col3.metric(
    "Disk Failures Tolerated",
    "1"
)

st.warning(
    "RAID 5 can recover from one disk failure, "
    "but two simultaneous disk failures can cause data loss."
)

st.caption(
    "Educational RAID 5 simulation using XOR parity. "
    "This program does not modify real disks."
)
