#!/usr/bin/env python3
"""Turn an explanation into one self-contained page, with Jeff's pictures built in (core principles §4b).

Usage:
  python3 picture_page.py explanation.html -o explanation-page.html
  python3 picture_page.py --list            # the picture names you can use

The input is a simple piece of HTML (headings, paragraphs, blockquotes, details). Put {{picture:NAME}} on its
own line where a picture belongs, e.g. {{picture:shape-of-a-map}}, or {{picture:evidence-board half}} for half size.
Pictures come from the plugin's own images/inline folder and are embedded in the page. Nothing is loaded from
anywhere else, and the page's security policy tells the browser to refuse if something tried. Standard library only.
"""
import argparse
import base64
import re
import sys
from pathlib import Path

PICTURES = Path(__file__).resolve().parents[1] / "images" / "inline"
POLICY = ("default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
          "form-action 'none'; base-uri 'none'")
CSS = ("body{font:17px/1.55 system-ui,sans-serif;max-width:720px;margin:24px;color:#1b1c1f;background:#fff}"
       "h1,h2,h3{line-height:1.2}img{display:block;margin:6px 0 12px;max-width:100%;border-radius:8px;background:#fff}"
       "blockquote{margin:16px 0;padding:4px 0 4px 16px;border-left:6px solid #ee8a2a;font-size:1.2em;font-weight:700}")


def names():
    return sorted(p.stem for p in PICTURES.glob("*.webp"))


def picture(m):
    name, half = m.group(1), bool(m.group(2))
    f = PICTURES / f"{name}.webp"
    if not f.exists():
        sys.exit(f"No picture called '{name}'. Choose from: {', '.join(names())}")
    data = base64.b64encode(f.read_bytes()).decode()
    size = ' style="width:200px"' if half else ""
    return f'<img alt="{name.replace("-", " ")}"{size} src="data:image/webp;base64,{data}">'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("\n".join(names()))
        return
    if not a.file or not a.out:
        ap.error("give an input file and -o output file")
    body = Path(a.file).read_text(encoding="utf-8")
    body = re.sub(r"\{\{picture:([a-z0-9-]+)(\s+half)?\}\}", picture, body)
    Path(a.out).write_text(
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        f'<meta http-equiv="Content-Security-Policy" content="{POLICY}">'
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>Story mapping</title><style>{CSS}</style></head><body>{body}</body></html>", encoding="utf-8")
    print(a.out)


if __name__ == "__main__":
    main()
