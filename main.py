"""news-image-20261127 entry point.

Ships the finished front-page image (``entry.png``) that sits next to
this file into the grader output directory. The image is drawn by
``draw.py`` and approved as-is, so this entry point does a plain byte
copy: no re-rendering, no network, and every run produces identical
bytes.

The output directory comes from the ``MAKEFUN_OUTPUT_DIR`` environment
variable and falls back to ``/output`` when it is unset.
"""

import os
import shutil
from pathlib import Path

SOURCE_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"
# First eight bytes of every PNG file; checked before copying so a
# damaged or swapped source fails loudly instead of shipping quietly.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def check_png_header(path: Path) -> None:
    """Raise if ``path`` is missing or does not start with a PNG header."""
    if not path.is_file():
        raise FileNotFoundError(f"source image not found: {path}")
    with path.open("rb") as handle:
        header = handle.read(len(PNG_MAGIC))
    if header != PNG_MAGIC:
        raise ValueError(f"source image is not a PNG file: {path}")


def locate_source() -> Path:
    """Return the path of the image shipped beside this script."""
    here = Path(__file__).resolve().parent
    return here / SOURCE_NAME


def locate_destination_dir() -> Path:
    """Return the output directory, honouring the environment first."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    return Path(chosen)


def main() -> None:
    source = locate_source()
    check_png_header(source)
    target_dir = locate_destination_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    destination = target_dir / SOURCE_NAME
    shutil.copyfile(source, destination)
    if destination.stat().st_size != source.stat().st_size:
        raise IOError(f"copy incomplete: {destination}")


if __name__ == "__main__":
    main()
