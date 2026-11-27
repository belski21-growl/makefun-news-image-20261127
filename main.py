#!/usr/bin/env python3
"""Ship the Friday 27 November 2026 front page to the grader's output dir.

The image itself lives in this repository as entry.png; this program only
moves a verified copy of it to /output/entry.png (or to the directory named
by MAKEFUN_OUTPUT_DIR). It runs with no network and no third-party code:
plain open() and os.path only. Before and after the copy it checks the
file is a whole PNG of at most 1 MiB, and it prints the SHA-256 of the
bytes it wrote so the two grader runs can be compared byte for byte.
"""

import hashlib
import os
import sys

MAX_BYTES = 1048576
CHUNK = 65536
PNG_HEAD = b"\x89PNG\r\n\x1a\n"
PNG_TAIL = b"IEND"


def abort(message):
    sys.stderr.write("main.py: %s\n" % message)
    sys.exit(1)


def image_name():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "entry.png")


def output_name():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        abort("output directory does not exist: %s" % out_dir)
    return os.path.join(out_dir, "entry.png")


def fingerprint(path):
    """Return (size, sha256) of a file, reading it in small chunks."""
    digest = hashlib.sha256()
    total = 0
    with open(path, "rb") as handle:
        while True:
            piece = handle.read(CHUNK)
            if not piece:
                break
            digest.update(piece)
            total += len(piece)
    return total, digest.hexdigest()


def inspect_png(path):
    """Confirm path holds a complete PNG within the size cap."""
    size, digest = fingerprint(path)
    if size > MAX_BYTES:
        abort("%s is %d bytes, over the 1 MiB cap" % (path, size))
    with open(path, "rb") as handle:
        head = handle.read(len(PNG_HEAD))
        handle.seek(-12, os.SEEK_END)
        tail = handle.read(12)
    if head != PNG_HEAD:
        abort("%s does not start with the PNG signature" % path)
    if PNG_TAIL not in tail:
        abort("%s does not end with the PNG IEND chunk" % path)
    return size, digest


def duplicate_bytes(source, target):
    """Copy source to target a chunk at a time, without loading it whole."""
    with open(source, "rb") as reader:
        with open(target, "wb") as writer:
            while True:
                piece = reader.read(CHUNK)
                if not piece:
                    break
                writer.write(piece)


def run():
    source = image_name()
    target = output_name()
    if not os.path.isfile(source):
        abort("entry.png is missing from the repository: %s" % source)
    if os.path.abspath(source) == os.path.abspath(target):
        abort("refusing to copy entry.png onto itself")
    if os.path.exists(target):
        try:
            if os.path.samefile(source, target):
                abort("refusing to copy entry.png onto itself (same file)")
        except OSError:
            pass
    before_size, before_hash = inspect_png(source)
    duplicate_bytes(source, target)
    after_size, after_hash = inspect_png(target)
    if (before_size, before_hash) != (after_size, after_hash):
        abort("copied file differs from the repository image")
    print("entry.png: %d bytes, sha256 %s" % (after_size, after_hash))
    print("wrote %s" % target)


if __name__ == "__main__":
    run()
