#!/usr/bin/env python3
"""Is there a newer version of the story mapping plugin? (core principles §11f)

Usage:
  python3 check_update.py           # prints a short note if a newer version is out; prints nothing otherwise
  python3 check_update.py --json    # prints {"installed", "latest", "newer", "whats_new", "download", "claude_code"},
                                    # or {"installed", "error"} when GitHub can't be reached. Claude uses this one,
                                    # because "can't reach GitHub" must not look the same as "up to date".

Reads the installed version from .claude-plugin/plugin.json and the latest version number from latest.json
in Jeff's Story-Mapping-Plugin-Resources repo on GitHub. If GitHub can't be reached, it prints nothing
(or {"error": ...} with --json) and exits quietly. Standard library only.

Only a version number comes back from the web, and only if it looks like one (0.15.1). Nothing else in
latest.json reaches Claude: the download link and the Claude Code command are fixed here, and "whats_new"
is a link to that version's "What's new" section of the plugin README, for people to read themselves.
That way no text from outside the plugin can tell Claude what to say or do (Anthropic's Software
Directory Policy, 2F).
"""
import json
import re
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
DOWNLOAD = "https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/"
WHATS_NEW = "https://github.com/mrjeffpatton/Story-Mapping-Plugin-Resources/blob/main/plugin/README.md#whats-new-in-"
CLAUDE_CODE = "/plugin marketplace update story-mapping"
VERSION = re.compile(r"^\d{1,4}(\.\d{1,4}){0,3}$")


def installed():
    pj = Path(__file__).resolve().parents[2] / ".claude-plugin" / "plugin.json"
    return json.loads(pj.read_text()).get("version", "")


def vtuple(v):
    out = []
    for part in str(v).split("."):
        num = "".join(ch for ch in part if ch.isdigit())
        out.append(int(num) if num else 0)
    return tuple(out + [0] * (3 - len(out)))


def latest_version():
    """The latest version number, or None. Anything that isn't a plain version number counts as unreachable."""
    for url in LATEST_URLS:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=6) as r:
                info = json.loads(r.read(20000).decode("utf-8"))
        except Exception:
            continue
        v = str(info.get("version", "")).strip() if isinstance(info, dict) else ""
        if VERSION.match(v):
            return v
    return None


def whats_new(version):
    """The link to "### What's new in 0.15.1" in the plugin README (GitHub's anchor drops the dots)."""
    return WHATS_NEW + version.replace(".", "")


def main():
    as_json = "--json" in sys.argv
    have = installed()
    latest = latest_version()
    if not latest:
        if as_json:
            print(json.dumps({"installed": have, "error": "couldn't reach GitHub"}))
        return
    newer = vtuple(latest) > vtuple(have)
    if as_json:
        print(json.dumps({"installed": have, "latest": latest, "newer": newer, "whats_new": whats_new(latest),
                          "download": DOWNLOAD, "claude_code": CLAUDE_CODE}, indent=2))
        return
    if newer:
        print(f"Installed: {have} · Latest: {latest}")
        print(f"What's new: {whats_new(latest)}")
        print(f"Download: {DOWNLOAD}")
        print(f"Claude Code: {CLAUDE_CODE}")


if __name__ == "__main__":
    main()
