#!/usr/bin/env python3
"""Ship the Friday 27 November 2026 front page to the grader output dir.

The image lives in this repository as entry.png; this program only copies a
verified copy to /output/entry.png (or to MAKEFUN_OUTPUT_DIR). It runs with
no network and no third-party code: plain open() and os.path only. Before
and after the copy it checks the file is a whole PNG of at most 1 MiB, and
prints the SHA-256 so two grader runs can be compared byte for byte.
"""

import hashlib
import os
import sys

MAX_BYTES = 1048576
CHUNK = 65536
PNG_HEAD = b"\x89PNG\r\n\x1a\n"
PNG_TAIL = b"IEND"


def abort(msg):
    sys.stderr.write("main.py: %s\n" % msg)
    sys.exit(1)


def image_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def output_path():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out):
        abort("output directory does not exist: %s" % out)
    return os.path.join(out, "entry.png")


def fingerprint(path):
    digest = hashlib.sha256()
    total = 0
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(CHUNK)
            if not chunk:
                break
            digest.update(chunk)
            total += len(chunk)
    return total, digest.hexdigest()


def verify_png(path):
    size, digest = fingerprint(path)
    if size > MAX_BYTES:
        abort("%s is %d bytes, over the 1 MiB cap" % (path, size))
    with open(path, "rb") as fh:
        head = fh.read(len(PNG_HEAD))
        fh.seek(-12, os.SEEK_END)
        tail = fh.read(12)
    if head != PNG_HEAD:
        abort("%s does not start with the PNG signature" % path)
    if PNG_TAIL not in tail:
        abort("%s does not end with the PNG IEND chunk" % path)
    return size, digest


def copy_file(src, dst):
    with open(src, "rb") as r:
        with open(dst, "wb") as w:
            while True:
                chunk = r.read(CHUNK)
                if not chunk:
                    break
                w.write(chunk)


def run():
    src = image_path()
    dst = output_path()
    if not os.path.isfile(src):
        abort("entry.png is missing from the repository: %s" % src)
    if os.path.abspath(src) == os.path.abspath(dst):
        abort("refusing to copy entry.png onto itself")
    if os.path.exists(dst):
        try:
            if os.path.samefile(src, dst):
                abort("refusing to copy entry.png onto itself (same file)")
        except OSError:
            pass
    before_size, before_hash = verify_png(src)
    copy_file(src, dst)
    after_size, after_hash = verify_png(dst)
    if (before_size, before_hash) != (after_size, after_hash):
        abort("copied file differs from the repository image")
    print("entry.png: %d bytes, sha256 %s" % (after_size, after_hash))
    print("wrote %s" % dst)


if __name__ == "__main__":
    run()
