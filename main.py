#!/usr/bin/env python3
"""Validate and copy the bundled news-image entry.

This program checks the bundled ``entry.png`` that ships next to this
script, makes sure it is exactly the image this entry was built from,
and then copies it byte-for-byte into the output directory chosen by
the harness.

The entry image is a 1024x1024, 8-bit RGB PNG.  Every property that
matters is checked before anything is written: the PNG signature, the
IHDR dimensions and colour settings, the file size, and the full
SHA-256 digest of the file.  If any single check fails the program
reports the problem and exits non-zero without writing an output.

Output location, in order of preference:

1. ``$MAKEFUN_OUTPUT_DIR`` when it is set and non-empty.
2. ``$MAKEFUN_OUTPUT`` when it is set and non-empty.
3. A per-entry scratch directory under ``/tmp``.

Nothing is ever written into the repository directory itself; the
repository stays exactly as it was checked in.

Usage:
    python3 main.py [--output-dir DIR] [--source FILE] [--quiet]

Exit status:
    0   the image validated and was copied successfully.
    2   a command-line argument was invalid.
    1   validation or copying failed.
"""

import argparse
import hashlib
import os
import shutil
import struct
import sys

# Properties the bundled image must have.  These are the facts about
# the image this entry was built from; changing the image means
# changing these constants, and changing them without changing the
# image would be caught by the digest check below.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_BIT_DEPTH = 8
EXPECTED_COLOUR_TYPE = 2  # Truecolour (RGB), no alpha channel.
EXPECTED_SHA256 = (
    "79ec085b15f4f0082cb9ca2ab3163cb07d390a2bd9d24c450c48f60295f06363"
)
EXPECTED_SIZE = 138634
MAX_SIZE = 1024 * 1024  # 1 MiB ceiling for the bundled image.
SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/tmp/makefun-news-image-20261129-r2/output"

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class ValidationError(Exception):
    """Raised when the bundled image fails one of its checks."""


def here() -> str:
    """Return the directory this script lives in."""
    return os.path.dirname(os.path.abspath(__file__))


def source_path(explicit: str | None) -> str:
    """Resolve the path of the bundled entry image."""
    if explicit:
        return os.path.abspath(explicit)
    return os.path.join(here(), SOURCE_NAME)


def output_dir(explicit: str | None) -> str:
    """Pick the output directory from the flag, env, or default."""
    if explicit:
        return os.path.abspath(explicit)
    for var in ("MAKEFUN_OUTPUT_DIR", "MAKEFUN_OUTPUT"):
        value = os.environ.get(var)
        if value and value.strip():
            return os.path.abspath(value.strip())
    return DEFAULT_OUTPUT_DIR


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse the small command-line surface of this program."""
    parser = argparse.ArgumentParser(
        description="Validate entry.png and copy it to the output directory."
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory to copy entry.png into (overrides the env vars).",
    )
    parser.add_argument(
        "--source",
        default=None,
        help="Path of the entry image to validate (default: entry.png "
        "next to this script).",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Only print errors; suppress the success line.",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only validate the image; do not copy it anywhere.",
    )
    return parser.parse_args(argv)


def sha256_of(path: str) -> str:
    """Return the hex SHA-256 digest of the file at *path*."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_ihdr(path: str) -> tuple[int, int, int, int]:
    """Read width, height, bit depth and colour type from a PNG file.

    The PNG file starts with an 8-byte signature, then the IHDR chunk:
    a 4-byte big-endian length, the 4-byte chunk type ``IHDR``, and
    13 bytes of header data.  The first four of those bytes are the
    width, the next four the height, then one byte each for bit depth
    and colour type.
    """
    with open(path, "rb") as handle:
        header = handle.read(8 + 8 + 13)
    if len(header) < 29:
        raise ValidationError(
            "file is too short to contain a PNG signature and IHDR chunk"
        )
    if header[:8] != PNG_MAGIC:
        raise ValidationError("missing PNG signature magic bytes")
    length = struct.unpack(">I", header[8:12])[0]
    chunk_type = header[12:16]
    if chunk_type != b"IHDR":
        raise ValidationError(
            "first chunk is %r, expected b'IHDR'" % (chunk_type,)
        )
    if length != 13:
        raise ValidationError(
            "IHDR chunk length is %d, expected 13" % (length,)
        )
    width, height = struct.unpack(">II", header[16:24])
    bit_depth = header[24]
    colour_type = header[25]
    return width, height, bit_depth, colour_type


def check_iend(path: str) -> None:
    """Confirm the file ends with a well-formed IEND chunk.

    A complete PNG ends with the 12-byte IEND chunk: a zero length, the
    type bytes ``IEND`` and a CRC.  A file that was truncated in transit
    would fail the digest check anyway, but this gives a clearer error
    when the tail of the file is missing.
    """
    with open(path, "rb") as handle:
        handle.seek(0, os.SEEK_END)
        if handle.tell() < 12:
            raise ValidationError("file is too short to end with IEND")
        handle.seek(-12, os.SEEK_END)
        tail = handle.read(12)
    if tail[:4] != b"\x00\x00\x00\x00" or tail[4:8] != b"IEND":
        raise ValidationError("file does not end with a valid IEND chunk")


def validate(path: str) -> tuple[int, str]:
    """Run every check on the bundled image; return (size, sha256).

    Raises ValidationError with a human-readable message on the first
    failed check, so the caller can report it and exit non-zero.
    """
    if not os.path.isfile(path):
        raise ValidationError("source image not found: %s" % (path,))
    size = os.path.getsize(path)
    if size > MAX_SIZE:
        raise ValidationError(
            "file is %d bytes, over the %d-byte limit" % (size, MAX_SIZE)
        )
    if size != EXPECTED_SIZE:
        raise ValidationError(
            "file is %d bytes, expected %d" % (size, EXPECTED_SIZE)
        )
    width, height, bit_depth, colour_type = read_ihdr(path)
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        raise ValidationError(
            "image is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    if bit_depth != EXPECTED_BIT_DEPTH:
        raise ValidationError(
            "bit depth is %d, expected %d" % (bit_depth, EXPECTED_BIT_DEPTH)
        )
    if colour_type != EXPECTED_COLOUR_TYPE:
        raise ValidationError(
            "colour type is %d, expected %d (RGB)"
            % (colour_type, EXPECTED_COLOUR_TYPE)
        )
    digest = sha256_of(path)
    if digest != EXPECTED_SHA256:
        raise ValidationError(
            "sha256 mismatch: got %s, expected %s" % (digest, EXPECTED_SHA256)
        )
    check_iend(path)
    return size, digest


def copy_validated(source: str, dest_dir: str) -> str:
    """Copy *source* into *dest_dir* and return the destination path."""
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, OUTPUT_NAME)
    shutil.copyfile(source, dest)
    return dest


def main(argv: list[str] | None = None) -> int:
    """Validate entry.png, copy it out, and report the result."""
    args = parse_args(argv)
    source = source_path(args.source)
    dest_dir = output_dir(args.output_dir)
    try:
        size, digest = validate(source)
    except ValidationError as exc:
        print("error: %s" % (exc,), file=sys.stderr)
        return 1
    except OSError as exc:
        print("error: cannot read %s: %s" % (source, exc), file=sys.stderr)
        return 1
    if args.verify_only:
        if not args.quiet:
            print(
                "verified %s (%d bytes, sha256 %s)"
                % (source, size, digest)
            )
        return 0
    try:
        dest = copy_validated(source, dest_dir)
    except OSError as exc:
        print("error: cannot write output: %s" % (exc,), file=sys.stderr)
        return 1
    # Confirm the copy landed byte-for-byte identical.
    copied_digest = sha256_of(dest)
    if copied_digest != digest:
        print(
            "error: copied file digest %s does not match source %s"
            % (copied_digest, digest),
            file=sys.stderr,
        )
        return 1
    if not args.quiet:
        print("wrote %s (%d bytes, sha256 %s)" % (dest, size, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
