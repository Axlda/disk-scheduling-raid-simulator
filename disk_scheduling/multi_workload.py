"""Run the selected algorithms on every research workload."""

from matplotlib.figure import Figure

from .runner import run
from .workloads import WORKLOADS


def workload_totals(names):
    """Return one row per workload with each algorithm's total movement."""
    rows = []
    for workload, data in WORKLOADS.items():
        row = {"Workload": workload}
        for name in names:
            result = run(name, data["requests"], data["start_head"],
                         max_track=data["max_track"], direction=data["direction"])
            row[name] = result.total if result else None
        rows.append(row)
    return rows


def plot_workloads(rows, names):
    """Grouped bar chart: one group per workload, one bar per algorithm."""
    fig = Figure(figsize=(10, 4.5))
    ax = fig.subplots()
    width = 0.8 / max(len(names), 1)
    for i, name in enumerate(names):
        heights = [row[name] or 0 for row in rows]
        positions = [x + i * width for x in range(len(rows))]
        ax.bar(positions, heights, width, label=name)
    ax.set_xticks([x + width * (len(names) - 1) / 2 for x in range(len(rows))])
    ax.set_xticklabels([row["Workload"] for row in rows], rotation=20, ha="right")
    ax.set_ylabel("Total movement (cylinders)")
    ax.legend()
    fig.tight_layout()
    return fig
