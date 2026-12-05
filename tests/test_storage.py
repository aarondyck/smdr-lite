import csv
import os
import tempfile
import unittest

from smdr_lite.fields import FIELD_NAMES
from smdr_lite.storage import RecordWriter


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.reader(handle))


class RecordWriterTests(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._dir.name, "smdr.csv")

    def tearDown(self):
        self._dir.cleanup()

    def test_new_file_gets_the_full_header(self):
        with RecordWriter(self.path):
            pass
        self.assertEqual(read_rows(self.path), [list(FIELD_NAMES)])
        self.assertIn("External Targeted Number", FIELD_NAMES)

    def test_empty_existing_file_gets_a_header(self):
        open(self.path, "w").close()
        with RecordWriter(self.path):
            pass
        self.assertEqual(read_rows(self.path), [list(FIELD_NAMES)])

    def test_reopening_does_not_repeat_the_header(self):
        with RecordWriter(self.path) as writer:
            writer.write(["1"] * len(FIELD_NAMES))
        with RecordWriter(self.path) as writer:
            writer.write(["2"] * len(FIELD_NAMES))
        rows = read_rows(self.path)
        self.assertEqual(rows[0], list(FIELD_NAMES))
        self.assertEqual(len(rows), 3)

    def test_each_record_is_on_disk_before_close(self):
        writer = RecordWriter(self.path)
        try:
            writer.write(["only", "record"])
            self.assertEqual(read_rows(self.path)[-1], ["only", "record"])
        finally:
            writer.close()


if __name__ == "__main__":
    unittest.main()
