#!/usr/bin/env python3
"""Entry program for make.fun's news-image-20261206 bounty.

The repository holds the finished front page in entry.png, beside this
file. The program copies it, byte for byte, to the output location the
grader names, so two runs always write the same bytes. It uses only the
Python standard library and no network.

Output location: $MAKEFUN_OUTPUT_DIR/entry.png when that environment
variable is set, otherwise /output/entry.png.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576  # the gate's cap: at most 1 MiB
MAX_SIDE = 1024  # the gate's cap: at most 1024 pixels on a side
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def output_dir() -> Path:
    """Return the directory the grader wants the image written to."""
    named = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(named) if named else Path("/output")


def load_image() -> bytes:
    """Read the repository's entry.png and check it against the gate."""
    source = Path(__file__).resolve().parent / "entry.png"
    data = source.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, over the 1024 pixel cap")
    return data


def main() -> int:
    try:
        data = load_image()
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    target.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {target} ({len(data)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
