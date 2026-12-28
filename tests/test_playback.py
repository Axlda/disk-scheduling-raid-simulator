import unittest

from disk_scheduling.compare import total_movement
from disk_scheduling.playback import Playback, Trace, explain
from disk_scheduling.runner import ALGORITHMS, run
from disk_scheduling.university import Scenario, SIZES


def replay(name, queue, direction="up", head=5, maximum=10):
    result = run(name, queue, head, max_track=maximum, direction=direction)
    return Playback(Trace.build(result, queue, maximum, direction))


class PlaybackTests(unittest.TestCase):
    def test_all_paths_and_prefixes(self):
        for name in ALGORITHMS:
            for direction in ("up", "down"):
                for queue in ([], [5, 5], [7, 3, 7], [0, 5, 10, 10, 0], [1, 8, 6, 4]):
                    with self.subTest(name=name, direction=direction, queue=queue):
                        player = replay(name, queue, direction)
                        result = player.trace.result
                        services = []
                        for step, cylinder in enumerate(result.head_path):
                            player.seek(step)
                            position, movement, statuses = player.frame()
                            self.assertEqual(position, cylinder)
                            self.assertEqual(movement, total_movement(result.head_path[:step+1]))
                            if player.event and player.event["request"] is not None:
                                index = player.event["request"]
                                self.assertNotIn(index, services)
                                self.assertEqual(queue[index], cylinder)
                                services.append(index)
                            self.assertEqual(statuses.count("Completed"), len(services))
                        self.assertEqual([queue[i] for i in services], result.service_order)
                        self.assertEqual(movement, result.total)
                        self.assertEqual(len(services), len(queue))
                        self.assertEqual(result.average, movement / len(queue) if queue else 0)
                        self.assertTrue(player.finished)

    def test_wrap_and_boundary(self):
        player = replay("C-SCAN", [0, 0, 2])
        player.advance()
        self.assertEqual(player.frame(), (10, 5, ["Pending"] * 3))
        self.assertIn("boundary", explain(player))
        player.advance()
        self.assertEqual(player.frame(), (0, 15, ["Completed", "Pending", "Pending"]))
        self.assertIn("wraps", explain(player))
        player.advance()
        self.assertEqual(player.frame(), (0, 15, ["Completed", "Completed", "Pending"]))
        player.previous()
        self.assertEqual(player.frame()[2].count("Completed"), 1)
        player = replay("C-SCAN", [8], "down")
        player.seek(2)
        self.assertEqual(player.frame(), (10, 15, ["Pending"]))
        self.assertIn("No request", explain(player))

    def test_passed_requests(self):
        for name, expected in (("FCFS", ["Completed", "Pending"]),
                               ("IFCFS", ["Pending", "Completed"])):
            player = replay(name, [9, 7])
            player.advance()
            self.assertEqual(player.frame()[2], expected)

    def test_pause_resume_speed_and_rewind(self):
        player = replay("FCFS", [10, 2])
        player.play(0)
        player.play(0.1)
        player.set_speed(2, 0.4)
        self.assertAlmostEqual(player.elapsed, 0.4)
        player.pause(0.6)
        paused = player.frame()
        self.assertEqual(paused, (7, 2, ["Active", "Pending"]))
        player.tick(30)
        self.assertEqual(player.frame(), paused)
        player.play(40)
        player.tick(40.5)
        self.assertEqual(player.step, 1)
        player.previous()
        self.assertEqual(player.frame(), (10, 5, ["Completed", "Pending"]))
        player.play(41)
        player.tick(60)
        self.assertTrue(player.finished)
        self.assertFalse(player.playing)
        self.assertEqual(player.frame()[1], 13)
        player.seek(0)
        self.assertEqual(player.frame(), (5, 0, ["Pending", "Pending"]))

    def test_single_cylinder(self):
        player = replay("SCAN", [0, 0], head=0, maximum=0)
        player.play(0)
        player.tick(0.6)
        self.assertEqual(player.frame(), (0, 0, ["Completed", "Active"]))

    def test_slow_refresh_does_not_skip_services_at_high_speed(self):
        player = replay("FCFS", [5, 5, 5])
        player.set_speed(4)
        player.play(0)
        for expected in range(1, 4):
            player.tick(expected)
            self.assertEqual(player.frame()[2].count("Completed"), expected)
        self.assertTrue(player.finished)

    def test_university_requests(self):
        scenario = Scenario()
        for level, size in SIZES.items():
            scenario.generate(level, 53)
            original = scenario.queue
            self.assertEqual(len({r.id for r in scenario.requests}), size)
            self.assertEqual(tuple(r.cylinder for r in scenario.requests), original)
            self.assertTrue(all(0 <= n <= 199 for n in original))
            self.assertTrue(all(r.status == "Pending" for r in scenario.requests))
            for name in ALGORITHMS:
                player = replay(name, scenario.queue, head=53, maximum=199)
                player.seek(len(player.trace.steps))
                self.assertEqual(player.frame()[2], ["Completed"] * size)
                self.assertEqual(scenario.queue, original)
