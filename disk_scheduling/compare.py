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


def difference(baseline, total):
    change = improvement(baseline, total)
    if change is None:
        return "N/A (zero baseline)"
    if not change:
        return "0% (equal)"
    return f"{abs(change):.2f}% " + ("decrease" if change > 0 else "increase")


def interpretation(totals, baseline):
    base = totals[baseline]
    if len(totals) == 1:
        return f"{baseline} moved {base:,} cylinders. Run another algorithm to compare."
    best = min(totals.values())
    winners = [name for name, value in totals.items() if value == best]
    if len(totals) == 2 and len(winners) == 1:
        other = next(n for n in totals if n != baseline)
        return (f"On this queue, {other} moved {totals[other]:,} cylinders versus "
                f"{base:,} for {baseline} · {difference(base, totals[other])}.")
    label = "Tied for lowest movement" if len(winners) > 1 else "Lowest movement"
    return (f"{label} on this queue · {', '.join(winners)} · {best:,} cylinders · "
            f"{difference(base, best)} vs. {baseline} ({base:,} cylinders)")
