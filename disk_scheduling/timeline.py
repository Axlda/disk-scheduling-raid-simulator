"""One movement budget for all tracks. Events at equal distances stay distinct."""
from bisect import bisect_right
from collections import Counter
from time import monotonic

from .playback import Playback, Trace, Transport


class DistanceTrack(Playback):
    """A read-only view of one trace at the shared cursor."""

    @property
    def duration(self):
        return max(1, self.event["Distance"]) / self.rate


class Comparison(Transport):
    def __init__(self, results, queue, maximum, direction):
        self.rate = max(10, maximum / 3)  # cylinders per display second at 1x
        self.speed = 1.0
        self.traces = {}
        self.events = {}
        points = set()
        for name, result in results.items():
            trace = Trace.build(result, queue, maximum, direction)
            self.traces[name] = trace
            occurrences = Counter()
            events = []
            for event in trace.steps:
                distance = event["Cumulative"]
                occurrences[distance] += 1
                events.append((distance, occurrences[distance]))
            self.events[name] = events
            points.update(events)
        self.points = [(0, 0), *sorted(points)]
        self.end_step = len(points)
        self.seek(0)

    @property
    def distance(self):
        return self.points[self.step][0] + self.elapsed * self.rate

    def tick(self, now=None):
        if not self.playing:
            return
        now = monotonic() if now is None else now
        budget = self.distance + (now - self.last_tick) * self.rate * self.speed
        self.last_tick = now
        # Automatic playback consumes all zero-distance services immediately.
        self.step = bisect_right(self.points, (budget, float("inf"))) - 1
        self.elapsed = (budget - self.points[self.step][0]) / self.rate
        if self.finished:
            self.seek(self.step)

    def at(self, name):
        cursor = self.points[self.step]
        completed = bisect_right(self.events[name], cursor)
        view = DistanceTrack(self.traces[name], step=completed, speed=self.speed)
        view.rate = self.rate
        if not view.finished:
            prior = self.events[name][completed - 1][0] if completed else 0
            view.elapsed = (self.distance - prior) / self.rate
            view.last_tick = self.last_tick
        return view
