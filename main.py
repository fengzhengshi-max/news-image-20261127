#!/usr/bin/env python3
"""Entry point for the news-image-20261127 competition.

Copies the front-page image this repository ships (entry.png, drawn by
draw.py) into the directory the grader reads, taken from the
MAKEFUN_OUTPUT_DIR environment variable and defaulting to "out".
"""

import os
import shutil
from pathlib import Path

IMAGE_NAME = "entry.png"


def resolve_target() -> Path:
    """Work out where the image has to land."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    folder = Path(raw.strip() or "out")
    if not folder.is_absolute():
        folder = Path.cwd() / folder
    return folder / IMAGE_NAME


def main() -> None:
    source = Path(__file__).resolve().parent / IMAGE_NAME
    if not source.is_file():
        raise SystemExit(f"missing image next to main.py: {source}")
    target = resolve_target()
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    print(f"wrote {target}")


if __name__ == "__main__":
    main()
