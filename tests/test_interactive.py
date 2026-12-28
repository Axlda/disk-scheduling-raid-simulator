import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from disk_scheduling.compare import interpretation
from disk_scheduling.runner import run
from disk_scheduling.timeline import Comparison
from disk_scheduling.university import Scenario
from RAID.experiment import Experiment


def timeline(queue, names=("FCFS", "SSTF"), head=20, maximum=100):
    results = {name: run(name, queue, head, max_track=maximum, direction="up") for name in names}
    return Comparison(results, queue, maximum, "up")


class TimelineTests(unittest.TestCase):
    def test_shared_clock_and_early_finish(self):
        queue = [80, 50, 30, 40, 5, 10]
        clock = timeline(queue)
        clock.play(0)
        clock.pause(30 / clock.rate)
        self.assertEqual(clock.at("FCFS").frame()[:2], (50, 30))
        self.assertEqual(clock.at("SSTF").frame()[:2], (50, 30))
        self.assertEqual(clock.at("FCFS").frame()[2].count("Completed"), 0)
        self.assertEqual(clock.at("SSTF").frame()[2].count("Completed"), 3)
        clock.tick(40)
        self.assertAlmostEqual(clock.distance, 30)
        clock.play(40)
        clock.set_speed(2, 40)
        clock.tick(40 + (145 - 30) / (clock.rate * 2))
        self.assertTrue(clock.at("SSTF").finished)
        self.assertFalse(clock.at("FCFS").finished)
        self.assertEqual(clock.at("SSTF").frame()[1], 135)
        clock.tick(55)
        self.assertTrue(clock.finished)
        self.assertEqual(clock.at("FCFS").frame()[1], 160)
        self.assertEqual(queue, [80, 50, 30, 40, 5, 10])

    def test_boundaries_duplicates_and_rewind(self):
        clock = timeline([20, 20, 0, 0, 4], ("C-SCAN", "SCAN", "IFCFS"))
        clock.advance()
        self.assertEqual(clock.at("SCAN").frame()[2].count("Completed"), 1)
        clock.advance()
        self.assertEqual(clock.at("SCAN").frame()[2].count("Completed"), 2)
        clock.seek(clock.points.index((80, 1)))
        self.assertEqual(clock.at("C-SCAN").event["Event"], "Boundary")
        clock.advance()
        self.assertEqual(clock.at("C-SCAN").event["Event"], "Wrap + Service")
        clock.previous()
        self.assertEqual(clock.distance, 80)
        clock.seek(clock.end_step)
        for name, trace in clock.traces.items():
            self.assertEqual(clock.at(name).frame()[1], trace.result.total)
        clock.seek(0)
        self.assertEqual(clock.at("SCAN").frame(), (20, 0, ["Pending"] * 5))

    def test_ties_and_stationary_services(self):
        for queue in ([], [20, 20]):
            clock = timeline(queue)
            clock.play(0)
            clock.tick(0)
            self.assertTrue(clock.finished)
            self.assertEqual(clock.at("FCFS").frame()[2], ["Completed"] * len(queue))
        text = interpretation({"A": 0, "B": 0}, "A")
        self.assertIn("Tied", text)
        self.assertIn("zero baseline", text)
        self.assertIn("increase", interpretation({"A": 5, "B": 10}, "A"))


class ExperimentTests(unittest.TestCase):
    def test_observed_layout_and_capacity(self):
        for level, capacity in [("RAID 0", 12), ("RAID 1", 4), ("RAID 5", 8)]:
            lab = Experiment(level, 3, 4)
            self.assertEqual(lab.array.capacity, capacity)
            lab.write([0, 20, 30])
            lab.write([40])
            self.assertEqual(lab.raw, 12)
            replay = [d["blocks"].copy() for d in lab.before]
            for event in lab.events:
                replay[event["drive"]][event["slot"]] = event["value"]
            self.assertEqual(replay, [d["blocks"] for d in lab.status["drives"]])
            for disk, drive in enumerate(lab.status["drives"]):
                for slot, value in enumerate(drive["blocks"]):
                    label = lab.layout()[disk][slot]
                    if label.startswith("P"):
                        self.assertEqual(lab.status["parity_locations"][slot], disk)
                    elif value is not None:
                        self.assertEqual(lab.original[int(label[1:])-1], value)
            self.assertTrue(lab.read(0))
            with self.assertRaises(ValueError):
                lab.write([4] * capacity)

    def test_failure_read_and_verified_rebuild(self):
        for level in ("RAID 0", "RAID 1", "RAID 5"):
            lab = Experiment(level, 3, 4)
            lab.write([0, 20, 30])
            snapshot = lab.status
            lab.fail(0)
            self.assertEqual(lab.healthy, 2)
            if level == "RAID 0":
                self.assertFalse(lab.read(0))
                with self.assertRaises(RuntimeError):
                    lab.replace(0)
                continue
            self.assertTrue(lab.read(0))
            self.assertEqual(len(lab.sources), 1 if level == "RAID 1" else 2)
            lab.replace(0)
            self.assertEqual(lab.status["drives"][0]["blocks"], [None] * 4)
            lab.rebuild(0)
            self.assertEqual(lab.status, snapshot)
            self.assertEqual(lab.recovery, "Verified")
            self.assertTrue(all(e["sources"] for e in lab.events))

    def test_corrupt_rebuild_and_multiple_failures(self):
        lab = Experiment("RAID 1", 2, 4)
        lab.write([5])
        lab.fail(1)
        lab.replace(1)
        with patch.object(lab.array.drives[1], "write", return_value=None):
            with self.assertRaises(RuntimeError):
                lab.rebuild(1)
        self.assertEqual(lab.recovery, "Failed")
        lab = Experiment("RAID 5", 3, 4)
        lab.write([10, 40, 50])
        lab.fail(1)
        lab.fail(2)
        self.assertFalse(lab.read(0))
        with self.assertRaises(RuntimeError):
            lab.replace(1)
        with self.assertRaises(ValueError):
            Experiment("RAID 5", 2, 4)

    def test_history_and_regeneration(self):
        scenario = Scenario()
        scenario.generate("Low", 53)
        original = scenario.payload
        for level in ("RAID 0", "RAID 1", "RAID 5"):
            exp = scenario.storage(level)
            exp.write(scenario.payload)
            exp.fail(0)
            exp.read(0)
            self.assertEqual(exp.original, original)
            self.assertIs(exp, scenario.storage(level))
        self.assertEqual([r["Recovery"] for r in scenario.raid_results()],
                         ["Unavailable", "Not attempted", "Not attempted"])
        scenario.generate("High", 20)
        self.assertEqual(scenario.raid_results(), [])
        self.assertIsNone(scenario.experiment)


class JourneyTests(unittest.TestCase):
    def test_full_scenario(self):
        app = AppTest.from_file("../app.py", default_timeout=90).run()

        def click(label):
            next(b for b in app.button if b.label == label).click().run()
            self.assertFalse(app.exception)

        for label in ("Generate Requests", "Skip to full queue", "Continue to Disk Scheduling",
                      "Show Complete Results"):
            click(label)
        app.selectbox(key="campus_algorithm").select("SSTF").run()
        click("Show Complete Results")
        click("Continue to Disk Failure")
        for level in ("RAID 0", "RAID 5"):
            app.selectbox(key="campus_raid_level").select(level).run()
            click("Store Student Files")
            click("Simulate Disk Failure")
            click("Retrieve Assignment")
            if level == "RAID 0":
                click("Try Another RAID Level")
        click("Replace disk")
        click("Start rebuild")
        click("Continue to Final Report")
        app.run()
        scenario = app.session_state["university"]
        self.assertEqual(scenario.stage, 4)
        self.assertEqual(len(scenario.results), 2)
        rows = scenario.raid_results()
        self.assertEqual([r["Retrieval"] for r in rows], ["Unavailable", "Success"])
        self.assertEqual([r["Recovery"] for r in rows], ["Unavailable", "Verified"])
        self.assertEqual(len(app.get("download_button")), 1)
        click("Back")
        click("Continue to Final Report")
        self.assertEqual(len(scenario.raid_results()), 2)
        click("Restart Scenario")
        self.assertFalse(app.session_state["university"].raid_results())

    def test_custom_comparison_uses_a_copy_of_scenario(self):
        app = AppTest.from_file("../app.py", default_timeout=90).run()
        scenario = app.session_state["university"]
        scenario.generate("Low", 53)
        original = scenario.queue
        app.switch_page("pages/comparison.py").run()
        app.selectbox(key="workload").select("University scenario").run()
        app.multiselect(key="comparison_names").set_value(["FCFS", "C-SCAN"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["compare_player"].traces["FCFS"].queue, original)
        app.button(key="compare_next").click().run()
        self.assertEqual(app.session_state["compare_player"].step, 1)
        app.switch_page("pages/scenario.py").run()
        app.switch_page("pages/comparison.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["compare_player"].step, 1)
        app.text_input(key="queue").input("53, 53, 0, 0").run()
        self.assertEqual(app.session_state["compare_player"].step, 0)
        self.assertEqual(app.session_state["university"].queue, original)
        self.assertEqual(app.session_state["compare_player"].traces["C-SCAN"].queue, (53, 53, 0, 0))

    def test_raid5_custom_input_and_state_isolation(self):
        app = AppTest.from_file("../app.py", default_timeout=90).run()
        scenario = app.session_state["university"]
        scenario.generate("Low", 53)
        trial = scenario.storage("RAID 5")
        trial.write(scenario.payload)
        app.switch_page("pages/raid_simulator.py").run()
        app.text_input(key="raid5_data").input("0, 255, 7").run()
        for key in ("raid5_write", "raid5_simulate", "raid5_read", "raid5_replace", "raid5_rebuild"):
            app.button(key=key).click().run()
            self.assertFalse(app.exception)
        lab = app.session_state["raid5_experiment"]
        self.assertEqual(lab.original, [0, 255, 7])
        self.assertEqual(lab.recovery, "Verified")
        self.assertIsNone(trial.failed_index)
        self.assertEqual(trial.original, scenario.payload)
        app.run()
        self.assertEqual(lab.array.blocks_written, 3)
