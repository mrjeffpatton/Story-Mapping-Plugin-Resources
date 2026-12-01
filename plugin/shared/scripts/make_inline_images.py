#!/usr/bin/env python3
"""Make inline-ready copies of every picture in shared/images/ (and placeholders/).

For each picture writes, into shared/images/inline/:
  <name>.webp      small WebP copy
  <name>.b64.txt   a complete data:image/webp;base64,... URI to paste as an <img> src

Rules (keep in step with core-principles.md §4b):
  - fit inside 399px wide x 400px tall (aim for 200-400px tall), never upscaled
  - WebP quality 45, stepping down (40, 35, 30, 25) until the file is at most ~16 KB
  - except the rough example boards (example-board-*): up to 900x1000 and ~80 KB, so they can be seen big

Usage: python3 make_inline_images.py [path/to/shared/images]
"""
import base64
import glob
import io
import os
import sys

from PIL import Image

MAX_WIDTH = 399
MAX_HEIGHT = 400
QUALITIES = (45, 40, 35, 30, 25)
MAX_BYTES = 16 * 1024


# The rough example boards (core principles §5) are meant to be seen big: a larger inline copy.
LARGE = {"prefix": "example-board-", "width": 900, "height": 1000, "bytes": 80 * 1024}


def make(path, out_dir):
    im = Image.open(path).convert("RGB")
    large = os.path.basename(path).startswith(LARGE["prefix"])
    max_w, max_h, max_b = (LARGE["width"], LARGE["height"], LARGE["bytes"]) if large else (MAX_WIDTH, MAX_HEIGHT, MAX_BYTES)
    scale = min(1.0, max_w / im.width, max_h / im.height)
    if scale < 1.0:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    for q in QUALITIES:
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=q, method=6)
        data = buf.getvalue()
        if len(data) <= max_b:
            break
    name = os.path.splitext(os.path.basename(path))[0]
    with open(os.path.join(out_dir, name + ".webp"), "wb") as f:
        f.write(data)
    with open(os.path.join(out_dir, name + ".b64.txt"), "w") as f:
        f.write("data:image/webp;base64," + base64.b64encode(data).decode())
    return name, im.size, q, len(data)


def main():
    only = [a for a in sys.argv[1:] if a.startswith("--only=")]
    sys.argv = [a for a in sys.argv if not a.startswith("--only=")]
    images = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
    out_dir = os.path.join(images, "inline")
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for pattern in ("*.png", "*.webp", "*.jpg", "placeholders/*.png", "placeholders/*.webp"):
        paths += glob.glob(os.path.join(images, pattern))
    if only:
        paths = [p for p in paths if os.path.basename(p).startswith(only[0][7:])]
    for path in sorted(paths):
        name, size, q, n = make(path, out_dir)
        print(f"{name:28s} {size[0]}x{size[1]}  q{q}  {n // 1024} KB")


if __name__ == "__main__":
    main()
