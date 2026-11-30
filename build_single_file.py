"""Build the single-file edition of the application.

The modular package is the primary deliverable; this script flattens it into
one importable, runnable ``.py`` file so the same program can be handed in or
copied to another machine as a single artifact.

Usage::

    python build_single_file.py            # writes dist/bike_app_single.py
"""

from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.join(ROOT, "bike_demand")
OUTPUT = os.path.join(ROOT, "dist", "bike_app_single.py")

MODULES = ("i18n", "loader", "analyzer", "charts", "report", "gui")

STRIP_PATTERNS = (
    re.compile(r"^\s*from __future__ import annotations\s*$"),
    re.compile(r"^\s*from \.[A-Za-z_][\w.]* import .*$"),
    re.compile(r"^\s*from \. import .*$"),
    re.compile(r"^\s*from bike_demand[\w.]* import .*$"),
)

HEADER = '''"""Bike-sharing demand analysis system - single-file edition.

Generated from the ``bike_demand`` package by ``build_single_file.py``; edit the
package and rebuild rather than editing this file by hand.

Usage::

    python bike_app_single.py                # open the interface
    python bike_app_single.py day.csv        # open a dataset straight away

Requirements: Python 3.10+, tkinter (bundled with Python on Windows),
pandas and matplotlib (``pip install pandas matplotlib``).
"""
'''

MAIN_TEMPLATE = '''

def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    import argparse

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
'''


def flatten_module(name: str) -> str:
    path = os.path.join(PACKAGE, f"{name}.py")
    with open(path, "r", encoding="utf-8") as handle:
        lines = handle.read().splitlines()

    kept: list[str] = []
    for line in lines:
        if any(pattern.match(line) for pattern in STRIP_PATTERNS):
            if "from __future__" in line:
                continue
            # drop the intra-package import, keep a comment so readers see why
            kept.append(f"# (package import removed: {line.strip()})")
            continue
        kept.append(line)

    body = "\n".join(kept).strip("\n")
    banner = f"# {'=' * 76}\n# module: {name}\n# {'=' * 76}\n"
    return banner + body


def build() -> str:
    parts = [HEADER, "from __future__ import annotations\n"]
    for name in MODULES:
        parts.append(flatten_module(name))
    parts.append(MAIN_TEMPLATE)

    source = "\n\n".join(parts)
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as handle:
        handle.write(source)
    return OUTPUT


if __name__ == "__main__":
    target = build()
    size = os.path.getsize(target)
    print(f"written: {target} ({size:,} bytes)")
