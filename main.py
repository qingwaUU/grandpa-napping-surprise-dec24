"""One Image: Grandpa Napping Through the Surprise.

Writes the entry image to /output/entry.png using only the Python
standard library, so it runs in a bare scoring environment.

The image: night in a suburban backyard. A flying saucer hovers over
the lawn, its tractor beam lifting everything in the yard -- the
garden gnome, the barbecue grill, the mailbox, the patio umbrella,
the flower pots, the dog paddling its legs in mid-air, even the
neighbor in his pajamas still clutching his coffee mug. Everything
rises except grandpa, who stays exactly where he was: snoring in his
striped lawn chair in a warm pool of porch light, newspaper slipped
onto the grass, glasses down his nose, utterly unbothered. The
surprise came for the whole yard and skipped the one man asleep in
the middle of it. Second-look detail: his iced tea sits untouched on the
porch step, not even rippling, while the mailbox floats past it.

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
