from itertools import pairwise

from .algorithms import fcfs, ifcfs


def total_movement(head_path):
    """Return the total distance in cylinders along the head path."""
    return sum(abs(current - previous) for previous, current in pairwise(head_path))


def compare_fcfs_ifcfs(requests, start_head, *, max_track):
    """Run both schedulers on the same queue and return their results by name."""
    if max_track < 0:
        raise ValueError("The maximum cylinder must be zero or greater.")
    if not 0 <= start_head <= max_track:
        raise ValueError(f"The starting cylinder must be between 0 and {max_track}.")

    requests = list(requests)
    for cylinder in requests:
        if not 0 <= cylinder <= max_track:
            raise ValueError(f"Request {cylinder} is outside the range 0 to {max_track}.")

    return {
        "FCFS": fcfs.schedule(requests, start_head, max_track=max_track, direction="up"),
        "IFCFS": ifcfs.schedule(requests, start_head, max_track=max_track, direction="up"),
    }
