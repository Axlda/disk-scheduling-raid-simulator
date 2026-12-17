
def schedule(requests, start_head, *, max_track, direction):
    """Return (service_order, head_path) for the given request queue.

    Requests are cylinder numbers from 0 to max_track, inclusive.
    Direction is "up" or "down" for algorithms that use it.
    Service order lists the requests served, including repeated requests.
    The head path starts at start_head and includes any unrequested
    cylinders visited, such as a disk boundary where SCAN changes direction.
    """
    if direction not in ("up", "down"):
        raise ValueError('direction must be "up" or "down"')

    ordered = sorted(requests)
    if not ordered:
        return [], [start_head]

    at_head = [c for c in ordered if c == start_head]
    below = [c for c in ordered if c < start_head]
    above = [c for c in ordered if c > start_head]

    if below and above:
        lowest, p1 = below[0], below[-1]
        p2, highest = above[0], above[-1]
        a = p1 - lowest
        b = highest - p2
        if a < b:
            go_down_first = True
        elif b < a:
            go_down_first = False
        else:
            go_down_first = direction == "down"
    else:
        # Every request is on one side of the head (or at the head).
        go_down_first = bool(below)

    if go_down_first:
        # H -> P1 -> ... -> LT, then back up through the rest.
        rest = below[::-1] + above
    else:
        # H -> P2 -> ... -> HT, then back down through the rest.
        rest = above + below[::-1]

    service_order = at_head + rest
    return service_order, [start_head, *service_order]
