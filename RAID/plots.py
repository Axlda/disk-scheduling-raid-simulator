
"""Simple RAID comparison charts for capacity and availability."""

import matplotlib.pyplot as plt


def plot_comparison(results):
    """Return a Matplotlib figure comparing RAID arrays.

    Results example:
        {
            "RAID 0": raid0.status(),
            "RAID 1": raid1.status(),
            "RAID 5": raid5.status()
        }

    Capacity is measured in data blocks, not GB.
    Availability is 1 for available and 0 for unavailable.
    """

    if not results:
        raise ValueError("Provide at least one RAID result.")

    labels = []
    capacities = []
    available_values = []
    states = []

    for name, result in results.items():
        if hasattr(result, "status"):
            result = result.status()

        labels.append(name)
        capacities.append(result["usable_capacity"])
        available_values.append(1 if result["available"] else 0)
        states.append(result["recovery_state"])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))

    # Compare usable storage capacity
    axes[0].bar(labels, capacities)
    axes[0].set_title("Usable capacity")
    axes[0].set_ylabel("Data blocks")

    for i, capacity in enumerate(capacities):
        axes[0].text(
            i, capacity, str(capacity),
            ha="center", va="bottom"
        )

    # Compare whether arrays are currently available
    axes[1].bar(labels, available_values)
    axes[1].set_title("Current data availability")
    axes[1].set_ylim(0, 1.25)
    axes[1].set_yticks(
        [0, 1],
        ["Unavailable", "Available"]
    )

    for i, (value, state) in enumerate(zip(available_values, states)):
        axes[1].text(
            i, value + 0.05, state,
            ha="center", va="bottom"
        )

    fig.suptitle("RAID comparison (educational simulation)")
    fig.tight_layout()

    return fig
