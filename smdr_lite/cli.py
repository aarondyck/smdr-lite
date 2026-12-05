"""Command-line entry point."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from .console import Console
from .keys import KeyPoller
from .server import open_listener, serve
from .storage import RecordWriter

DEFAULT_PORT = 5000
DEFAULT_FILENAME = "smdr.csv"


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Collect SMDR records from an Avaya IP Office and save them to a CSV file."
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"The TCP port to listen on. (Default: {DEFAULT_PORT})",
    )
    parser.add_argument(
        "--filename",
        default=DEFAULT_FILENAME,
        help=f"The CSV file to append records to. (Default: {DEFAULT_FILENAME})",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    try:
        listener = open_listener(args.port)
    except OSError as error:
        print(f"Could not listen on port {args.port}: {error}", file=sys.stderr)
        print(
            "Check that another program is not using this port, "
            "and that this user is allowed to open it.",
            file=sys.stderr,
        )
        return 1

    try:
        with listener, RecordWriter(args.filename) as writer, KeyPoller() as keys:
            serve(listener, writer, Console(args.port, args.filename), keys)
    except KeyboardInterrupt:
        pass
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("Shutting down.")
    return 0
