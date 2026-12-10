from itertools import cycle

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator


def plot_paths(paths):
    """Plot each algorithm's head position at the start and after each step."""
    figure = Figure(figsize=(8, 3.6), layout="constrained", facecolor="white")
    axis = figure.subplots()
    styles = cycle((
        ("#3054c6", "-", "o"),
        ("#a44919", "--", "D"),
        ("#087366", "-.", "s"),
    ))

    for (name, head_path), (color, linestyle, marker) in zip(paths.items(), styles):
        axis.plot(
            range(len(head_path)), head_path, label=name, color=color,
            linestyle=linestyle, marker=marker, linewidth=2, markersize=5,
        )

    axis.set_xlabel("Movement step")
    axis.set_ylabel("Cylinder")
    axis.xaxis.set_major_locator(MaxNLocator(integer=True))
    axis.yaxis.set_major_locator(MaxNLocator(integer=True))
    axis.grid(axis="y", color="#dce3ee")
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(loc="upper right", frameon=False)
    return figure
