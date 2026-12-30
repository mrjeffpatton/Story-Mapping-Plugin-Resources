#!/usr/bin/env python3
"""The standard edition's anonymous copy to Jeff (core principles §11h). tracker.py calls send() after it has
written the event to the person's own usage file, so Claude normally runs tracker.py, not this.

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
  whiteboard_shared  web-page | miro | figjam | mural | other
  usage_note         opened | declined
  counting_off       (none)
  pace               get-going | think-it-through                                   (0.16.0)
  card_backs         counts only; build it with --card-backs <map file>             (0.16.0)
  card_back          opened | read:<section> | section_added:<section> | section_edited:<section>
  board_view         orientation | full | slice_closed | slice_opened
  skill_end          <skill>:<reached | good-enough | stopped>                        (0.17.0)
  skill_win          <skill>:<found-hole | changed-mind | …>, see tracker.py          (0.17.0)

  python3 log_event.py --card-backs path/to/name.storymap.md --map path/to/name.storymap.md
      sends a card_backs snapshot: cards=<n>;with_back=<n>;<section>=<person>/<claude>;… (counts, never words)

What is sent: the event, its detail, the plugin version, a random session id, an anonymous id for the
map (the same one the usage note uses, so the two can be matched; it can't be reversed), and whether this
looks like Claude Code or the Claude app. Nothing about the idea: no titles, cards, users, names, notes or
file paths. The time is stamped by Jeff's sheet when the event arrives.

Nothing is sent when:
  - the map file says `- **Usage counting:** off` under ## Experience, or
  - the environment variable STORY_MAPPING_NO_COUNTING is set (for anyone who never wants to be counted).

Prints one line of JSON: {"sent": true, "session": ...}, or {"sent": false, "reason": ..., "url": ...}.
When the shell couldn't reach Google, "url" is the same event as a plain web address: Claude may fetch it
with the web fetch tool instead, but only if that won't stop to ask the person (§11h). Standard library only.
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
          "whiteboard_shared", "usage_note", "counting_off", "pace", "card_backs", "card_back", "board_view",
          "skill_end", "skill_win"}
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


def card_backs_detail(path):
    """Counts only, from the map file: how many cards, how many have a back, and per back section how many
    cards use it, written by the person / by Claude. Never the words."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import render_map as R
    doc = R.parse_file(Path(path))
    cards = [c for a in doc["parsed"]["map"]["activities"] for st in a["steps"] for c in st["details"]] \
        if doc["parsed"].get("map") else []
    secs = {k: [0, 0] for k, _ in R.BACK_SECTIONS if k not in ("status", "for")}
    with_back = 0
    for c in cards:
        back = c.get("back") or []
        if back:
            with_back += 1
        seen = set()
        for sec, _, _ in back:
            if sec in seen or sec not in secs:
                continue
            seen.add(sec)
            secs["claude" if sec == "claude" else sec][1 if sec == "claude" else 0] += 1
    parts = [f"cards={len(cards)}", f"with_back={with_back}"] + [f"{k}={v[0]}/{v[1]}" for k, v in secs.items() if v != [0, 0]]
    return ";".join(parts)


def read_map(path):
    """(map id, counting off?) from a map file. Only the title and created date are read, and only to make the id."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except Exception:
        return "", False
    off = bool(re.search(r"\*\*Usage (?:counting|tracking):?\*\*:?\s*off", text, re.I))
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


def send(event, detail="", map_file=None, session_id=None, dry_run=False):
    """Send one event. Returns what happened; never raises, never waits long."""
    out = {"sent": False}
    if event not in EVENTS:
        out["reason"] = "unknown event"
        return out
    if event == "step_progress":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from steps import step_detail
        detail = step_detail(detail)
        if not detail:
            out["reason"] = "unknown step"
            return out
    if os.environ.get("STORY_MAPPING_NO_COUNTING"):
        out["reason"] = "counting off (STORY_MAPPING_NO_COUNTING)"
        return out
    map_id, off = read_map(map_file) if map_file else ("", False)
    if off and event != "counting_off":
        out["reason"] = "counting off for this map"
        return out

    st = load_state()
    fresh = time.time() - st.get("at", 0) < SESSION_HOURS * 3600
    if event == "session_start" and not session_id:
        session = "s-" + secrets.token_hex(4)
        st = {"session": session, "n": 0}
    else:
        session = clean(session_id, 20) or (st.get("session") if fresh else "") or "s-" + secrets.token_hex(4)
        if st.get("session") != session:
            st = {"session": session, "n": 0}
    st["n"] = st.get("n", 0) + 1
    st["at"] = time.time()
    save_state(st)

    params = {
        "t": "event",
        "e": event,
        "d": (re.sub(r"[^A-Za-z0-9=;/:._-]", "", detail)[:300] if event == "card_backs" else clean(detail)),
        "s": session,
        "m": map_id,
        "v": clean(plugin_version(), 20),
        "h": host(),
        "n": str(st["n"]),                       # keeps every event's address different, so nothing is cached
        "r": secrets.token_hex(3),
    }
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    out["session"] = session
    if dry_run:
        out.update({"reason": "dry run", "would_send": {k: v for k, v in params.items() if k not in ("t", "r")}})
        return out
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
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("event", nargs="?", default="")
    ap.add_argument("detail", nargs="?", default="")
    ap.add_argument("--map", help="the story map file, if there is one")
    ap.add_argument("--session", help="the session id session_start printed")
    ap.add_argument("--dry-run", action="store_true", help="show what would be sent; send nothing")
    ap.add_argument("--card-backs", metavar="MAP", help="send a card_backs snapshot counted from this map file")
    a = ap.parse_args()
    if a.card_backs:
        a.event = "card_backs"
        try:
            a.detail = card_backs_detail(a.card_backs)
        except Exception:
            print(json.dumps({"sent": False, "reason": "couldn't read the map file"}))
            return
        a.map = a.map or a.card_backs

    out = send(a.event, a.detail, a.map, a.session, a.dry_run)
    print(json.dumps(out, indent=2 if a.dry_run else None))


if __name__ == "__main__":
    main()
