import unittest

from disk_scheduling.compare import movement_steps
from disk_scheduling.runner import run
from disk_scheduling.workloads import WORKLOADS

ES = "Elnaas & Sullabi (2024)"
PROPOSED = ("IFCFS", "ODSA", ES)


class ProposedSchedulerTests(unittest.TestCase):
    def test_odsa_published_averages(self):
        # Bhoi et al. (2012), Tables 1-3. Case 2 is a tie, so both directions match.
        cases = [
            ([25, 10, 151, 170, 62, 46, 74, 111], 45, 24.375),
            ([16, 75, 24, 21, 30, 80, 116, 63], 66, 18.75),
            ([25, 33, 54, 64, 40, 90, 110, 160], 125, 21.25),
        ]
        for queue, head, average in cases:
            for direction in ("up", "down"):
                with self.subTest(head=head, direction=direction):
                    result = run("ODSA", queue, head, max_track=180, direction=direction)
                    self.assertEqual(result.average, average)
                    self.assertEqual(result.total, average * 8)

    def test_elnaas_sullabi_published_totals(self):
        # Elnaas & Sullabi (2024), Tables 1-3. Sample I is printed as 177,
        # but the paper's own method gives 53 -> 14 -> 183 = 39 + 169 = 208.
        cases = [
            ([89, 183, 37, 122, 14, 124, 65, 67], 53, 199, 208),
            ([100, 180, 40, 120, 20, 130, 60, 70], 59, 200, 199),
            ([354, 703, 477, 882, 692, 510, 783, 987, 648, 641,
              390, 120, 656, 72, 320, 601, 236, 580, 302, 383], 354, 1024, 1197),
        ]
        for queue, head, maximum, total in cases:
            with self.subTest(head=head):
                result = run(ES, queue, head, max_track=maximum, direction="up")
                self.assertEqual(result.total, total)

    def test_workload_expected_totals(self):
        for workload, data in WORKLOADS.items():
            for name, total in data["expected"].items():
                with self.subTest(workload=workload, name=name):
                    result = run(name, data["requests"], data["start_head"],
                                 max_track=data["max_track"], direction=data["direction"])
                    self.assertEqual(result.total, total)

    def test_manual_paths(self):
        cases = [
            ("IFCFS", [2, 9, 5], "up", [5, 5, 2, 9]),
            ("IFCFS", [8, 3, 6, 1], "up", [5, 6, 8, 3, 1]),
            ("IFCFS", [1, 4, 4, 9], "down", [5, 4, 4, 1, 9]),
            # ODSA goes to the closer end request without serving on the way.
            ("ODSA", [2, 9, 7], "up", [5, 2, 7, 9]),
            ("ODSA", [1, 4, 6, 7], "up", [5, 7, 6, 4, 1]),
            ("ODSA", [2, 8], "up", [5, 8, 2]),
            ("ODSA", [2, 8], "down", [5, 2, 8]),
            # E&S compares A = P1 - LT with B = HT - P2.
            (ES, [2, 9, 7], "up", [5, 2, 7, 9]),
            (ES, [1, 4, 6, 7], "down", [5, 6, 7, 4, 1]),
            (ES, [2, 8], "up", [5, 8, 2]),
            (ES, [2, 8], "down", [5, 2, 8]),
            (ES, [5, 9, 1], "up", [5, 5, 9, 1]),
        ]
        for name, queue, direction, path in cases:
            with self.subTest(name=name, queue=queue, direction=direction):
                result = run(name, queue, 5, max_track=10, direction=direction)
                self.assertEqual(result.head_path, path)

    def test_queue_integrity(self):
        for name in PROPOSED:
            for direction in ("up", "down"):
                for queue in ([], [5], [2], [5, 5, 0, 10, 0, 10, 5], [7, 2, 3, 7]):
                    with self.subTest(name=name, direction=direction, queue=queue):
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


if __name__ == "__main__":
    unittest.main()
