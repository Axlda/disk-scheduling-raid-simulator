from .scan import sweep


def schedule(requests, start_head, *, max_track, direction):
    """Count the full edge-to-edge wrap and resume in the same direction."""
    return sweep(requests, start_head, max_track, direction, circular=True)
