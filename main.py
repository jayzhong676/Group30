"""Entry point: ``python main.py [dataset.csv]``."""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bike_demand.gui import run  # noqa: E402  (path set up above)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bike-sharing demand analysis system (tkinter GUI).",
    )
    parser.add_argument(
        "csv",
        nargs="?",
        help="optional CSV file to open on start-up (day.csv or hour.csv)",
    )
    args = parser.parse_args(argv)
    run(args.csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
