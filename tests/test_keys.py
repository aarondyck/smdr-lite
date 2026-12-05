import io
import unittest

from smdr_lite.keys import KeyPoller


class KeyPollerTests(unittest.TestCase):
    def test_non_terminal_input_never_reports_quit(self):
        # Services and redirected input have no keyboard to read.
        with KeyPoller(stream=io.StringIO("q")) as keys:
            self.assertFalse(keys.quit_requested())


class ArgumentTests(unittest.TestCase):
    def test_defaults(self):
        from smdr_lite.cli import parse_args

        args = parse_args([])
        self.assertEqual(args.port, 5000)
        self.assertEqual(args.filename, "smdr.csv")


if __name__ == "__main__":
    unittest.main()
