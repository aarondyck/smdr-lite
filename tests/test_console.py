import io
import unittest

from smdr_lite.console import TITLE, Console


class ConsoleTests(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.out = io.StringIO()
        self.console = Console(5000, "smdr.csv", out=self.out, clock=lambda: self.now)

    def test_forced_refresh_draws_the_status(self):
        self.console.refresh(force=True)
        text = self.out.getvalue()
        self.assertIn(TITLE, text)
        self.assertIn("Listening Port: 5000", text)
        self.assertIn("Records Received: 0", text)

    def test_redraws_are_limited_to_one_per_second(self):
        self.console.refresh(force=True)
        self.console.record_received()

        self.now = 0.2
        self.console.refresh()
        self.assertEqual(self.out.getvalue().count(TITLE), 1)

        self.now = 1.5
        self.console.refresh()
        self.assertEqual(self.out.getvalue().count(TITLE), 2)
        self.assertIn("Records Received: 1", self.out.getvalue())

    def test_no_redraw_when_nothing_changed(self):
        self.console.refresh(force=True)
        self.now = 10.0
        self.console.refresh()
        self.assertEqual(self.out.getvalue().count(TITLE), 1)

    def test_problem_is_shown(self):
        self.console.problem("skipped a line that is not valid CSV")
        self.console.refresh(force=True)
        self.assertIn("Last problem: skipped a line that is not valid CSV", self.out.getvalue())


if __name__ == "__main__":
    unittest.main()
