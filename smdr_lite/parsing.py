"""Turn the raw TCP byte stream into SMDR records."""

from __future__ import annotations

import csv


class LineBuffer:
    """Collects bytes from a TCP stream and returns the complete lines.

    IP Office ends each record with a line break. A record can arrive split
    across several reads, so bytes are kept until their line break arrives.
    """

    def __init__(self) -> None:
        self._pending = b""

    def feed(self, data: bytes) -> list[str]:
        """Add received bytes and return the lines that are now complete."""
        self._pending += data
        *complete, self._pending = self._pending.split(b"\n")
        return [line for line in map(_decode, complete) if line]

    def finish(self) -> list[str]:
        """Return the unterminated record left at the end of a stream, if any."""
        line = _decode(self._pending)
        self._pending = b""
        return [line] if line else []


def parse_record(line: str) -> list[str] | None:
    """Split one SMDR line into fields. Return None if it is not valid CSV."""
    try:
        return next(csv.reader([line], strict=True))
    except (csv.Error, StopIteration):
        return None


def _decode(raw: bytes) -> str:
    return raw.decode("utf-8", errors="replace").strip()
