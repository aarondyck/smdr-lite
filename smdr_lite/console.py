"""The status screen shown in the console window."""

from __future__ import annotations

import datetime
import os
import sys
import time
from typing import Callable, Optional, TextIO

TITLE = "SMDR Lite by Aaron Dyck"
REFRESH_SECONDS = 1.0
_RULE = "-" * 30


class Console:
    """Draws the status screen. Redraws are limited to one per REFRESH_SECONDS,
    so a busy feed does not make the screen flicker."""

    def __init__(
        self,
        port: int,
        filename: str,
        out: Optional[TextIO] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._port = port
        self._filename = filename
        self._out = out if out is not None else sys.stdout
        self._clock = clock
        self._record_count = 0
        self._last_received = "N/A"
        self._problem = ""
        self._dirty = True
        self._last_draw: Optional[float] = None

    def record_received(self) -> None:
        self._record_count += 1
        self._last_received = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._dirty = True

    def problem(self, text: str) -> None:
        """Show the most recent problem, such as a skipped line."""
        self._problem = text
        self._dirty = True

    def refresh(self, force: bool = False) -> None:
        """Redraw if the status changed and the last redraw is old enough."""
        if not force and not self._dirty:
            return
        now = self._clock()
        if not force and self._last_draw is not None and now - self._last_draw < REFRESH_SECONDS:
            return
        self._draw()
        self._last_draw = now
        self._dirty = False

    def _draw(self) -> None:
        if self._out.isatty():
            os.system("cls" if os.name == "nt" else "clear")
        lines = [
            TITLE,
            "Press 'Q' to quit",
            _RULE,
            f"Records Received: {self._record_count}",
            f"Listening Port: {self._port}",
            f"Output File: {self._filename}",
            f"Last Record Received: {self._last_received}",
        ]
        if self._problem:
            lines.append(f"Last problem: {self._problem}")
        lines += [_RULE, "Waiting for data..."]
        print("\n".join(lines), file=self._out, flush=True)
