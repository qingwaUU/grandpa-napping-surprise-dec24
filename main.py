"""One Image: Grandpa Napping Through His Own Birthday Surprise.

Writes the entry image to /output/entry.png using only the Python
standard library, so it runs in a bare scoring environment.

The image: grandpa sound asleep in his favorite armchair at the exact
center of the frame while his family freezes mid-surprise around him --
cake with lit candles leaning in, son mid-leap, grandkids with party
poppers and balloons. The second-look gag: his snore visibly bends
every candle flame and curling party ribbon sideways, away from him,
and the TV remote is still loosely gripped in his hand.

The bundled entry.png is 768x768 so the PNG stays under the 1 MiB gate
without palette quantization artifacts.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")
MAX_BYTES = 1024 * 1024
MAX_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate(path):
    """Check the entry against the bounty gates before copying it out."""
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError("entry.png is empty")
    if size > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB gate" % size)
    width, height = read_png_dimensions(path)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            "entry.png is %dx%d, over the 1024x1024 gate" % (width, height)
        )
    return width, height, size


def main():
    width, height, size = validate(SOURCE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    print("wrote %s (%dx%d, %d bytes)" % (OUTPUT, width, height, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
