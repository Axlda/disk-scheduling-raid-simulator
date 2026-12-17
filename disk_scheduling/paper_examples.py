from itertools import pairwise

from disk_scheduling.algorithms import elnaas_sullabi, odsa

EXAMPLES = [
    # (algorithm, example, scheduler, start_head, requests, max_track, paper_total)
    ("ODSA", "Case 1", odsa, 45, [25, 10, 151, 170, 62, 46, 74, 111], 180, 195),
    ("ODSA", "Case 2", odsa, 66, [16, 75, 24, 21, 30, 80, 116, 63], 180, 150),
    ("ODSA", "Case 3", odsa, 125, [25, 33, 54, 64, 40, 90, 110, 160], 180, 170),
    ("Elnaas & Sullabi", "Sample I", elnaas_sullabi, 53,
     [89, 183, 37, 122, 14, 124, 65, 67], 199, 177),
    ("Elnaas & Sullabi", "Sample II", elnaas_sullabi, 59,
     [100, 180, 40, 120, 20, 130, 60, 70], 200, 199),
    ("Elnaas & Sullabi", "Sample III", elnaas_sullabi, 354,
     [354, 703, 477, 882, 692, 510, 783, 987, 648, 641,
      390, 120, 656, 72, 320, 601, 236, 580, 302, 383], 1024, 1197),
]


def paper_rows():
    """Run each worked example from the papers and compare totals."""
    rows = []
    for name, example, scheduler, head, requests, max_track, paper in EXAMPLES:
        order, path = scheduler.schedule(requests, head, max_track=max_track,
                                         direction="up")
        ours = sum(abs(b - a) for a, b in pairwise(path))
        rows.append({"Algorithm": name, "Example": example, "Head": head,
                     "Service order": ", ".join(map(str, order)),
                     "Paper total": paper, "Our total": ours,
                     "Match": "Yes" if ours == paper else "No"})
    return rows
