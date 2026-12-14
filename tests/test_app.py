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
        self.assertIn("Implementation pending", app.info[0].value)
        self.assertFalse(app.metric)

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

        app.switch_page("pages/raid_simulator.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.button), 5)
        self.assertTrue(all(button.disabled for button in app.button))
