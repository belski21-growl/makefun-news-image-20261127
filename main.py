#!/usr/bin/env python3
"""Copy entry-rebuild-ma1.png into MAKEFUN_OUTPUT_DIR.  Stdlib only."""

import hashlib
import os
import sys

MAX_BYTES = 1024 * 1024
CHUNK = 64 * 1024
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry-rebuild-ma1.png")


def fail(msg):
    sys.stderr.write("ERROR: " + msg + "\n")
    raise SystemExit(1)


def image_markers(path):
    with open(path, "rb") as fh:
        head = fh.read(8)
        fh.seek(-8, os.SEEK_END)
        tail = fh.read(8)
    ok_soi = head == b"\x89PNG\r\n\x1a\n" or head[:2] in (b"\xff\xd8", b"RI", b"II")
    ok_eoi = tail == b"\xff\xd9" or tail[:4] == b"IEND" or tail[4:6] in (b"RI", b"II")
    return ok_soi and ok_eoi


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(CHUNK)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def main():
    if not os.path.isfile(SOURCE):
        fail("missing source image: " + SOURCE)
    size = os.path.getsize(SOURCE)
    if size <= 0 or size > MAX_BYTES:
        fail("source image size out of range: " + str(size))
    if not image_markers(SOURCE):
        fail("source image has incomplete markers")
    src_hash = digest(SOURCE)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    out_dir = str(out_dir)
    if not os.path.isdir(out_dir):
        fail("output directory does not exist: " + out_dir)
    dest = os.path.join(out_dir, "entry-rebuild-ma1.png")
    if os.path.exists(SOURCE) and os.path.exists(dest):
        if os.path.samefile(SOURCE, dest):
            fail("refusing to copy entry-rebuild-ma1.png onto itself")

    with open(SOURCE, "rb") as src, open(dest, "wb") as dst:
        while True:
            block = src.read(CHUNK)
            if not block:
                break
            dst.write(block)

    if os.path.getsize(dest) != size:
        fail("copied size mismatch")
    if not image_markers(dest):
        fail("copied image has incomplete markers")
    if digest(dest) != src_hash:
        fail("copied image hash mismatch")
    return 0


if __name__ == "__main__":
    sys.exit(main())
