import streamlit as st

from disk_scheduling.compare import compare_fcfs_ifcfs, total_movement
from disk_scheduling.plots import plot_paths


def main():
    st.set_page_config(page_title="FCFS vs. IFCFS")
    st.title("FCFS vs. IFCFS")

    with st.form("workload"):
        queue_text = st.text_input(
            "Request queue",
            value="80, 50, 30, 40, 5, 10",
            help="Enter cylinder numbers separated by commas or spaces.",
        )
        start_column, max_column = st.columns(2)
        start_head = start_column.number_input("Starting cylinder", min_value=0, value=20)
        max_track = max_column.number_input("Maximum cylinder", min_value=0, value=100)
        st.form_submit_button("Run comparison", type="primary")

    st.caption(
        "The default queue and starting cylinder reproduce "
        "[Case 1 from Mishra (2012)]"
        "(https://research.ijcaonline.org/volume47/number13/pxc3880298.pdf#page=2)."
    )

    try:
        requests = [int(value) for value in queue_text.replace(",", " ").split()]
    except ValueError:
        st.error("Enter whole cylinder numbers separated by commas or spaces.")
        return

    try:
        results = compare_fcfs_ifcfs(requests, start_head, max_track=max_track)
    except ValueError as error:
        st.error(str(error))
        return

    rows = []
    paths = {}
    for name, (service_order, head_path) in results.items():
        paths[name] = head_path
        rows.append({
            "Algorithm": name,
            "Movement (cylinders)": f"{total_movement(head_path):,}",
            "Service order": " \u2192 ".join(map(str, service_order)) or "No requests",
        })

    st.subheader("Results")
    st.table(rows)
    st.pyplot(
        plot_paths(paths),
        alt="Cylinder at each movement step for FCFS and IFCFS.",
    )


if __name__ == "__main__":
    main()
