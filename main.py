#!/usr/bin/env python3
"""Entry program for the news-image-20261203 competition (Python 3.13, stdlib only).

The front page this entry shows was drawn offline by generate_image.py and is
shipped beside this file as entry.png. This program copies it to the output
directory as entry.png, then prints on stderr any gate limit the picture is
past (at most 1 MiB, at most 1024 by 1024 pixels, a whole PNG or JPEG), so a
local run shows a problem before submission. It copies the same bytes on
every run.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_size(head):
    """Width and height from a PNG header, or None when this is not a PNG."""
    if len(head) < 24 or head[:8] != PNG_SIGNATURE:
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def read_jpeg_size(head):
    """Width and height from a JPEG's first frame header, or None."""
    if len(head) < 3 or head[0] != 0xFF or head[1] != 0xD8 or head[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker in (0x01, 0xD8):
            at += 2
        else:
            length = (head[at + 2] << 8) | head[at + 3]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                          0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                height = (head[at + 5] << 8) | head[at + 6]
                width = (head[at + 7] << 8) | head[at + 8]
                return width, height
            at += 2 + length
    return None


def picture_refusals(path):
    """Each gate limit the picture at path is past, one line each."""
    with open(path, "rb") as fh:
        head = fh.read(4 * 1024 * 1024)
    size = os.path.getsize(path)
    dims = read_png_size(head) or read_jpeg_size(head)
    found = []
    if size > MAX_BYTES:
        found.append(
            "picture cap: entry.png is {:,} bytes (max {:,})".format(size, MAX_BYTES))
    if dims is None:
        found.append(
            "picture: entry.png is neither a PNG nor a JPEG whose size can "
            "be read (by its first bytes, whatever its name says)")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            "picture cap: entry.png is {}x{} pixels (max {}x{})".format(
                dims[0], dims[1], MAX_WIDTH, MAX_HEIGHT))
    elif dims[0] < 1 or dims[1] < 1:
        found.append(
            "picture cap: entry.png is {}x{} pixels (min 1x1)".format(*dims))
    if not found:
        return []
    facts = "{:,} bytes".format(size)
    if dims is not None:
        facts += ", {}x{} pixels".format(*dims)
    return ["main.py: copied entry.png ({}), but the gate refuses it "
            "({} reason{}):".format(facts, len(found), "" if len(found) == 1 else "s")] + \
           ["  " + line for line in found]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    for line in picture_refusals(src):
        print(line, file=sys.stderr)


if __name__ == "__main__":
    main()
