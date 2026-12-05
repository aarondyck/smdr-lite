"""Writes parsed records to a CSV file."""

from __future__ import annotations

import csv
import os
from typing import Iterable

from .fields import FIELD_NAMES


class RecordWriter:
    """Appends records to a CSV file, writing the header when the file is new.

    Each record is flushed as soon as it is written, so a crash or a killed
    process loses at most the record that was being written.
    """

    def __init__(self, path: str) -> None:
        is_new = not os.path.exists(path) or os.path.getsize(path) == 0
        self._file = open(path, "a", newline="", encoding="utf-8")
        self._csv = csv.writer(self._file)
        if is_new:
            self._csv.writerow(FIELD_NAMES)
        self._file.flush()

    def write(self, row: Iterable[str]) -> None:
        self._csv.writerow(row)
        self._file.flush()

    def close(self) -> None:
        self._file.close()

    def __enter__(self) -> "RecordWriter":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()
