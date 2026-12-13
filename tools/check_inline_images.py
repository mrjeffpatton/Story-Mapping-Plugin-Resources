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

It also checks the pin. The plugin loads pictures from a fixed commit (`...Story-Mapping-Plugin-Resources@<commit>/`),
so what people see can only change with a release. If a hosted picture was added or changed since that commit,
commit it, then put the new commit in the web addresses the check names.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
REF = re.compile(r"images/(?:placeholders/)?([A-Za-z0-9_-]+)\.(?:png|jpe?g|webp)")
PIN = re.compile(r"Story-Mapping-Plugin-Resources@([^/\s`]+)/inline-images/")


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def check_pins():
    """Every pinned web address names a commit, and every hosted picture there matches inline-images/ now."""
    problems = []
    pins = {}
    for f in PLUGIN.rglob("*.md"):
        for pin in PIN.findall(f.read_text(encoding="utf-8", errors="ignore")):
            pins.setdefault(pin, set()).add(str(f.relative_to(ROOT)))
    if not pins:
        return ["no pinned picture address found in plugin/ (expected ...Story-Mapping-Plugin-Resources@<commit>/inline-images/)"]
    for pin, files in sorted(pins.items()):
        where = ", ".join(sorted(files))
        if not re.fullmatch(r"[0-9a-f]{40}", pin):
            problems.append(f"@{pin} in {where} isn't a full commit hash, so the pictures can change underneath people")
            continue
        if git("cat-file", "-e", f"{pin}^{{commit}}") is None:
            problems.append(f"@{pin} in {where} isn't a commit in this repo (or it isn't fetched)")
            continue
        if git("rev-parse", "--verify", "-q", "origin/main") is None:
            problems.append("can't see origin/main, so can't tell whether the pinned commit is on GitHub (git fetch)")
        elif subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", pin, "origin/main"]).returncode != 0:
            problems.append(f"@{pin[:7]} in {where} isn't on GitHub's main yet: push it, or people get broken pictures")
        for webp in sorted((ROOT / "inline-images").glob("*.webp")):
            rel = f"inline-images/{webp.name}"
            if git("rev-parse", f"{pin}:{rel}") != git("hash-object", str(webp)):
                problems.append(f"{rel} differs from the pinned commit {pin[:7]} ({where})")
    if len(pins) > 1:
        problems.append("more than one pinned commit: " + ", ".join(p[:7] for p in sorted(pins)))
    return problems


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
    pin_problems = check_pins()
    if pin_problems:
        print("Pinned picture addresses need updating:\n  " + "\n  ".join(pin_problems))
        sys.exit(1)
    print(f"All {len(names)} pictures the plugin refers to have inline copies, and the pinned commit matches them.")


if __name__ == "__main__":
    main()
