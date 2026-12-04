#!/usr/bin/env python3
"""Is there a newer version of the story mapping plugin? (core principles §11f)

Usage:
  python3 check_update.py           # prints a short note if a newer version is out; prints nothing otherwise
  python3 check_update.py --json    # prints {"installed", "latest", "newer", "whats_new", "download", "claude_code"},
                                    # or {"installed", "error"} when GitHub can't be reached. Claude uses this one,
                                    # because "can't reach GitHub" must not look the same as "up to date".

Reads the installed version from .claude-plugin/plugin.json and the latest from latest.json in
Jeff's Story-Mapping-Plugin-Resources repo on GitHub. If GitHub can't be reached, it prints nothing
(or {"error": ...} with --json) and exits quietly. Standard library only.
"""
import json
import sys
import urllib.request
from pathlib import Path

LATEST_URLS = (
    "https://raw.githubusercontent.com/mrjeffpatton/Story-Mapping-Plugin-Resources/main/latest.json",
    # the GitHub API isn't cached like a CDN, so it's current on release day
    "https://api.github.com/repos/mrjeffpatton/Story-Mapping-Plugin-Resources/contents/latest.json?ref=main",
)
HEADERS = {"User-Agent": "story-mapping-plugin-update-check", "Accept": "application/vnd.github.raw+json",
           "Cache-Control": "no-cache"}


def installed():
    pj = Path(__file__).resolve().parents[2] / ".claude-plugin" / "plugin.json"
    return json.loads(pj.read_text()).get("version", "")


def vtuple(v):
    out = []
    for part in str(v).split("."):
        num = "".join(ch for ch in part if ch.isdigit())
        out.append(int(num) if num else 0)
    return tuple(out + [0] * (3 - len(out)))


def latest():
    for url in LATEST_URLS:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=6) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            continue
    return None


def main():
    as_json = "--json" in sys.argv
    have = installed()
    info = latest()
    if not info:
        if as_json:
            print(json.dumps({"installed": have, "error": "couldn't reach GitHub"}))
        return
    newer = vtuple(info.get("version", "0")) > vtuple(have)
    if as_json:
        print(json.dumps({"installed": have, "latest": info.get("version"), "newer": newer,
                          "whats_new": info.get("whats_new", ""), "download": info.get("download", ""),
                          "claude_code": info.get("claude_code", "")}, indent=2))
        return
    if newer:
        print(f"Installed: {have} · Latest: {info.get('version')}")
        print(f"What's new: {info.get('whats_new', '')}")
        print(f"Download: {info.get('download', '')}")
        if info.get("claude_code"):
            print(f"Claude Code: {info['claude_code']}")


if __name__ == "__main__":
    main()
