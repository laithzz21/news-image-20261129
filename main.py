#!/usr/bin/env python3
"""news-image-20261129 — make.fun bounty entry.

Reproduces the bundled front page, ``entry.png``: a one-page newspaper
summarising the world news of Sunday 29 November 2026, drawn with PIL
at authoring time from real headlines reported that day (AP / Reuters /
The New York Times / The Hindu / Motley Fool).

Lead story: Taiwan's opposition KMT sweeps the local elections while
voters back a return to nuclear power (62% yes). Also covered: two
more tankers hit mines in the Strait of Hormuz, Spain votes in a snap
general election, the Kunar school-blast toll rises to 10 dead and
110 wounded, two Italian technicians are killed in Kuwait, and an
In-brief section with Gaza, the Cloud One hack, New Zealand's
deadlocked election, and Friday's market close.

Runtime behaviour (standard library only — no PIL, no network):
  1. Read the bundled ``entry.png`` next to this script.
  2. Validate it: PNG magic, IHDR 1024x1024, bit depth 8, colour type
     RGB (2), file size at most 1 MiB, and a SHA-256 match against the
     hash recorded below.
  3. Copy it byte-identical to the output directory.

Output directory, in order of preference:
  $MAKEFUN_OUTPUT_DIR, then $MAKEFUN_OUTPUT, then a per-entry /tmp
  path. Nothing is ever written into the repository directory.
"""

import hashlib
import os
import shutil
import struct
import sys

# SHA-256 of the bundled entry.png (authored 29 Nov 2026).
EXPECTED_SHA256 = "79ec085b15f4f0082cb9ca2ab3163cb07d390a2bd9d24c450c48f60295f06363"

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_BIT_DEPTH = 8
EXPECTED_COLOUR_TYPE = 2  # RGB
MAX_BYTES = 1024 * 1024   # 1 MiB

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def output_dir():
    """Resolve the output directory from the environment, with fallback."""
    for var in ("MAKEFUN_OUTPUT_DIR", "MAKEFUN_OUTPUT"):
        value = os.environ.get(var)
        if value:
            return value
    return "/tmp/makefun-news-image-20261129/output"


def validate_png(data):
    """Validate the bundled image; exit non-zero on any mismatch."""
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    if data[:8] != PNG_MAGIC:
        fail("entry.png is not a PNG file (bad magic bytes)")
    if len(data) < 29:
        fail("entry.png is too short to contain an IHDR chunk")
    if data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk where expected")
    # IHDR layout: width (4 bytes), height (4), bit depth (1),
    # colour type (1) — all big-endian, starting at offset 16.
    width, height, bit_depth, colour_type = struct.unpack(">IIBB", data[16:26])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("entry.png is %dx%d, expected 1024x1024" % (width, height))
    if bit_depth != EXPECTED_BIT_DEPTH:
        fail("entry.png bit depth is %d, expected 8" % bit_depth)
    if colour_type != EXPECTED_COLOUR_TYPE:
        fail("entry.png colour type is %d, expected 2 (RGB)" % colour_type)
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail("entry.png SHA-256 mismatch: got %s" % digest)
    return digest


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        fail("bundled entry.png not found next to main.py")

    with open(source, "rb") as handle:
        data = handle.read()

    digest = validate_png(data)

    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    # Byte-identical copy of the validated bundled image.
    shutil.copyfile(source, destination)

    # Confirm the copy is byte-identical to the bundled image.
    with open(destination, "rb") as handle:
        copied = handle.read()
    if copied != data:
        fail("output copy differs from the bundled entry.png")

    print("wrote %s (%d bytes, sha256 %s)" % (destination, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
