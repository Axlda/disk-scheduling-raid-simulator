"""Replay the runner's path. The clock affects display only, never scheduling."""
from collections import defaultdict, deque
from dataclasses import dataclass
from time import monotonic

from .compare import movement_steps
from .runner import Result


@dataclass
class Trace:
    result: Result
    queue: tuple[int, ...]
    maximum: int
    direction: str
    steps: list[dict]

    @classmethod
    def build(cls, result, queue, maximum, direction):
        # Schedulers identify cylinders. Assign equal-cylinder services to
        # individual requests in arrival order, including zero-length moves.
        pending = defaultdict(deque)
        for index, cylinder in enumerate(queue):
            pending[cylinder].append(index)
        steps = list(movement_steps(result, maximum, direction))
        for step in steps:
            service = "Service" in step["Event"]
            step["request"] = pending[step["To"]].popleft() if service else None
        return cls(result, tuple(queue), maximum, direction, steps)


class Transport:
    """Button actions shared by event playback and the distance clock."""

    @property
    def finished(self):
        return self.step == self.end_step

    @property
    def playing(self):
        return self.last_tick is not None

    @property
    def moving(self):
        return self.playing or self.elapsed > 0

    def play(self, now=None):
        if not self.finished and not self.playing:
            self.last_tick = monotonic() if now is None else now

    def pause(self, now=None):
        self.tick(now)
        self.last_tick = None

    def set_speed(self, speed, now=None):
        self.tick(now)
        self.speed = speed

    def seek(self, step):
        self.last_tick = None
        self.elapsed = 0.0
        self.step = max(0, min(step, self.end_step))

    def previous(self):
        self.seek(self.step if self.moving else self.step - 1)

    def advance(self):
        self.seek(self.step + 1)


@dataclass
class Playback(Transport):
    trace: Trace
    step: int = 0  # Number of completed path events
    elapsed: float = 0.0  # Display seconds within the next event, at 1x
    speed: float = 1.0
    last_tick: float | None = None

    @property
    def end_step(self):
        return len(self.trace.steps)

    @property
    def duration(self):
        # Keep even a stationary service visible. Scale travel to the disk.
        distance = self.trace.steps[self.step]["Distance"]
        return 0.6 + 2.4 * distance / max(1, self.trace.maximum)

    def tick(self, now=None):
        if not self.playing:
            return
        now = monotonic() if now is None else now
        self.elapsed += (now - self.last_tick) * self.speed
        self.last_tick = now
        if self.elapsed >= self.duration:
            self.elapsed -= self.duration
            self.step += 1
            if self.finished:
                self.seek(self.step)
            elif self.elapsed >= self.duration:
                # A delayed screen refresh must not skip an entire service.
                self.elapsed = 0.0

    @property
    def event(self):
        if self.moving:
            return self.trace.steps[self.step]
        if self.step:
            return self.trace.steps[self.step - 1]
        return None

    def frame(self):
        """Reconstruct from the prefix so rewind and jump have no side effects."""
        past = self.trace.steps[:self.step]
        done = {s["request"] for s in past if s["request"] is not None}
        active = self.event["request"] if self.moving else None
        statuses = ["Completed" if i in done else "Active" if i == active else "Pending"
                    for i in range(len(self.trace.queue))]
        start = self.trace.result.head_path[self.step]
        movement = past[-1]["Cumulative"] if past else 0
        offset = 0
        if self.moving:
            offset = round((self.event["To"] - start) * self.elapsed / self.duration)
        return start + offset, movement + abs(offset), statuses


DESCRIPTIONS = {
    "FCFS": "Serve requests in arrival order, even when the head passes another request.",
    "SSTF": "Choose the nearest pending cylinder. Arrival order breaks ties.",
    "SCAN": "Sweep in one direction. Reach the disk edge before reversing for waiting requests.",
    "C-SCAN": "Serve in one direction only. Count the full return trip to the opposite edge.",
    "IFCFS": "Travel toward the oldest pending request and serve requests along the way.",
    "Elnaas & Sullabi (2024)": "Serve the starting cylinder first, then visit the side with the smaller span of requests.",
    "ODSA": "Start at the nearer extreme request, then sweep the queue in sorted order.",
}


def explain(player):
    event = player.event
    if not event:
        return "Start playback or step through the path one event at a time."
    name = player.trace.result.name
    target = event["To"]
    if "Wrap" in event["Event"]:
        action = "Service on arrival." if event["request"] is not None else "No request is served."
        return f"C-SCAN wraps from {event['From']} to {target}, counting the full distance. {action}"
    if event["Event"] == "Boundary":
        action = "reverse direction" if name == "SCAN" else "wrap to the opposite edge"
        return f"Reach the boundary at {target} to {action}. No request is served here."
    reasons = {
        "FCFS": "first in the waiting queue",
        "SSTF": f"nearest to cylinder {event['From']} when selected",
        "SCAN": "next request on the SCAN sweep",
        "C-SCAN": "next request in the circular sweep",
        "IFCFS": "on the route to the oldest pending request",
        "ODSA": "nearer extreme (direction breaks ties)" if event["Step"] == 1 else "next in sorted sweep order",
        "Elnaas & Sullabi (2024)": "next in the order determined by the spans on each side",
    }
    prefix = f"R{event['request'] + 1:02} · Cylinder {target}"
    if event["Distance"] == 0:
        return f"{prefix} · The head is already here. This service adds no movement."
    return f"{prefix} · {reasons.get(name, 'next in the service order')}."
