from dataclasses import dataclass

from .algorithms import cscan, elnaas_sullabi, fcfs, ifcfs, odsa, scan, sstf
from .compare import average_movement, total_movement

ALGORITHMS = {
    "FCFS": fcfs.schedule,
    "SSTF": sstf.schedule,
    "SCAN": scan.schedule,
    "C-SCAN": cscan.schedule,
    "IFCFS": ifcfs.schedule,
    "Elnaas & Sullabi (2024)": elnaas_sullabi.schedule,
    "ODSA": odsa.schedule,
}


@dataclass
class Result:
    name: str
    service_order: list[int]
    head_path: list[int]
    total: int
    average: float


def run(name, requests, start_head, *, max_track, direction):
    """Return None for a pending scheduler. Reject invalid workloads first."""
    if name not in ALGORITHMS:
        raise ValueError("Choose a registered algorithm.")
    if direction not in ("up", "down"):
        raise ValueError("Direction must be up or down.")
    if type(max_track) is not int or max_track < 0:
        raise ValueError("Maximum cylinder must be a nonnegative integer.")
    if type(start_head) is not int or not 0 <= start_head <= max_track:
        raise ValueError(f"Starting cylinder must be an integer from 0 to {max_track}.")
    if not isinstance(requests, (list, tuple)):
        raise ValueError("Supply a list of cylinder numbers.")
    for track in requests:
        if type(track) is not int or not 0 <= track <= max_track:
            raise ValueError(f"Request {track} must be an integer from 0 to {max_track}.")

    try:
        order, path = ALGORITHMS[name](
            list(requests), start_head, max_track=max_track, direction=direction
        )
    except NotImplementedError:
        return None
    total = total_movement(path)
    return Result(name, order, path, total, average_movement(total, len(requests)))
