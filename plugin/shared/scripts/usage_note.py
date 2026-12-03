#!/usr/bin/env python3
"""Build the opt-in usage note for Jeff from a story map file (core principles §11d).

Usage:
  python3 usage_note.py path/to/name.storymap.md            # prints the note (readable) and the link
  python3 usage_note.py path/to/name.storymap.md --json     # prints the note as JSON
  python3 usage_note.py --tour-stop 8 --tour-rating 5 --tour-tried map,slice --tour-next "find an idea"
                                                            # a note about the tour alone (no map file yet)

The note is anonymous and contains no content from the idea: no titles, cards, users, names or notes.
Only which steps and skills were used, how far along they are, and how often they came back.
Nothing is sent by this script. The person opens the link, reads the note, and decides whether to send it.
Standard library only.
"""
import argparse
import base64
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_map as R  # noqa: E402

PAGE = "https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/usage/"
SKILLS = ["story-mapping-guide", "frame-the-story", "understand-users", "map-todays-journey", "build-the-backbone",
          "expand-the-map", "envision-the-experience", "slice-release-strategy", "plan-development-strategy",
          "send-to-delivery", "test-risky-assumptions", "identify-metrics", "prototype-a-release", "release-and-learn",
          "orientation-map", "share-to-whiteboard"]
OLD_NAMES = {"tell-the-narrative": "envision-the-experience", "visualize-the-experience": "envision-the-experience",
             "instrument-metrics": "identify-metrics"}


BREAK_MINUTES = 30   # a gap longer than this between events is a break, not time in the step (core principles §11e)


def activity(raw):
    """## Activity Log → ({step: active minutes}, {step: times satisficed}). Nothing about the idea is read."""
    events = []
    for line in (raw or "").splitlines():
        m = re.match(r"^\s*[-*]\s*(\d{4}-\d{2}-\d{2})[ T](\d{1,2}:\d{2})\s*[·|—-]\s*(.+?)\s*[·|—-]\s*(.+?)\s*$", line)
        if not m:
            continue
        try:
            t = datetime.strptime(f"{m.group(1)} {m.group(2)}", "%Y-%m-%d %H:%M")
        except ValueError:
            continue
        step = R._step_key(m.group(3))
        if step == "Frame your idea":        # older files: framing was one step
            step = "Frame the problem"
        if step:
            events.append((t, step, m.group(4).strip().lower()))
    events.sort(key=lambda e: e[0])
    minutes, satisficed = {}, {}
    for i, (t, step, ev) in enumerate(events):
        if "satisfic" in ev:
            satisficed[step] = satisficed.get(step, 0) + 1
        if i + 1 < len(events) and "end of session" not in ev:
            gap = (events[i + 1][0] - t).total_seconds() / 60
            if 0 < gap <= BREAK_MINUTES:
                minutes[step] = minutes.get(step, 0) + gap
    return {k: round(v) for k, v in minutes.items() if round(v) > 0}, satisficed


def build_note(path):
    path = Path(path)
    doc = R.parse_file(path)
    p, meta = doc["parsed"], doc["meta"]
    log = p.get("changelog") or []
    dates = sorted({m.group(0) for line in log for m in [re.match(r"\d{4}-\d{2}-\d{2}", line)] if m})
    used = []
    for line in log:
        for name in re.findall(r"\(([a-z-]+)\)", line):
            name = OLD_NAMES.get(name, name)
            if name in SKILLS and name not in used:
                used.append(name)
    board = ""
    for line in p.get("experience") or []:
        m = re.match(r"\*\*Board:?\*\*:?\s*(.+)", line)
        if m:
            board = m.group(1).strip()
    if any(x in board.lower() for x in ("whiteboard",)):
        board = "Claude Whiteboard"
    elif any(x in board.lower() for x in ("web", "html")):
        board = "web page"
    elif any(x in board.lower() for x in ("miro", "figjam", "mural")):
        board = next(x for x in ("Miro", "FigJam", "Mural") if x.lower() in board.lower())
    elif board:
        board = "other"
    pr = p["progress"]
    acts = (p.get("map") or {}).get("activities") or []
    cards = [c for a in acts for s in a["steps"] for c in s["details"]]
    ideas = len(list(path.parent.glob("*.storymap.md")))
    claude_builds = any(c.get("built") for c in cards) or bool(p.get("build_history"))
    minutes, satisficed = activity(doc["raw"].get("Activity Log", ""))
    note = {
        "v": 2,
        "plugin": R.plugin_version() or "",
        # an anonymous id for this idea, so several notes about the same idea can be told apart; it can't be reversed
        "idea": hashlib.sha256((str(meta.get("created", "")) + doc["title"]).encode()).hexdigest()[:10],
        "started": meta.get("created") or (dates[0] if dates else ""),
        "last": meta.get("updated") or (dates[-1] if dates else ""),
        "working_days": len(dates),
        "ideas_in_folder": ideas,
        "now": pr["now"],
        "steps": {k: pr["steps"][k][0] for k in R.TIMELINE + R.ANYTIME},
        "skills_used": used,
        "board": board,
        "map_size": {"activities": len(acts), "steps": sum(len(a["steps"]) for a in acts), "details": len(cards)},
        "releases": len(p.get("releases") or []),
        "built_with_claude": claude_builds,
        "discussions_waiting": sum(1 for d in p.get("discussions") or [] if not d["status"].lower().startswith("done")),
        # roughly how long they spent in each step (active minutes; gaps over 30 minutes are breaks), and how often they satisficed
        "step_minutes": {k: minutes[k] for k in R.TIMELINE + R.ANYTIME if k in minutes},
        "satisficed": {k: satisficed[k] for k in R.TIMELINE + R.ANYTIME if k in satisficed},
    }
    return note


def tour_part(a):
    """What happened on the tour (references/tour.md in story-mapping-guide). Nothing about anyone's idea."""
    if a.tour_stop is None and a.tour_rating is None and not a.tour_tried and not a.tour_next:
        return None
    t = {"taken": True}
    if a.tour_stop is not None:
        t["last_stop"] = max(0, min(8, a.tour_stop))
    if a.tour_rating is not None:
        t["rating"] = max(1, min(5, a.tour_rating))
    if a.tour_tried:
        t["tried"] = [x.strip() for x in a.tour_tried.split(",") if x.strip() in ("map", "slice")]
    if a.tour_next:
        t["next"] = a.tour_next.strip()[:40]
    return t


def link(note):
    raw = json.dumps(note, separators=(",", ":")).encode()
    return PAGE + "#n=" + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def tour_text(t):
    bits = [f"reached stop {t['last_stop']} of 8" if "last_stop" in t else "taken"]
    if "rating" in t:
        bits.append(f"rating {'1–2' if t['rating'] <= 2 else t['rating']}")
    if t.get("tried"):
        bits.append("tried " + " and ".join({"map": "the mapping exercise", "slice": "the slicing exercise"}[x] for x in t["tried"]))
    if t.get("next"):
        bits.append("then chose: " + t["next"])
    return " · ".join(bits)


def readable(note):
    st = note.get("steps", {})
    lines = [
        f"Plugin version: {note['plugin']}",
        f"Started {note['started']}, last worked on {note['last']} ({note['working_days']} working days)",
        f"Story maps in this folder: {note['ideas_in_folder']}",
        f"Where you are: {note['now']}",
        "Steps: " + ", ".join(f"{k} ({v})" for k, v in st.items()),
        "Skills used: " + (", ".join(note["skills_used"]) or "none recorded"),
        f"Board: {note['board'] or 'not recorded'}",
        f"Map size: {note['map_size']['activities']} activities, {note['map_size']['steps']} steps, {note['map_size']['details']} details",
        f"Releases planned: {note['releases']} · Built with Claude: {'yes' if note['built_with_claude'] else 'no'}",
        f"Discussions still waiting: {note['discussions_waiting']}",
        "Time per step (active minutes, roughly): " + (", ".join(f"{k} {v} min" for k, v in note["step_minutes"].items()) or "not recorded"),
        "Times you satisficed (good enough for now): " + (", ".join(f"{k} {v}" for k, v in note["satisficed"].items()) or "none"),
    ] if "steps" in note else [f"Plugin version: {note['plugin']}"]
    if note.get("tour"):
        lines.append("The tour: " + tour_text(note["tour"]))
    return "\n".join("- " + l for l in lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--tour-stop", type=int, help="the last tour stop reached, 0-8")
    ap.add_argument("--tour-rating", type=int, help="their 1-5 rating of the tour (1 for the 1-2 button)")
    ap.add_argument("--tour-tried", help="the Try this exercises they did: map, slice")
    ap.add_argument("--tour-next", help="what they chose at the end: own idea, start in the middle, find an idea, stop for now")
    a = ap.parse_args()
    tour = tour_part(a)
    if not a.file and not tour:
        ap.error("give a story map file, or --tour-… details for a tour-only note")
    note = build_note(a.file) if a.file else {"v": 2, "plugin": R.plugin_version() or ""}
    if tour:
        note["tour"] = tour
    if a.json:
        print(json.dumps(note, indent=2))
        return
    print(readable(note))
    print()
    print(link(note))


if __name__ == "__main__":
    main()
