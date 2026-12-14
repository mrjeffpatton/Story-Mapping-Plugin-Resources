#!/usr/bin/env python3
"""Count what gets used: send one small, anonymous event to Jeff, only for people who said yes (core principles §11g).

Usage:
  python3 log_event.py consent yes                            # they said yes; starts a session and prints its id
  python3 log_event.py consent no                             # they said no; recorded here, nothing is sent
  python3 log_event.py session_start new --session s-1a2b3c4d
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
  counting_off       (none) — recorded here, never sent

What is sent: the event, its detail, the plugin version, a random session id, a short id for the map (made
from its title and created date, the same one the usage note uses, so the two can be matched; it can't be
read back, but it isn't random), and whether this looks like Claude Code or the Claude app. Nothing about
the idea: no titles, cards, users, names, notes or file paths. The time is stamped by Jeff's sheet when the
event arrives.

Nothing is sent unless they've said yes:
  - `consent yes` was recorded for this conversation's session (pass its id with --session), or
  - the map file says `- **Usage counting:** on` under ## Experience.
A yes or no from another conversation on the same computer never counts for this one.
And nothing is sent, even then, when:
  - the map file says `- **Usage counting:** off`, or they said no or "don't count me" this session, or
  - the environment variable STORY_MAPPING_NO_COUNTING is set (for anyone who never wants to be counted).

Prints one line of JSON: {"sent": true, "session": ...}, or {"sent": false, "reason": ...}. When it isn't
sent, that's the end of it: Claude doesn't retry or send it any other way (§11g). Standard library only.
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
          "whiteboard_shared", "usage_note"}
LOCAL = {"consent", "counting_off"}   # answers about counting: kept on this computer, never sent
STATE = Path(tempfile.gettempdir()) / "story-mapping-counting.json"
SESSION_HOURS = 12      # without --session, an id this old or older isn't reused
HANDOFF_SECONDS = 600   # session_start picks up the session `consent yes` started only this soon after it
MAX_SESSIONS = 50       # answers kept on this computer, newest first; older ones are dropped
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
    """(map id, counting answer: "on", "off" or "") from a map file.
    Only the title and created date are read for the id, and only to make it."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except Exception:
        return "", ""
    m = re.search(r"\*\*Usage counting:?\*\*:?\s*(on|off)\b", text, re.I)
    answer = m.group(1).lower() if m else ""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import render_map as R  # the same parsing the usage note uses, so the ids match
        doc = R.parse_file(Path(path))
        seed = str(doc["meta"].get("created", "")) + doc["title"]
    except Exception:
        created = re.search(r"^created:\s*(\S+)", text, re.M)
        title = re.search(r"^title:\s*(.+)$", text, re.M)
        seed = (created.group(1) if created else "") + (title.group(1).strip() if title else "")
    return hashlib.sha256(seed.encode()).hexdigest()[:10], answer


def load_state():
    """{"sessions": {id: {"consent", "consent_at", "n", "at"}}, "last": id}, with sessions older than
    SESSION_HOURS dropped. Each conversation's answer is kept under its own session id."""
    try:
        st = json.loads(STATE.read_text())
    except Exception:
        st = {}
    if not isinstance(st, dict) or not isinstance(st.get("sessions"), dict):
        st = {"sessions": {}, "last": ""}          # nothing yet, or the 0.15.x format: start clean
    now = time.time()
    live = {k: v for k, v in st["sessions"].items()
            if isinstance(v, dict) and now - v.get("at", 0) < SESSION_HOURS * 3600}
    st["sessions"] = dict(sorted(live.items(), key=lambda kv: kv[1].get("at", 0))[-MAX_SESSIONS:])
    return st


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
    ap.add_argument("--session", help="the session id that consent (or session_start) printed")
    ap.add_argument("--dry-run", action="store_true", help="show what would be sent; send nothing")
    a = ap.parse_args()

    out = {"sent": False}
    if a.event not in EVENTS and a.event not in LOCAL:
        out["reason"] = "unknown event"
        print(json.dumps(out))
        return

    st = load_state()
    now = time.time()
    last_id = st.get("last", "")
    last = st["sessions"].get(last_id, {})
    map_id, answer = read_map(a.map) if a.map else ("", "")
    # A yes or a no belongs to one conversation: it's only trusted with that conversation's session id.
    # Without --session, the latest session is reused only right after `consent yes` (the handoff to
    # session_start), or when the map itself says yes.
    said_yes_last = last.get("consent") == "yes"
    handoff = (a.event == "session_start" and said_yes_last and last.get("n", 0) == 0
               and now - last.get("consent_at", 0) < HANDOFF_SECONDS)
    if a.session:
        session = clean(a.session, 20)
    elif a.event == "consent":
        session = "s-" + secrets.token_hex(4)
    elif handoff or (answer == "on" and said_yes_last):
        session = last_id
    else:
        session = "s-" + secrets.token_hex(4)
    rec = dict(st["sessions"].get(session, {"n": 0}))
    out["session"] = session

    if a.event in LOCAL:
        yes = a.event == "consent" and a.detail.strip().lower() in ("yes", "y", "on")
        rec.update({"consent": "yes" if yes else "no", "consent_at": now, "at": now})
        st["sessions"][session] = rec
        st["last"] = session
        save_state(st)
        out.update({"consent": rec["consent"], "reason": "kept on this computer, never sent"})
        print(json.dumps(out))
        return

    if answer == "on" and rec.get("consent") != "no":
        rec["consent"] = "yes"
    if os.environ.get("STORY_MAPPING_NO_COUNTING"):
        why_not = "counting off (STORY_MAPPING_NO_COUNTING)"
    elif answer == "off":
        why_not = "counting off for this map"
    elif rec.get("consent") == "no":
        why_not = "they said no this session"
    elif rec.get("consent") != "yes":
        why_not = "they haven't said yes to counting"
    else:
        why_not = ""

    params = {
        "t": "event",
        "e": a.event,
        "d": clean(a.detail),
        "s": session,
        "m": map_id,
        "v": clean(plugin_version(), 20),
        "h": host(),
        "n": str(rec.get("n", 0) + 1),            # keeps every event's address different, so nothing is cached
        "r": secrets.token_hex(3),
    }
    if a.dry_run:
        # shows exactly what the event would contain; changes nothing and sends nothing
        out.update({"reason": "dry run", "would_be_sent": not why_not, "why_not": why_not or None,
                    "would_send": {k: v for k, v in params.items() if k not in ("t", "r")}})
        print(json.dumps(out, indent=2))
        return
    if why_not:
        out["reason"] = why_not
        print(json.dumps(out))
        return

    rec["n"] = rec.get("n", 0) + 1
    rec["at"] = now
    st["sessions"][session] = rec
    st["last"] = session
    save_state(st)
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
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
    print(json.dumps(out))


if __name__ == "__main__":
    main()
