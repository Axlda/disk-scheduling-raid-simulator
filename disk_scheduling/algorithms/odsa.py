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

    lowest, highest = ordered[0], ordered[-1]
    to_lowest = abs(start_head - lowest)
    to_highest = abs(start_head - highest)

    if to_lowest < to_highest:
        start_from_lowest = True
    elif to_lowest > to_highest:
        start_from_lowest = False
    else:
        start_from_lowest = direction == "down"

    service_order = ordered if start_from_lowest else ordered[::-1]
    return service_order, [start_head, *service_order]

