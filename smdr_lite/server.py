"""Listens for IP Office connections and stores the records they send."""

from __future__ import annotations

import socket

from .console import Console
from .keys import KeyPoller
from .parsing import LineBuffer, parse_record
from .storage import RecordWriter

# How often blocking calls wake up to check for the quit key and redraw the screen.
POLL_SECONDS = 0.5
RECEIVE_SIZE = 4096


def open_listener(port: int, host: str = "") -> socket.socket:
    """Create a listening TCP socket. The empty host listens on all interfaces.

    Raises OSError if the port cannot be used.
    """
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        listener.bind((host, port))
        listener.listen(5)
    except OSError:
        listener.close()
        raise
    listener.settimeout(POLL_SECONDS)
    return listener


def serve(listener: socket.socket, writer: RecordWriter, console: Console, keys: KeyPoller) -> None:
    """Handle one connection at a time until the user presses Q."""
    console.refresh(force=True)
    while not keys.quit_requested():
        try:
            conn, _ = listener.accept()
        except socket.timeout:
            console.refresh()
            continue
        with conn:
            keep_running = handle_connection(conn, writer, console, keys)
        if not keep_running:
            return


def handle_connection(
    conn: socket.socket, writer: RecordWriter, console: Console, keys: KeyPoller
) -> bool:
    """Store every record sent on one connection.

    Returns True when the sender closes the connection, or False when the user
    presses Q. Any unfinished record is stored in both cases.
    """
    conn.settimeout(POLL_SECONDS)
    buffer = LineBuffer()
    while True:
        if keys.quit_requested():
            _store(buffer.finish(), writer, console)
            return False
        try:
            data = conn.recv(RECEIVE_SIZE)
        except socket.timeout:
            console.refresh()
            continue
        except OSError:
            data = b""  # The sender reset the connection; treat it as closed.
        if not data:
            _store(buffer.finish(), writer, console)
            return True
        _store(buffer.feed(data), writer, console)
        console.refresh()


def _store(lines: list[str], writer: RecordWriter, console: Console) -> None:
    for line in lines:
        row = parse_record(line)
        if row is None:
            console.problem("skipped a line that is not valid CSV")
            continue
        writer.write(row)
        console.record_received()
