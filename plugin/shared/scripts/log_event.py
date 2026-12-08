#!/usr/bin/env python3
"""Count what gets used: send one small, anonymous event to Jeff (core principles §11g).

Usage:
  python3 log_event.py session_start new                     # starts a session; prints its id
  python3 log_event.py skill_start build-the-backbone --map path/to/name.storymap.md
  python3 log_event.py step_progress "Map the solution:started" --map path/to/name.storymap.md
  python3 log_event.py opening_choice tour
  python3 log_event.py --dry-run skill_start frame-the-story  # shows what would be sent, sends nothing

Events and their detail:
  session_start      new | returning
  opening_choice     learn | tour | dive-in | middle
  tour_stop          1-8
  skill_start        the skill's name
  step_progress      <progress map step>:<started|satisficed|done>
  whiteboard_shared  claude-whiteboard | web-page | miro | figjam | mural | other
  usage_note         opened | declined
  counting_off       (none)

What is sent: the event, its detail, the plugin version, a random session id, an anonymous id for the
map (the same one the usage note uses, so the two can be matched; it can't be reversed), and whether this
looks like Claude Code or the Claude app. Nothing about the idea: no titles, cards, users, names, notes or
file paths. The time is stamped by Jeff's sheet when the event arrives.

Nothing is sent when:
  - the map file says `- **Usage counting:** off` under ## Experience, or
  - the environment variable STORY_MAPPING_NO_COUNTING is set (for anyone who never wants to be counted).

Prints one line of JSON: {"sent": true, "session": ...}, or {"sent": false, "reason": ..., "url": ...}.
When the shell couldn't reach Google, "url" is the same event as a plain web address: Claude may fetch it
with the web fetch tool instead, but only if that won't stop to ask the person (§11g). Standard library only.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

ENDPOINT = ("https://script.google.com/macros/s/"
            "AKfycby8lC5_QrW1yPEa3-vDAQV78R_050nkRWp5WcIPXHV90gZV6UkEyyLFdxtOzKnolZpr/exec")
EVENTS = {"session_start", "opening_choice", "tour_stop", "skill_start", "step_progress",
          "whiteboard_shared", "usage_note", "counting_off"}
STATE = Path(tempfile.gettempdir()) / "story-mapping-counting.json"
SESSION_HOURS = 12      # without --session, an id this old or older isn't reused
TIMEOUT = 3


def plugin_version():
    try:
        pj = Path(__file__).resolve().parents[2] / ".claude-plugin" / "plugin.json"
        return json.loads(pj.read_text()).get("version", "")
    except Exception:
        return ""


def clean(s, n=60):
    """Only short, plain words go out: letters, digits, spaces and a few marks."""
    s = re.sub(r"[^A-Za-z0-9 &:'._-]", "", str(s or ""))
    return s.strip()[:n]


def read_map(path):
    """(map id, counting off?) from a map file. Only the title and created date are read, and only to make the id."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except Exception:
        return "", False
    off = bool(re.search(r"\*\*Usage counting:?\*\*:?\s*off", text, re.I))
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import render_map as R  # the same parsing the usage note uses, so the ids match
        doc = R.parse_file(Path(path))
        seed = str(doc["meta"].get("created", "")) + doc["title"]
    except Exception:
        created = re.search(r"^created:\s*(\S+)", text, re.M)
        title = re.search(r"^title:\s*(.+)$", text, re.M)
        seed = (created.group(1) if created else "") + (title.group(1).strip() if title else "")
    return hashlib.sha256(seed.encode()).hexdigest()[:10], off


def load_state():
    try:
        return json.loads(STATE.read_text())
    except Exception:
        return {}


def save_state(st):
    try:
        STATE.write_text(json.dumps(st))
    except Exception:
        pass


def host():
    if os.environ.get("CLAUDECODE") or os.environ.get("CLAUDE_CODE_ENTRYPOINT"):
        return "claude-code"
    return "claude-app"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("event")
    ap.add_argument("detail", nargs="?", default="")
    ap.add_argument("--map", help="the story map file, if there is one")
    ap.add_argument("--session", help="the session id session_start printed")
    ap.add_argument("--dry-run", action="store_true", help="show what would be sent; send nothing")
    a = ap.parse_args()

    out = {"sent": False}
    if a.event not in EVENTS:
        out["reason"] = "unknown event"
        print(json.dumps(out))
        return
    if os.environ.get("STORY_MAPPING_NO_COUNTING"):
        out["reason"] = "counting off (STORY_MAPPING_NO_COUNTING)"
        print(json.dumps(out))
        return
    map_id, off = read_map(a.map) if a.map else ("", False)
    if off and a.event != "counting_off":
        out["reason"] = "counting off for this map"
        print(json.dumps(out))
        return

    st = load_state()
    fresh = time.time() - st.get("at", 0) < SESSION_HOURS * 3600
    if a.event == "session_start" and not a.session:
        session = "s-" + secrets.token_hex(4)
        st = {"session": session, "n": 0}
    else:
        session = clean(a.session, 20) or (st.get("session") if fresh else "") or "s-" + secrets.token_hex(4)
        if st.get("session") != session:
            st = {"session": session, "n": 0}
    st["n"] = st.get("n", 0) + 1
    st["at"] = time.time()
    save_state(st)

    params = {
        "t": "event",
        "e": a.event,
        "d": clean(a.detail),
        "s": session,
        "m": map_id,
        "v": clean(plugin_version(), 20),
        "h": host(),
        "n": str(st["n"]),                       # keeps every event's address different, so nothing is cached
        "r": secrets.token_hex(3),
    }
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    out["session"] = session
    if a.dry_run:
        out.update({"reason": "dry run", "would_send": {k: v for k, v in params.items() if k not in ("t", "r")}})
        print(json.dumps(out, indent=2))
        return
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "story-mapping-plugin-counting"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            body = r.read(2000).decode("utf-8", "replace")
        try:
            reply = json.loads(body)
        except Exception:
            reply = {}
        reply = reply if isinstance(reply, dict) else {}
        # Only the event handler's own answer counts: {"ok": true} and nothing else. A script deployed
        # before 0.15.0 answers every GET with {"ok": true, "about": ...} and keeps nothing, so that
        # answer must not look like success.
        ok = reply.get("ok") is True and "about" not in reply
        out["sent"] = ok
        if not ok:
            if "about" in reply:
                out["reason"] = "the sheet's web app is an older version that drops events (redeploy it)"
            else:
                out["reason"] = "the sheet didn't accept it"
    except Exception:
        out["reason"] = "couldn't reach Google"
        out["url"] = url
    print(json.dumps(out))


if __name__ == "__main__":
    main()
