import unittest

from disk_scheduling.compare import improvement, movement_steps, total_movement
from disk_scheduling.runner import run

NAMES = ("FCFS", "SSTF", "SCAN", "C-SCAN")


class SchedulingTests(unittest.TestCase):
    def test_published_averages(self):
        # Bhoi et al. (2012), section 3.3. Directions from Figs 5–6, 13–14, 21–22.
        cases = [
            ([25, 10, 151, 170, 62, 46, 74, 111], 45, "up", [48, 35.625, 38.125, 42.5]),
            ([16, 75, 24, 21, 30, 80, 116, 63], 66, "down", [38.875, 19.5, 22.75, 43.875]),
            ([25, 33, 54, 64, 40, 90, 110, 160], 125, "down", [35.375, 29.375, 35.625, 40.625]),
        ]
        for queue, head, direction, expected in cases:
            for name, average in zip(NAMES, expected):
                with self.subTest(name=name, head=head):
                    result = run(name, queue, head, max_track=180, direction=direction)
                    self.assertEqual(result.average, average)
                    self.assertEqual(result.total, average * 8)

    def test_queue_integrity(self):
        for name in NAMES:
            for direction in ("up", "down"):
                for queue in ([], [5], [2], [5, 5, 0, 10, 0, 10, 5], [7, 2, 3, 7]):
                    original = queue.copy()
                    result = run(name, queue, 5, max_track=10, direction=direction)
                    self.assertEqual(queue, original)
                    self.assertCountEqual(result.service_order, original)
                    self.assertEqual(result.head_path[0], 5)
                    steps = list(movement_steps(result, 10, direction))
                    services = [s["To"] for s in steps if "Service" in s["Event"]]
                    self.assertEqual(services, result.service_order)
                    if not queue:
                        self.assertEqual((result.head_path, result.average), ([5], 0))

    def test_manual_paths(self):
        cases = [
            ("FCFS", [2, 9, 5], "up", [5, 2, 9, 5]),
            ("SSTF", [7, 3, 8], "down", [5, 7, 8, 3]),
            ("SSTF", [3, 7, 8], "up", [5, 3, 7, 8]),
            ("SCAN", [2, 7, 3], "up", [5, 7, 10, 3, 2]),
            ("SCAN", [7, 2, 8], "down", [5, 2, 0, 7, 8]),
            ("C-SCAN", [2, 7, 3], "up", [5, 7, 10, 0, 2, 3]),
            ("C-SCAN", [7, 2, 8], "down", [5, 2, 0, 10, 8, 7]),
            ("C-SCAN", [10, 0, 0], "up", [5, 10, 0, 0]),
            ("C-SCAN", [2], "up", [5, 10, 0, 2]),
            ("SCAN", [7, 8], "up", [5, 7, 8]),
            ("C-SCAN", [2, 3], "down", [5, 3, 2]),
        ]
        for name, queue, direction, path in cases:
            result = run(name, queue, 5, max_track=10, direction=direction)
            self.assertEqual(result.head_path, path)
        result = run("C-SCAN", [0], 10, max_track=10, direction="up")
        self.assertEqual(list(movement_steps(result, 10, "up"))[0]["Event"], "Wrap + Service")

    def test_metrics(self):
        self.assertEqual(total_movement([5, 7, 10, 0, 2, 3]), 18)
        self.assertEqual(improvement(100, 75), 25)
        self.assertEqual(improvement(100, 120), -20)
        self.assertIsNone(improvement(0, 0))

    def test_validation(self):
        for queue, head, maximum, direction in [
            ([-1], 5, 10, "up"), ([11], 5, 10, "down"), ([2.5], 5, 10, "up"),
            ([], 11, 10, "up"), ([], 0, -1, "up"), ([], 0, 10, "left"),
        ]:
            with self.assertRaises(ValueError):
                run("SCAN", queue, head, max_track=maximum, direction=direction)
