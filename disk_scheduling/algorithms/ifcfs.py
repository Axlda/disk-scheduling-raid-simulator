def schedule(requests, start_head, *, max_track, direction):
    """Serve pending requests along each move to the oldest pending request.

    Return the service order and the head path, which begins at start_head.
    The input queue is preserved, including separate requests at one cylinder.
    """
    pending = list(requests)
    service_order = []
    current = start_head

    while pending:
        target = pending[0]
        lower, upper = sorted((current, target))
        on_path = []
        remaining = []

        for cylinder in pending:
            if lower <= cylinder <= upper:
                on_path.append(cylinder)
            else:
                remaining.append(cylinder)

        on_path.sort(reverse=target < current)
        service_order.extend(on_path)
        current = target
        pending = remaining

    return service_order, [start_head, *service_order]
