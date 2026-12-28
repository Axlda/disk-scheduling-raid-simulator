from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

COLORS = ["#3054c6", "#a44919", "#087366", "#833fa4", "#be395e", "#887100", "#256982"]


def algorithm_colors(names):
    """Color algorithms by their position in the selection, as the charts below do."""
    return dict(zip(names, COLORS))


def plot_paths(paths):
    """Plot each algorithm's head position at the start and after each step."""
    figure = Figure(figsize=(8, 4), layout="constrained", facecolor="white")
    axis = figure.subplots()
    for i, (name, path) in enumerate(paths.items()):
        axis.plot(range(len(path)), path, label=name, color=COLORS[i],
                  linestyle=["-", "--", "-.", ":"][i % 4], marker="oDs^vPX"[i],
                  linewidth=2, markersize=5)
    axis.scatter(0, next(iter(paths.values()))[0], label="Start", color="#17263e",
                 marker="*", s=130, zorder=4)
    axis.set_xlabel("Movement step")
    axis.set_ylabel("Cylinder")
    axis.xaxis.set_major_locator(MaxNLocator(integer=True))
    axis.yaxis.set_major_locator(MaxNLocator(integer=True))
    axis.grid(axis="y", color="#dce3ee")
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=4, frameon=False)
    return figure


def plot_totals(totals):
    figure = Figure(figsize=(8, 3), layout="constrained", facecolor="white")
    axis = figure.subplots()
    bars = axis.barh(list(totals), list(totals.values()), color=COLORS)
    axis.bar_label(bars, padding=4)
    axis.invert_yaxis()
    axis.set_xlim(0, max(1, max(totals.values())) * 1.2)
    axis.xaxis.set_major_locator(MaxNLocator(integer=True))
    axis.set_xlabel("Total head movement (cylinders)")
    axis.spines[["top", "right"]].set_visible(False)
    return figure
