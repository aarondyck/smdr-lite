"""Checks whether the user has pressed Q. Works on Windows and Linux."""

from __future__ import annotations

import os
import sys
from typing import Optional, TextIO

QUIT_KEYS = (b"q", b"Q")


class KeyPoller:
    """Reports a quit key without blocking.

    Windows reads the console keyboard with msvcrt. Linux puts the terminal in
    cbreak mode (one key at a time, no echo) and restores it on exit. When the
    input is not a terminal, for example when running as a service, no key is
    ever reported.
    """

    def __init__(self, stream: Optional[TextIO] = None) -> None:
        self._stream = stream if stream is not None else sys.stdin
        self._saved_tty_state = None

    def __enter__(self) -> "KeyPoller":
        if os.name != "nt" and self._stream.isatty():
            import termios
            import tty

            fd = self._stream.fileno()
            self._saved_tty_state = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        return self

    def __exit__(self, *exc_info: object) -> None:
        if self._saved_tty_state is not None:
            import termios

            termios.tcsetattr(self._stream.fileno(), termios.TCSADRAIN, self._saved_tty_state)
            self._saved_tty_state = None

    def quit_requested(self) -> bool:
        if not self._stream.isatty():
            return False
        if os.name == "nt":
            return _windows_quit_pressed()
        return self._posix_quit_pressed()

    def _posix_quit_pressed(self) -> bool:
        import select

        fd = self._stream.fileno()
        ready, _, _ = select.select([fd], [], [], 0)
        return bool(ready) and os.read(fd, 1) in QUIT_KEYS


def _windows_quit_pressed() -> bool:
    import msvcrt

    while msvcrt.kbhit():
        if msvcrt.getch() in QUIT_KEYS:
            return True
    return False
