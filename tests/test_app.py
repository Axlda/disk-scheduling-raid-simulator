import unittest

from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_pages(self):
        app = AppTest.from_file("../app.py", default_timeout=90).run()
        app.button[0].click().run()
        self.assertEqual(app.metric[0].value, "160")
        app.text_input[0].input("2, bad").run()
        app.button[0].click().run()
        self.assertTrue(app.error)
        app.button[2].click().run()
        app.selectbox[0].select("ODSA").run()
        app.button[0].click().run()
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
