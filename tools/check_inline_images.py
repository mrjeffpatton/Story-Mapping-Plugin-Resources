#!/usr/bin/env python3
"""Release check: every picture the plugin refers to has a hosted inline copy.

The plugin shows pictures inline by loading `inline-images/<name>.webp` from this repo (core principles,
"Pictures in the conversation"). If a copy is missing there, people see a broken picture, and Claude can't
tell, so the fallback never kicks in. That happened to `type-profile-persona` and `opportunity-epic-canvas`
from v0.8.0 to v0.13.1.

Run from the repo root before every release:

    python3 tools/check_inline_images.py

Exits with 1 and lists what's missing; copy each from plugin/shared/images/inline/ (or regenerate it with
plugin/shared/scripts/make_inline_images.py) into inline-images/.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
REF = re.compile(r"images/(?:placeholders/)?([A-Za-z0-9_-]+)\.(?:png|jpe?g|webp)")


def main():
    names = set()
    for f in PLUGIN.rglob("*.md"):
        names.update(REF.findall(f.read_text(encoding="utf-8", errors="ignore")))
    problems = []
    for n in sorted(names):
        if not (ROOT / "inline-images" / f"{n}.webp").exists():
            problems.append(f"inline-images/{n}.webp is missing (hosted copy)")
        if not (PLUGIN / "shared" / "images" / "inline" / f"{n}.webp").exists():
            problems.append(f"plugin/shared/images/inline/{n}.webp is missing (the plugin's own copy)")
    if problems:
        print("Missing inline pictures:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print(f"All {len(names)} pictures the plugin refers to have inline copies.")


if __name__ == "__main__":
    main()
