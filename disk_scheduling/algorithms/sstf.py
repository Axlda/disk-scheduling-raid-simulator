def schedule(requests, start_head, *, max_track, direction):
    """Recompute the closest request after every move."""
    pending = list(requests)
    path = [start_head]
    while pending:
        # min returns the first match, so arrival order breaks distance ties.
        target = min(pending, key=lambda track: abs(track - path[-1]))
        pending.remove(target)
        path.append(target)
    return path[1:], path
