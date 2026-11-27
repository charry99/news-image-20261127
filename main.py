#!/usr/bin/env python3
"""The World Today — Friday 27 November 2026 (entry program).

The broadsheet front page for this entry was rendered ahead of time
with Pillow and ships in the repository as ``entry.png``. This program
simply delivers that image: it copies the repository-held ``entry.png``
to the grader's output directory, byte for byte.

Standard library only — no third-party imports — so it runs in any
bare Python 3.13 image. No network, no randomness, no timestamps:
two runs write byte-identical output.

Paths:
  * source image: ``entry.png`` beside this file. The directory is
    taken from ``$MAKEFUN_BOT_DIR`` when set (the grader sets it to
    the repo location), otherwise the directory containing this
    file, otherwise ``/bot``.
  * output: ``$MAKEFUN_OUTPUT_DIR`` when set (the grader sets it to
    the writable output dir), otherwise ``/output``. The directory
    is created if it does not exist.
"""

import os
import sys

IMAGE_NAME = "entry.png"


def source_path():
    """Locate the repository-held entry image."""
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        return os.path.join(bot_dir, IMAGE_NAME)
    here = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(here, IMAGE_NAME)
    if os.path.exists(candidate):
        return candidate
    return os.path.join("/bot", IMAGE_NAME)


def main():
    src = source_path()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, IMAGE_NAME)

    with open(src, "rb") as fh:
        data = fh.read()
    with open(dst, "wb") as fh:
        fh.write(data)

    return 0


if __name__ == "__main__":
    sys.exit(main())
