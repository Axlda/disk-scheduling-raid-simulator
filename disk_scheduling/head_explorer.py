"""Compare ODSA with Elnaas & Sullabi from every starting head position."""
import altair as alt
import pandas as pd

from .plots import algorithm_colors
from .runner import run

EXPLORED = ("ODSA", "Elnaas & Sullabi (2024)")
MAX_POSITIONS = 5000  # Keeps the chart responsive on very large disks.


def totals_at(queue, head, maximum, direction):
    """Return each algorithm's total movement from one starting head."""
    return {name: run(name, queue, head, max_track=maximum, direction=direction).total
            for name in EXPLORED}


def position_step(maximum):
    """Return 1 to use every position, or a wider gap above MAX_POSITIONS."""
    return maximum // MAX_POSITIONS + 1


def head_totals(queue, maximum, direction):
    """Return one row per starting head with both totals."""
    return [{"Starting head": head, **totals_at(queue, head, maximum, direction)}
            for head in range(0, maximum + 1, position_step(maximum))]


def verdict(totals, head):
    """Say which algorithm moves less from this head, and by how much."""
    shorter, longer = sorted(totals, key=totals.get)
    gap = totals[longer] - totals[shorter]
    if not gap:
        return f"From cylinder {head:,}, both algorithms tie at {totals[shorter]:,} cylinders."
    unit = "cylinder" if gap == 1 else "cylinders"
    return f"From cylinder {head:,}, {shorter} is shorter by {gap:,} {unit}."


def plot_heads(rows, head, selected=()):
    """Line chart of both totals, with a vertical line at the chosen head."""
    # Algorithms selected on the page keep the color they have in its other charts.
    colors = algorithm_colors([*selected, *(n for n in EXPLORED if n not in selected)])
    names = list(EXPLORED)
    x = alt.X("Starting head:Q", title="Starting head (cylinder)",
              scale=alt.Scale(domain=[0, max(1, rows[-1]["Starting head"], head)], nice=False),
              axis=alt.Axis(format=",d", tickMinStep=1))
    base = alt.Chart(pd.DataFrame(rows)).encode(x=x)
    lines = base.transform_fold(names, as_=["Algorithm", "Total"]).mark_line(
        strokeWidth=2, point=len(rows) == 1
    ).encode(
        y=alt.Y("Total:Q", title="Total movement (cylinders)", scale=alt.Scale(zero=False),
                axis=alt.Axis(format=",d", tickMinStep=1)),
        color=alt.Color("Algorithm:N", legend=alt.Legend(orient="top", title=None, labelLimit=0),
                        scale=alt.Scale(domain=names, range=[colors[n] for n in names])),
        # Dashes keep both lines visible where the totals are equal.
        strokeDash=alt.StrokeDash("Algorithm:N", scale=alt.Scale(domain=names, range=[[1, 0], [8, 8]])),
    )
    hover = alt.selection_point(fields=["Starting head"], nearest=True, empty=False,
                                on="pointerover", clear="pointerout")
    values = base.mark_rule(color="#8593a8").encode(
        opacity=alt.when(hover).then(alt.value(1)).otherwise(alt.value(0)),
        tooltip=[alt.Tooltip(n, type="quantitative", format=",d") for n in ("Starting head", *names)],
    ).add_params(hover)
    marker = alt.Chart(pd.DataFrame([{"Starting head": head}])).mark_rule(
        color="#17263e", strokeWidth=2
    ).encode(x=x)
    return alt.layer(lines, marker, values).properties(
        height=340, description="Total movement of ODSA and Elnaas & Sullabi by starting head")
