def schedule(requests, start_head, *, max_track, direction):
    """Serve requests in arrival order and return the service order and head path."""
    service_order = list(requests)
    return service_order, [start_head, *service_order]
