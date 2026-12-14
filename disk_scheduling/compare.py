from itertools import pairwise


def total_movement(head_path):
    """Return the total distance in cylinders along the head path."""
    return sum(abs(current - previous) for previous, current in pairwise(head_path))


def average_movement(total, request_count):
    return total / request_count if request_count else 0.0


def improvement(baseline, proposed):
    """Positive means less movement. A zero baseline has no defined ratio."""
    return (baseline - proposed) / baseline * 100 if baseline else None


def movement_steps(result, max_track, direction):
    pending = iter(result.service_order)
    target = next(pending, None)
    cumulative = 0
    wrap = (0, max_track) if direction == "down" else (max_track, 0)
    wrapped = False
    for step, (previous, current) in enumerate(pairwise(result.head_path), 1):
        events = []
        if (result.name == "C-SCAN" and not wrapped and previous != current
                and (previous, current) == wrap):
            events.append("Wrap")
            wrapped = True
        if current == target:
            events.append("Service")
            target = next(pending, None)
        elif not events:
            events.append("Boundary")
        distance = abs(current - previous)
        cumulative += distance
        yield {"Step": step, "Event": " + ".join(events), "From": previous,
               "To": current, "Distance": distance, "Cumulative": cumulative}
