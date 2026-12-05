import csv
import io
import unittest

from smdr_lite.fields import FIELD_NAMES
from smdr_lite.parsing import LineBuffer, parse_record

# One complete record: 37 fields, one of them containing a quoted comma.
SAMPLE_FIELDS = [f"value {n}" for n in range(1, len(FIELD_NAMES) + 1)]
SAMPLE_FIELDS[12] = "Smith, Jo"


def make_line(fields):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="").writerow(fields)
    return buffer.getvalue()


class LineBufferTests(unittest.TestCase):
    def test_record_split_across_reads_is_joined(self):
        buffer = LineBuffer()
        self.assertEqual(buffer.feed(b"a,b"), [])
        self.assertEqual(buffer.feed(b"c\r\nd"), ["a,bc"])
        self.assertEqual(buffer.finish(), ["d"])

    def test_blank_lines_are_ignored(self):
        buffer = LineBuffer()
        self.assertEqual(buffer.feed(b"\r\n\r\nx\n"), ["x"])

    def test_finish_returns_nothing_when_no_partial_record(self):
        buffer = LineBuffer()
        buffer.feed(b"x\n")
        self.assertEqual(buffer.finish(), [])

    def test_invalid_utf8_is_replaced_not_fatal(self):
        buffer = LineBuffer()
        self.assertEqual(buffer.feed(b"\xff,x\n"), ["�,x"])


class ParseRecordTests(unittest.TestCase):
    def test_quoted_comma_stays_in_one_field(self):
        self.assertEqual(parse_record(make_line(SAMPLE_FIELDS)), SAMPLE_FIELDS)

    def test_field_count_matches_header(self):
        self.assertEqual(len(FIELD_NAMES), 37)
        self.assertEqual(len(parse_record(make_line(SAMPLE_FIELDS))), 37)

    def test_invalid_csv_returns_none(self):
        self.assertIsNone(parse_record('a,"b"c'))


if __name__ == "__main__":
    unittest.main()
