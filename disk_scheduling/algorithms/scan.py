def schedule(requests, start_head, *, max_track, direction):
    """Return (service_order, head_path) for the given request queue.

    Requests are cylinder numbers from 0 to max_track, inclusive.
    Direction is "up" or "down" for algorithms that use it.
    Service order lists the requests served, including repeated requests.
    The head path starts at start_head and includes any unrequested
    cylinders visited, such as a disk boundary where SCAN changes direction.
    """
    raise NotImplementedError("This scheduler is not implemented yet.")
