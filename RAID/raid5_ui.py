import streamlit as st

from RAID.raid5 import create_raid5, recover_disk


def render_raid5():

    st.header("RAID 5 Simulator")

    st.info(
        "RAID 5 distributes data and parity across disks. "
        "XOR parity allows recovery after a single disk failure."
    )

    # 1. raid configuration
    st.subheader("1. RAID Configuration")

    left, right = st.columns(2)

    disk_count = left.number_input(
        "Number of disks",
        min_value=3,
        max_value=8,
        value=3,
        step=1,
        key="raid5_count"
    )

    disk_capacity = right.number_input(
        "Capacity per disk (GB)",
        min_value=1,
        value=100,
        step=10,
        key="raid5_capacity"
    )

    data_text = st.text_input(
        "Data blocks (0-255)",
        value="10, 20, 30, 40, 50, 60",
        key="raid5_data"
    )

    # validate the entered data
    try:
        data = [
            int(x)
            for x in data_text.replace(",", " ").split()
        ]
    except ValueError:
        st.error("Please enter whole numbers only.")
        return

    if not data or any(x < 0 or x > 255 for x in data):
        st.error("Enter data blocks between 0 and 255.")
        return

    # create the raid 5 disk layout
    layout = create_raid5(data, int(disk_count))

    # 2. disk layout
    st.subheader("2. RAID 5 Disk Layout")

    disk_columns = st.columns(int(disk_count))

    for i, column in enumerate(disk_columns):
        column.success(f"Disk {i + 1}\n\nHEALTHY")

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

    # 3. disk failure simulation
    st.subheader("3. Disk Failure and Recovery")

    failed_disk = st.selectbox(
        "Choose a disk to fail",
        options=list(range(int(disk_count))),
        format_func=lambda x: f"Disk {x + 1}",
        key="raid5_failed_disk"
    )

    if st.button(
        "Simulate disk failure",
        type="primary",
        key="raid5_fail"
    ):

        st.error(f"Disk {failed_disk + 1} has failed.")

        status_columns = st.columns(int(disk_count))

        for i, column in enumerate(status_columns):

            if i == failed_disk:
                column.error(f"Disk {i + 1}\n\nFAILED")

            else:
                column.success(f"Disk {i + 1}\n\nHEALTHY")

        # display the layout after failure
        st.subheader("Disk Layout After Failure")

        failed_table = []

        for stripe_index, stripe in enumerate(layout):

            row = {"Stripe": stripe_index + 1}

            for disk_index, block in enumerate(stripe):

                if disk_index == failed_disk:
                    row[f"Disk {disk_index + 1}"] = "LOST"

                else:
                    block_type, value = block
                    row[f"Disk {disk_index + 1}"] = (
                        f"{block_type}: {value}"
                    )

            failed_table.append(row)

        st.table(failed_table)

        # 4. xor recovery
        st.subheader("4. Data Recovery Using XOR")

        st.write(
            "Missing blocks are reconstructed using "
            "the surviving blocks in each stripe."
        )

        recovered = recover_disk(layout, failed_disk)

        recovery_table = []

        for stripe_index, stripe in enumerate(layout):

            surviving_values = []

            for disk_index, block in enumerate(stripe):

                if disk_index != failed_disk:
                    surviving_values.append(block[1])

            calculation = " XOR ".join(
                str(value) for value in surviving_values
            )

            block_type = stripe[failed_disk][0]

            st.write(
                f"**Stripe {stripe_index + 1}:** "
                f"{calculation} = {recovered[stripe_index]}"
            )

            recovery_table.append({
                "Stripe": stripe_index + 1,
                "Recovered type": block_type,
                "Recovered value": recovered[stripe_index]
            })

        st.subheader("Recovered Disk Blocks")

        st.table(recovery_table)

        # verify that reconstruction was successful
        successful = all(
            recovered[i] == layout[i][failed_disk][1]
            for i in range(len(layout))
        )

        if successful:
            st.success(
                f"Recovery successful! "
                f"Disk {failed_disk + 1} has been reconstructed."
            )

        else:
            st.error("Recovery failed.")

    # 5. capacity information
    st.subheader("5. Capacity and Fault Tolerance")

    total_capacity = int(disk_count) * disk_capacity

    usable_capacity = (
        int(disk_count) - 1
    ) * disk_capacity

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Raw capacity",
        f"{total_capacity} GB"
    )

    col2.metric(
        "Usable capacity",
        f"{usable_capacity} GB"
    )

    col3.metric(
        "Disk failures tolerated",
        "1"
    )

    st.warning(
        "RAID 5 can recover from one disk failure. "
        "Two simultaneous disk failures can cause data loss."
    )


# allow the simulator to run independently
if __name__ == "__main__":

    st.set_page_config(
        page_title="RAID 5 Simulator",
        page_icon="💾",
        layout="wide"
    )

    render_raid5()