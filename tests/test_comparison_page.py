import unittest

from streamlit.testing.v1 import AppTest

from disk_scheduling.head_explorer import (EXPLORED, MAX_POSITIONS, head_totals, plot_heads,
                                           totals_at, verdict)
from disk_scheduling.multi_workload import plot_workloads, workload_totals
from disk_scheduling.plots import COLORS
from disk_scheduling.runner import run
from disk_scheduling.workloads import WORKLOADS

ODSA, ES = EXPLORED
QUEUE = [80, 50, 30, 40, 5, 10]


class WorkloadChartTests(unittest.TestCase):
    def test_rows_follow_the_chosen_workloads(self):
        everything = workload_totals(["FCFS", ODSA])
        self.assertEqual([r["Workload"] for r in everything], list(WORKLOADS))
        first, second = list(WORKLOADS)[:2]
        self.assertEqual(workload_totals(["FCFS", ODSA], [second, first]), everything[:2])
        self.assertEqual(workload_totals(["FCFS"], []), [])

    def test_chart_values_colors_and_hover(self):
        names = [ODSA, "FCFS"]
        rows = workload_totals(names)
        chart = plot_workloads(rows, names)
        self.assertEqual(len(chart.data), len(rows) * 2)
        for bar in chart.data.to_dict("records"):
            row = next(r for r in rows if r["Workload"] == bar["Workload"])
            self.assertEqual(bar["Total"], row[bar["Algorithm"]])
        encoding = chart.to_dict()["encoding"]
        self.assertEqual(encoding["color"]["scale"], {"domain": names, "range": COLORS[:2]})
        self.assertEqual([t["field"] for t in encoding["tooltip"]],
                         ["Workload", "Algorithm", "Total"])


class HeadExplorerTests(unittest.TestCase):
    def test_every_head_matches_the_runner(self):
        for direction in ("up", "down"):
            rows = head_totals(QUEUE, 100, direction)
            self.assertEqual([r["Starting head"] for r in rows], list(range(101)))
            for row in rows:
                for name in EXPLORED:
                    result = run(name, QUEUE, row["Starting head"], max_track=100, direction=direction)
                    self.assertEqual(row[name], result.total)

    def test_verdict(self):
        self.assertIn(f"{ODSA} is shorter by 1 cylinder.", verdict({ODSA: 9, ES: 10}, 5))
        self.assertIn(f"{ES} is shorter by 20 cylinders.", verdict({ODSA: 30, ES: 10}, 5))
        self.assertIn("tie at 10 cylinders", verdict({ODSA: 10, ES: 10}, 5))

    def test_empty_queue_and_disk_sizes(self):
        self.assertEqual(totals_at([], 5, 10, "up"), {ODSA: 0, ES: 0})
        self.assertEqual(head_totals([0, 0], 0, "up"), [{"Starting head": 0, ODSA: 0, ES: 0}])
        plot_heads(head_totals([], 0, "up"), 0).to_dict()
        self.assertEqual(len(head_totals(QUEUE, MAX_POSITIONS - 1, "up")), MAX_POSITIONS)
        self.assertLessEqual(len(head_totals(QUEUE, 1_000_000, "up")), MAX_POSITIONS)

    def test_chart_marks_the_head_and_reuses_page_colors(self):
        rows = head_totals(QUEUE, 100, "up")
        lines, marker, hover = plot_heads(rows, 42, ["FCFS", ES]).layer
        self.assertEqual(marker.data.to_dict("records"), [{"Starting head": 42}])
        # ES is second on the page. ODSA is not selected, so it takes the next free color.
        self.assertEqual(lines.to_dict()["encoding"]["color"]["scale"]["range"], [COLORS[2], COLORS[1]])
        self.assertEqual([t["field"] for t in hover.to_dict()["encoding"]["tooltip"]],
                         ["Starting head", ODSA, ES])


class ComparisonPageTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file("../app.py", default_timeout=90).run()
        self.app.switch_page("pages/comparison.py").run()
        self.app.multiselect(key="comparison_names").set_value(["FCFS", "SSTF"]).run()
        self.finish()

    def finish(self):
        self.app.button(key="compare_finish").click().run()
        self.assertFalse(self.app.exception)

    def slider(self):
        return next(s for s in self.app.slider if s.label == "Starting head to explore")

    def test_workload_filter(self):
        picker = self.app.multiselect(key="workload_filter")
        self.assertEqual(picker.value, list(WORKLOADS))
        self.assertEqual(len(self.app.table[1].value), len(WORKLOADS))
        picker.set_value(list(WORKLOADS)[:2]).run()
        self.assertEqual(len(self.app.table[1].value), 2)
        self.app.multiselect(key="workload_filter").set_value([]).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(len(self.app.table), 1)
        self.assertIn("Select at least one workload to compare.", [i.value for i in self.app.info])
        self.assertTrue(self.slider())

    def test_slider_leaves_the_page_and_animation_alone(self):
        player = self.app.session_state["compare_player"]
        self.assertEqual((self.slider().value, self.slider().min, self.slider().max), (20, 0, 100))
        self.slider().set_value(70).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.number_input(key="start_head").value, 20)
        self.assertIs(self.app.session_state["compare_player"], player)
        self.assertTrue(player.finished)
        expected = totals_at(QUEUE, 70, 100, "up")
        self.assertEqual([m.value for m in self.app.metric], [str(t) for t in expected.values()])
        self.assertIn(verdict(expected, 70), [i.value for i in self.app.info])
        self.app.number_input(key="start_head").set_value(33).run()
        self.finish()
        self.assertEqual(self.slider().value, 33)

    def test_empty_queue_and_single_cylinder(self):
        self.app.text_input(key="queue").input("").run()
        self.finish()
        self.assertEqual([m.value for m in self.app.metric], ["0", "0"])
        self.app.number_input(key="start_head").set_value(0).run()
        self.app.number_input(key="max_track").set_value(0).run()
        self.finish()
        self.assertFalse(self.app.slider)
        self.assertEqual([m.value for m in self.app.metric], ["0", "0"])


if __name__ == "__main__":
    unittest.main()
