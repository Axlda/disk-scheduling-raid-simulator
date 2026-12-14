
import streamlit as st
from raid5 import create_raid5, recover_disk

st.set_page_config(page_title="RAID 5 Simulator")

st.title("RAID 5 Simulator")
st.write("Data Striping, Distributed Parity and Disk Recovery")

# User input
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
        int(x) for x in data_text.replace(",", " ").split()
    ]

    if not data or any(x < 0 or x > 255 for x in data):
        st.error("Enter data blocks between 0 and 255.")
        st.stop()

except ValueError:
    st.error("Please enter whole numbers only.")
    st.stop()

# Create RAID 5 layout
layout = create_raid5(data, int(disk_count))

st.subheader("RAID 5 Disk Layout")

table = []

for i, stripe in enumerate(layout):
    row = {"Stripe": i + 1}

    for j, block in enumerate(stripe):
        block_type, value = block
        row[f"Disk {j + 1}"] = f"{block_type}: {value}"

    table.append(row)

st.table(table)

# Disk failure simulation
st.subheader("Disk Failure Simulation")

failed_disk = st.selectbox(
    "Choose a disk to fail",
    list(range(int(disk_count))),
    format_func=lambda x: f"Disk {x + 1}"
)

if st.button("Simulate Disk Failure"):
    st.error(f"Disk {failed_disk + 1} has failed!")

    # Reconstruct the lost blocks
    recovered = recover_disk(layout, failed_disk)

    recovery_table = []

    for i, stripe in enumerate(layout):
        original = stripe[failed_disk][1]

        recovery_table.append({
            "Stripe": i + 1,
            "Lost Block": original,
            "Recovered Block": recovered[i]
        })

    st.table(recovery_table)

    if all(
        recovered[i] == layout[i][failed_disk][1]
        for i in range(len(layout))
    ):
        st.success("Recovery successful!")
    else:
        st.error("Recovery failed!")

# Capacity information
st.subheader("RAID 5 Capacity")

st.write(
    f"With {disk_count} equal-sized disks, "
    f"RAID 5 provides the usable capacity "
    f"of {int(disk_count) - 1} disks."
)

st.info(
    "RAID 5 can tolerate one disk failure "
    "using distributed XOR parity."
)
