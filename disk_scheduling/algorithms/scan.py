def schedule(requests, start_head, *, max_track, direction):
    """Sweep to the physical edge before reversing for remaining requests."""
    return sweep(requests, start_head, max_track, direction, circular=False)


def sweep(requests, start_head, max_track, direction, *, circular):
    down = direction == "down"
    edge, opposite = (0, max_track) if down else (max_track, 0)
    first, remaining = [], []
    for track in requests:
        ahead = track <= start_head if down else track >= start_head
        if ahead:
            first.append(track)
        else:
            remaining.append(track)

    first.sort(reverse=down)
    remaining.sort(reverse=down if circular else not down)
    path = [start_head, *first]
    if remaining:
        if path[-1] != edge:
            path.append(edge)
        # A request at the wrap destination already represents that landing.
        if circular and remaining[0] != opposite:
            path.append(opposite)
        path.extend(remaining)
    return first + remaining, path
