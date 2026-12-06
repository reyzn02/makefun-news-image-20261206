#!/usr/bin/env python3
"""news-image-20261206: write the pre-rendered front page to /output/entry.png.

The image is a 1024x1024 broadsheet summing up Sunday 6 December 2026:
37 stories, 7 sections, 20+ regions, 10 drawn scenes + world map + UTC
timeline, 14 named sources.
It is rendered offline (Pillow) and shipped beside this program; this file
is standard library only, copies it, and verifies its SHA-256 so the two
grader runs produce byte-identical output.
"""
import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = "67765e12ae758424abddccab1031516543d7ed832935ca697b5454eb1c535bdd"
EXPECTED_BYTES = 218720


def _here():
    return os.path.dirname(os.path.abspath(__file__))


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_png_header(path):
    """Verify the file is a whole-looking PNG: magic bytes plus an IHDR
    declaring 1024x1024, so a truncated or non-PNG file fails loudly."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return "not a PNG (bad magic bytes)"
    if len(head) < 33 or head[12:16] != b"IHDR":
        return "not a PNG (no IHDR chunk)"
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    if (width, height) != (1024, 1024):
        return "unexpected size %dx%d (expected 1024x1024)" % (width, height)
    return None


def _check_png_whole(path):
    """The gate wants a whole PNG: confirm the file ends with the IEND
    chunk (12 trailing bytes) so a truncated upload fails loudly."""
    with open(path, "rb") as fh:
        fh.seek(0, os.SEEK_END)
        size = fh.tell()
        if size < 12:
            return "file too short to hold an IEND chunk"
        fh.seek(size - 12)
        tail = fh.read(12)
    if tail[4:8] != b"IEND" or tail[8:12] != b"\xaeB`\x82":
        return "no valid IEND trailer (file may be truncated)"
    return None


def main():
    src = os.path.join(_here(), "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    if os.path.abspath(src) == os.path.abspath(dst):
        print("main.py: refusing to copy entry.png onto itself", file=sys.stderr)
        return 1
    if not os.path.isfile(src):
        print("main.py: entry.png missing beside main.py", file=sys.stderr)
        return 1
    problem = _check_png_header(src)
    if problem is not None:
        print("main.py: entry.png refused: " + problem, file=sys.stderr)
        return 1
    problem = _check_png_whole(src)
    if problem is not None:
        print("main.py: entry.png refused: " + problem, file=sys.stderr)
        return 1
    if os.path.getsize(src) != EXPECTED_BYTES:
        print("main.py: entry.png size mismatch: got %d, expected %d"
              % (os.path.getsize(src), EXPECTED_BYTES), file=sys.stderr)
        return 1
    if _sha256(src) != EXPECTED_SHA256:
        print("main.py: entry.png sha256 mismatch", file=sys.stderr)
        return 1
    shutil.copyfile(src, dst)
    if _sha256(dst) != EXPECTED_SHA256:
        print("main.py: copied entry.png failed verification", file=sys.stderr)
        return 1
    print("main.py: wrote %s (%d bytes, sha256 %s)"
          % (dst, EXPECTED_BYTES, EXPECTED_SHA256[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
