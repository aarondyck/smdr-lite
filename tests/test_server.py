import csv
import io
import os
import socket
import tempfile
import unittest

from smdr_lite.console import Console
from smdr_lite.fields import FIELD_NAMES
from smdr_lite.server import handle_connection
from smdr_lite.storage import RecordWriter


class FakeKeys:
    """Returns the scripted answers in order, then False (no quit) forever."""

    def __init__(self, answers=()):
        self._answers = list(answers)

    def quit_requested(self):
        return self._answers.pop(0) if self._answers else False


def record(value):
    return ",".join([value] * len(FIELD_NAMES))


class HandleConnectionTests(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._dir.name, "smdr.csv")
        self.console = Console(5000, self.path, out=io.StringIO(), clock=lambda: 0.0)
        self.sender, self.receiver = socket.socketpair()

    def tearDown(self):
        self.sender.close()
        self.receiver.close()
        self._dir.cleanup()

    def stored_rows(self):
        with open(self.path, newline="", encoding="utf-8") as handle:
            return list(csv.reader(handle))[1:]  # skip the header

    def test_records_are_stored_when_sender_closes(self):
        self.sender.sendall(f"{record('a')}\r\n{record('b')}\r\n".encode())
        self.sender.sendall(b"partial,record")  # no line break at the end
        self.sender.close()

        with RecordWriter(self.path) as writer:
            keep_running = handle_connection(self.receiver, writer, self.console, FakeKeys())

        self.assertTrue(keep_running)
        rows = self.stored_rows()
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], ["a"] * len(FIELD_NAMES))
        self.assertEqual(rows[2], ["partial", "record"])

    def test_quit_stores_the_unfinished_record_and_stops(self):
        self.sender.sendall(b"unfinished,line")  # sender stays connected
        with RecordWriter(self.path) as writer:
            keep_running = handle_connection(
                self.receiver, writer, self.console, FakeKeys([False, True])
            )

        self.assertFalse(keep_running)
        self.assertEqual(self.stored_rows(), [["unfinished", "line"]])

    def test_malformed_line_is_skipped_and_reported(self):
        self.sender.sendall(b'bad,"quote"x\r\n' + record("ok").encode() + b"\r\n")
        self.sender.close()

        with RecordWriter(self.path) as writer:
            handle_connection(self.receiver, writer, self.console, FakeKeys())

        self.assertEqual(len(self.stored_rows()), 1)
        self.assertIn("skipped", self.console._problem)


if __name__ == "__main__":
    unittest.main()
