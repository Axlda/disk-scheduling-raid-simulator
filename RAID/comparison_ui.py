import streamlit as st
import matplotlib.pyplot as plt

from RAID import raid0, raid1, raid5
from RAID.drive import Drive
from RAID.performance import measure
from RAID.plots import plot_comparison


def render_comparison():

    st.header("Performance and Reliability")

    st.info(
        "Compare RAID 0, RAID 1 and RAID 5 under "
        "identical experimental conditions."
    )

    # define the raid levels
    levels = {
        "RAID 0": raid0,
        "RAID 1": raid1,
        "RAID 5": raid5
    }

    # use the same workload for every raid level
    data = [10, 20, 30, 40]

    disk_count = 3
    disk_capacity = 4

    # 1. experimental configuration
    st.subheader("1. Experimental Configuration")

    col1, col2, col3 = st.columns(3)

    col1.metric("Number of disks", disk_count)
    col2.metric("Blocks per disk", disk_capacity)
    col3.metric("Input blocks", len(data))

    st.write("Input data")
    st.code(str(data))

    # 2. performance comparison
    st.subheader("2. Performance Comparison")

    reads = []
    writes = []
    performance_results = []

    # measure the operations for each raid level
    for name, module in levels.items():

        read_count, write_count = measure(module, data)

        reads.append(read_count)
        writes.append(write_count)

        performance_results.append({
            "RAID Level": name,
            "Read Operations": read_count,
            "Write Operations": write_count,
            "Total Operations": read_count + write_count
        })

    st.table(performance_results)

    # create a stacked bar chart
    fig, ax = plt.subplots(figsize=(8, 4))

    names = list(levels)

    ax.bar(
        names,
        writes,
        label="Writes",
        color="#2563EB"
    )

    ax.bar(
        names,
        reads,
        bottom=writes,
        label="Reads",
        color="#F59E0B"
    )

    # display the total operations above each bar
    for i in range(len(names)):

        total = reads[i] + writes[i]

        ax.text(
            i,
            total + 0.3,
            str(total),
            ha="center"
        )

    ax.set_title("Drive Operations Comparison")
    ax.set_ylabel("Number of operations")
    ax.set_ylim(0, max(
        r + w for r, w in zip(reads, writes)
    ) + 3)

    ax.legend()
    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "The chart measures simulated drive operations "
        "required to store the input data. "
        "Lower values indicate fewer operations."
    )

    # 3. reliability comparison
    st.subheader("3. Storage Capacity and Reliability")

    simulate_failure = st.checkbox(
        "Simulate a single disk failure",
        key="comparison_failure"
    )

    results = {}
    reliability_results = []

    # create an independent array for each raid level
    for name, module in levels.items():

        drives = [
            Drive(disk_capacity)
            for _ in range(disk_count)
        ]

        array = module.create_array(drives)

        array.write(data)

        # simulate the same failure for every raid level
        if simulate_failure:
            array.fail(0)

        status = array.status()

        results[name] = status

        # calculate storage efficiency
        raw_capacity = disk_count * disk_capacity

        usable_capacity = status["usable_capacity"]

        efficiency = (
            usable_capacity / raw_capacity
        ) * 100

        reliability_results.append({
            "RAID Level": name,
            "Raw Capacity": raw_capacity,
            "Usable Capacity": usable_capacity,
            "Storage Efficiency": f"{efficiency:.2f}%",
            "Available": "Yes" if status["available"] else "No",
            "Recovery State": status["recovery_state"].title()
        })

    st.table(reliability_results)

    # use the existing comparison charts
    comparison_fig = plot_comparison(results)

    st.pyplot(comparison_fig)
    plt.close(comparison_fig)

    # display the failure explanation
    if simulate_failure:

        st.error(
            "RAID 0: The array is unavailable because "
            "there is no redundant copy."
        )

        st.warning(
            "RAID 1: Data remains accessible through "
            "the surviving mirrors."
        )

        st.warning(
            "RAID 5: Missing data can be reconstructed "
            "using XOR parity."
        )

    else:

        st.success(
            "All RAID arrays are operating normally."
        )

    # 4. experimental observations
    st.subheader("4. Experimental Observations")

    st.write(
        "**RAID 0:** Provides maximum storage efficiency "
        "and the lowest operation count in this experiment."
    )

    st.write(
        "**RAID 1:** Provides redundancy through mirroring "
        "at the cost of additional storage and writes."
    )

    st.write(
        "**RAID 5:** Provides single-disk fault tolerance "
        "with distributed parity and additional parity operations."
    )

    st.caption(
        "This educational simulation measures block operations. "
        "Actual hardware speed and disk latency are outside "
        "the scope of this experiment."
    )


# allow independent execution
if __name__ == "__main__":

    st.set_page_config(
        page_title="RAID Comparison",
        page_icon="📊",
        layout="wide"
    )

    render_comparison()