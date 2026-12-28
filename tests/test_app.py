import unittest

from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_pages(self):
        app = AppTest.from_file("../app.py", default_timeout=90).run()
        self.assertEqual(app.title[0].value, "The Assignment Deadline")
        app.switch_page("pages/disk_simulator.py").run()
        app.button(key="disk_finish").click().run()
        self.assertEqual(app.metric[0].value, "160")
        app.text_input[0].input("2, bad").run()
        self.assertTrue(app.error)
        next(b for b in app.button if b.label == "Restore defaults").click().run()
        app.selectbox(key="disk_algorithm").select("ODSA").run()
        app.button(key="disk_finish").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.metric)

        app.switch_page("pages/comparison.py").run()
        for option in app.selectbox[0].options:
            app.selectbox[0].select(option).run()
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertTrue(app.table)
            self.assertEqual(len(app.get("download_button")), 1)

        app.selectbox[0].select("Custom").run()
        app.selectbox[2].select("Mishra (2012) · Case 1").run()
        self.assertEqual(app.number_input[0].value, 20)
        app.text_input[0].input("").run()
        app.button[0].click().run()
        self.assertIn("Tied", app.success[0].value)
        self.assertIn("zero baseline", app.success[0].value)

        # open the integrated raid simulator
        app.switch_page("pages/raid_simulator.py").run()

        self.assertFalse(app.exception)

        # verify that all four tabs exist
        self.assertEqual(len(app.tabs), 4)

        self.assertEqual(
            [tab.label for tab in app.tabs],
            [
                "RAID 0",
                "RAID 1",
                "RAID 5",
                "Performance & Reliability"
            ]
        )

        # test raid 0 data writing
        app.button(key="raid_0_write").click().run()

        self.assertFalse(app.exception)

        self.assertEqual(
            app.session_state["raid_0_array"].blocks_written,
            4
        )

        # test raid 0 disk failure
        app.button(key="raid_0_fail").click().run()

        self.assertFalse(
            app.session_state["raid_0_array"].status()["available"]
        )

        # test raid 1 data writing
        app.button(key="raid_1_write").click().run()

        self.assertFalse(app.exception)

        self.assertEqual(
            app.session_state["raid_1_array"].blocks_written,
            4
        )

        # test raid 1 disk failure
        app.button(key="raid_1_fail").click().run()

        self.assertEqual(
            app.session_state["raid_1_array"].status()["recovery_state"],
            "degraded"
        )

        # test raid 1 replacement and rebuilding
        app.button(key="raid_1_replace").click().run()
        app.button(key="raid_1_rebuild").click().run()

        self.assertFalse(app.exception)

        self.assertEqual(
            app.session_state["raid_1_array"].status()["recovery_state"],
            "healthy"
        )

        # test raid 5 failure simulation
        app.button(key="raid5_fail").click().run()

        self.assertFalse(app.exception)

        self.assertTrue(
            any(
                "Recovery successful" in message.value
                for message in app.success
            )
        )

        # test the reliability comparison
        app.checkbox(key="comparison_failure").check().run()

        self.assertFalse(app.exception)
        self.assertTrue(
            any(
                "RAID 0" in message.value
                for message in app.error
            )
        )

    def test_scenario(self):
        app = AppTest.from_file("../app.py", default_timeout=90).run()

        def click(label):
            next(b for b in app.button if b.label == label).click().run()
            self.assertFalse(app.exception)

        click("Generate Requests")
        original = app.session_state["university"].requests
        self.assertEqual(len(original), 12)
        click("Skip to full queue")
        click("Continue to Disk Scheduling")
        click("Next Step")
        self.assertEqual(app.session_state["campus_player"].frame()[2].count("Completed"), 1)
        click("Previous Step")
        self.assertEqual(app.session_state["campus_player"].frame()[1], 0)
        click("Show Complete Results")
        app.selectbox(key="campus_algorithm").select("SSTF").run()
        self.assertEqual(app.session_state["campus_player"].frame()[2].count("Pending"), 12)
        click("Show Complete Results")
        click("Continue to Disk Failure")
        self.assertEqual(app.session_state["university"].stage, 3)
        click("Back")
        app.switch_page("pages/disk_simulator.py").run()
        click("Next Step")
        app.switch_page("pages/scenario.py").run()
        self.assertFalse(app.exception)
        scenario = app.session_state["university"]
        self.assertEqual(scenario.requests, original)
        self.assertEqual(len(scenario.results), 2)
        self.assertEqual(scenario.selected.name, "SSTF")
        self.assertEqual(app.metric[2].value, "12")
        click("Reset Simulation")
        self.assertEqual(app.session_state["campus_player"].frame()[2].count("Pending"), 12)
        self.assertEqual(app.session_state["disk_player"].step, 1)
        click("Restart Scenario")
        self.assertEqual(app.session_state["university"].queue, ())
