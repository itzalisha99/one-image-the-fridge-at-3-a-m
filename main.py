"""One Image: The Fridge at 3 A.M. — entry program (Python 3.13, stdlib only).

The entry image is the file entry.png shipped beside this program. The
program copies it to the output directory as entry.png, byte for byte,
so two runs write identical bytes.

The image: the leftovers holding their secret midnight meeting around one
lit candle on the middle shelf, while the milk carton stands guard at the
door with a flashlight and the cake upstairs pretends its missing slice
never happened. No text anywhere in the image.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

SOURCE = HERE / "entry.png"
TARGET = OUT_DIR / "entry.png"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def check_png(path):
    """Fail loudly if the bundled image breaks the bounty gate.

    The gate needs a whole PNG, at most 1 MiB and at most 1024 by 1024
    pixels. Read the signature and the IHDR width/height straight from
    the file header, so a truncated or oversized image never ships.
    """
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"image too large: {len(data)} bytes > {MAX_BYTES}")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("image is not a PNG (bad signature)")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("image has no PNG IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"image too big: {width}x{height} > {MAX_SIDE}x{MAX_SIDE}")
    return width, height


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"bundled image missing: {SOURCE}")
    width, height = check_png(SOURCE)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    # Confirm the copy landed whole: same byte count as the bundled image.
    if TARGET.stat().st_size != SOURCE.stat().st_size:
        raise IOError(f"incomplete copy: {TARGET} != {SOURCE}")
    print(f"wrote {TARGET} ({width}x{height}, {TARGET.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
