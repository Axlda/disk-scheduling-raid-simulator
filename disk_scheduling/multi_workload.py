"""Run the selected algorithms on every research workload."""

import altair as alt
import pandas as pd

from .plots import algorithm_colors
from .runner import run
from .workloads import WORKLOADS


def workload_totals(names, workloads=WORKLOADS):
    """Return one row per chosen workload with each algorithm's total movement."""
    rows = []
    for workload, data in WORKLOADS.items():
        if workload not in workloads:
            continue
        row = {"Workload": workload}
        for name in names:
            result = run(name, data["requests"], data["start_head"],
                         max_track=data["max_track"], direction=data["direction"])
            row[name] = result.total if result else None
        rows.append(row)
    return rows


def plot_workloads(rows, names):
    """Grouped bar chart: one group per workload, one bar per algorithm."""
    colors = algorithm_colors(names)
    bars = pd.DataFrame([
        {"Workload": row["Workload"], "Algorithm": name, "Total": row[name]}
        for row in rows for name in names if row[name] is not None
    ], columns=["Workload", "Algorithm", "Total"])
    return alt.Chart(bars).mark_bar().encode(
        x=alt.X("Workload:N", title=None, sort=[row["Workload"] for row in rows],
                axis=alt.Axis(labelAngle=-20, labelLimit=260, labelOverlap=False)),
        xOffset=alt.XOffset("Algorithm:N", sort=names),
        y=alt.Y("Total:Q", title="Total movement (cylinders)"),
        color=alt.Color("Algorithm:N", legend=alt.Legend(orient="top", title=None, labelLimit=0),
                        scale=alt.Scale(domain=names, range=list(colors.values()))),
        tooltip=["Workload:N", "Algorithm:N",
                 alt.Tooltip("Total:Q", title="Total movement (cylinders)", format=",d")],
    ).properties(height=400, description="Total movement by workload and algorithm")
