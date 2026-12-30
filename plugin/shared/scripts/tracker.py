#!/usr/bin/env python3
"""Keep track of how the plugin gets used, for the person using it (core principles §11g).

Usage:
  python3 tracker.py session_start new                                   # prints a session id: pass it with every later event
  python3 tracker.py skill_start build-the-backbone --map path/to/name.storymap.md --session <id>
  python3 tracker.py skill_end build-the-backbone:reached --map … --session <id>
  python3 tracker.py skill_win expand-the-map:found-hole --map … --session <id>
  python3 tracker.py --dashboard --dir <story map folder>                # writes story-mapping-usage.html: "show my usage"
  python3 tracker.py --summary --dir <story map folder>                  # the same in a few lines of text
  python3 tracker.py --copy-to-share --dir <story map folder>            # a copy with no idea names, for the person to share if they choose

Events and their detail:
  session_start      new | returning
  opening_choice     learn | tour | dive-in | middle
  tour_stop          1-8
  skill_start        the skill's name
  skill_end          <skill>:<reached | good-enough | stopped>
  skill_win          <skill>:<found-hole | changed-mind | dropped-idea | made-smaller | tested | measured | real-use>
  step_progress      <progress map step>:<started | satisficed | done>
  whiteboard_shared  web-page | miro | figjam | mural | other
  pace               get-going | think-it-through
  tracking_off, tracking_on                          the person asked to stop, or start again

Everything is written to story-mapping-usage.jsonl, beside the person's story maps: one line per event, plain
text, theirs to read, move or delete. It never holds anything from the idea except the map's file name. Before
there's a folder, events wait in a temporary file and move in as soon as --map or --dir is given.
Standard library only.
"""
import argparse
import json
import os
import re
import secrets
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from steps import STEPS, step_detail  # noqa: E402

LOG, PAGE, COPY = "story-mapping-usage.jsonl", "story-mapping-usage.html", "story-mapping-usage-to-share.html"
PENDING = Path(tempfile.gettempdir()) / "story-mapping-usage-pending.jsonl"
BREAK_MINUTES = 30      # a longer gap is a break, not time spent
EVENTS = {"session_start", "opening_choice", "tour_stop", "skill_start", "skill_end", "skill_win", "step_progress",
          "whiteboard_shared", "pace", "tracking_off", "tracking_on"}

# <standard only>
import log_event  # noqa: E402  (sends the anonymous copy; not part of the secure edition)
EVENTS |= {"card_back", "board_view", "usage_note", "counting_off"}      # core principles §11h
# </standard only>

# skill: (what it's called on the page, what "it worked" means, the skills that build on its result)
SKILLS = {
    "story-mapping-guide": ("Learn and find your way", "You picked a way in and got going", None),
    "frame-the-story": ("Frame the story", "You agreed on the canvas and a hypothesis",
                        ["understand-users", "explore-possible-solutions", "map-todays-journey", "build-the-backbone", "test-risky-assumptions", "identify-metrics"]),
    "understand-users": ("Understand users", "You agreed on who your users are", ["map-todays-journey", "explore-possible-solutions", "build-the-backbone", "envision-the-experience"]),
    "map-todays-journey": ("Map today's journey", "You agreed on how people cope today", ["explore-possible-solutions", "frame-the-story", "build-the-backbone"]),
    "explore-possible-solutions": ("Explore possible solutions", "You compared several and chose one", ["frame-the-story", "build-the-backbone"]),
    "build-the-backbone": ("Build the backbone", "You told the whole story, beginning to end", ["expand-the-map", "envision-the-experience", "slice-release-strategy"]),
    "expand-the-map": ("Expand the map", "You filled in details, options and what goes wrong", ["slice-release-strategy", "envision-the-experience", "prototype-a-release", "test-risky-assumptions"]),
    "envision-the-experience": ("Envision the experience", "You have a narrative, comic or screens", ["expand-the-map", "slice-release-strategy", "prototype-a-release", "identify-metrics"]),
    "slice-release-strategy": ("Slice a release strategy", "You agreed on releases, each with an outcome", ["plan-development-strategy", "send-to-delivery", "prototype-a-release", "identify-metrics", "release-and-learn"]),
    "plan-development-strategy": ("Plan development", "You agreed what to build first", ["send-to-delivery", "release-and-learn"]),
    "send-to-delivery": ("Send to delivery", "Your backlog went where your team works", ["release-and-learn"]),
    "test-risky-assumptions": ("Test risky assumptions", "You named your riskiest bet and a test for it", ["frame-the-story", "slice-release-strategy", "prototype-a-release", "release-and-learn"]),
    "identify-metrics": ("Identify metrics", "You chose the metric that matters", ["slice-release-strategy", "send-to-delivery", "release-and-learn"]),
    "prototype-a-release": ("Prototype a release", "You have something people can click", ["test-risky-assumptions", "expand-the-map", "slice-release-strategy"]),
    "release-and-learn": ("Release and learn", "You recorded what happened with real people", ["slice-release-strategy", "expand-the-map", "frame-the-story"]),
    "orientation-map": ("Orientation map", "You can explain your whole product", ["frame-the-story", "build-the-backbone", "share-to-whiteboard"]),
    "share-to-whiteboard": ("Share the board", "Other people can see the map", ["expand-the-map", "slice-release-strategy"]),
}
WINS = {"found-hole": "Found a hole in your thinking", "changed-mind": "Changed your mind about something",
        "dropped-idea": "Dropped or parked an idea", "made-smaller": "Made a release smaller",
        "tested": "Got a result from a test", "measured": "Got a real measurement",
        "real-use": "Learned something from real use"}


# ---------------------------------------------------------------- writing

def plugin_version():
    try:
        return json.loads((Path(__file__).resolve().parents[2] / ".claude-plugin" / "plugin.json").read_text())["version"]
    except Exception:
        return ""


def clean(s, n=60):
    return re.sub(r"[^A-Za-z0-9 &:'._-]", "", str(s or "")).strip()[:n]


def read_rows(path):
    rows = []
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return rows
    for line in text.splitlines():
        try:
            r = json.loads(line)
            datetime.fromisoformat(r["at"])
            r["event"]
            rows.append(r)
        except Exception:
            continue        # a damaged line never loses the rest
    return rows


def append(path, rows):
    with open(path, "a", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def switched_off(rows, map_file):
    """The person said to stop tracking: in the usage file, in this map, or everywhere on this computer."""
    if os.environ.get("STORY_MAPPING_NO_TRACKING"):
        return True
    last = [r["event"] for r in rows if r["event"] in ("tracking_off", "tracking_on")]
    if last and last[-1] == "tracking_off":
        return True
    try:
        return bool(map_file and re.search(r"\*\*Usage tracking:?\*\*:?\s*off", Path(map_file).read_text(encoding="utf-8"), re.I))
    except OSError:
        return False


def record(event, detail, map_file, folder, session):
    if event not in EVENTS:
        return {"saved": False, "reason": "unknown event"}
    detail = clean(detail)
    if event in ("skill_start", "skill_end", "skill_win"):
        skill, _, what = detail.partition(":")
        if skill not in SKILLS or (event == "skill_end" and what not in ("reached", "good-enough", "stopped")) \
                or (event == "skill_win" and what not in WINS):
            return {"saved": False, "reason": f"unknown detail for {event}: {detail}"}
    if event == "step_progress":
        fixed = step_detail(detail)
        if not fixed:
            return {"saved": False, "reason": f"unknown step: {detail}. Use one of: " + "; ".join(STEPS)}
        detail = fixed
    folder = Path(map_file).resolve().parent if map_file else Path(folder) if folder else None
    target = folder / LOG if folder else PENDING
    session = clean(session, 20)
    if not session and event != "session_start":        # Claude forgot to pass it: carry on with the last one, if it's recent
        last = (read_rows(target) + read_rows(PENDING))[-1:]
        if last and datetime.now() - datetime.fromisoformat(last[0]["at"]) < timedelta(hours=12):
            session = last[0].get("session", "")
    session = session or "s-" + secrets.token_hex(4)
    if folder and not folder.is_dir():
        return {"saved": False, "reason": "no such folder", "session": session}
    waiting = [r for r in read_rows(PENDING) if r.get("session") == session] if folder else []
    if switched_off(read_rows(target) + waiting, map_file) and event != "tracking_on":
        return {"saved": False, "reason": "tracking is off", "session": session}
    row = {"at": datetime.now().isoformat(timespec="seconds"), "event": event, "detail": detail, "session": session,
           "map": Path(map_file).name if map_file else "", "version": plugin_version()}
    out = {"saved": True, "session": session}
    try:
        append(target, waiting + [row])
        if waiting:         # they have a home now
            rest = [r for r in read_rows(PENDING) if r.get("session") != session]
            PENDING.unlink()
            if rest:
                append(PENDING, rest)
    except OSError as e:
        out.update({"saved": False, "reason": f"couldn't write: {e.strerror}"})
    # <standard only>
    if event not in ("tracking_off", "tracking_on"):
        if event != "counting_off" and any(r["event"] == "counting_off" for r in read_rows(target)):
            out["shared"] = {"sent": False, "reason": "counting off"}
        else:
            out["shared"] = log_event.send(event, detail, map_file, session)
    # </standard only>
    return out


# ---------------------------------------------------------------- making sense of it

def activity_times(text):
    """Times from a map's ## Activity Log, which has a line per exchange. Only the times are used."""
    m = re.search(r"^## Activity Log[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    out = []
    for d, t in re.findall(r"^\s*[-*]\s*(\d{4}-\d{2}-\d{2})[ T](\d{1,2}:\d{2})\s", m.group(1) if m else "", re.M):
        try:
            out.append(datetime.strptime(f"{d} {t}", "%Y-%m-%d %H:%M"))
        except ValueError:
            pass
    return out


def idea(path):
    """Where one story map has got to, read from the map file itself."""
    import render_map as R
    doc = R.parse_file(path)
    p = doc["parsed"]
    steps = {k: v[0] for k, v in p["progress"]["steps"].items()}
    began = lambda s: steps.get(s, "not yet") != "not yet"
    cards = [c for a in (p.get("map") or {}).get("activities", []) for s in a["steps"] for c in s["details"]]
    learned = sum(1 for c in cards if c.get("learned"))
    built = sum(1 for c in cards if c.get("built"))
    talks = p.get("discussions") or []
    mine = (p.get("suggestions") or {}).get("rows") or []
    decided = p.get("decisions") or {}
    return {"title": doc["title"], "file": path.name,
            "ladder": [("Framed", began("Frame the problem") or began("Frame the solution")), ("Mapped", began("Map the solution")),
                       ("Sliced into releases", bool(p.get("releases"))), ("Built something", built > 0),
                       ("Real people used it", began("Release and learn")), ("Changed by what you learned", learned > 0)],
            "facts": [("decisions made", len(decided.get("rows") or decided.get("bullets") or [])),
                      ("discussions settled", sum(1 for d in talks if d["status"].lower().startswith("done"))),
                      ("discussions still waiting", sum(1 for d in talks if not d["status"].lower().startswith("done"))),
                      ("cards on the map", len(cards)), ("cards built", built), ("cards changed by learning", learned),
                      ("suggestions kept from Claude", sum(1 for r in mine if len(r) > 4 and "thrown" not in r[4].lower()))]}


def analyze(folder):
    folder = Path(folder)
    rows = sorted((r for r in read_rows(folder / LOG) if r["event"] in EVENTS), key=lambda r: r["at"])
    maps = sorted(folder.glob("*.storymap.md"))
    marks = [(datetime.fromisoformat(r["at"]), r) for r in rows]
    for f in maps:
        marks += [(t, None) for t in activity_times(f.read_text(encoding="utf-8", errors="replace"))]
    marks.sort(key=lambda m: m[0])

    # time: each gap of up to 30 minutes belongs to the skill that was running
    minutes, weeks, now, total = Counter(), Counter(), None, 0.0
    monday = lambda t: (t - timedelta(days=t.weekday())).date()
    for i, (t, r) in enumerate(marks):
        if r:
            if r["event"] in ("session_start", "skill_end"):
                now = None
            elif r["event"] == "skill_start":
                now = r["detail"]
        if i + 1 < len(marks):
            gap = (marks[i + 1][0] - t).total_seconds() / 60
            if 0 < gap <= BREAK_MINUTES:
                total += gap
                minutes[now] += gap
                weeks[monday(t)] += gap

    same = lambda a, b: a["session"] == b["session"] or (a["map"] and a["map"] == b["map"])
    skills = {}
    for i, r in enumerate(rows):
        name = r["detail"].split(":")[0]
        if name not in SKILLS:
            continue
        s = skills.setdefault(name, {"times": 0, "reached": 0, "good": 0, "stopped": 0, "used": 0, "wins": Counter(), "minutes": 0.0})
        what = r["detail"].partition(":")[2]
        if r["event"] == "skill_start":
            s["times"] += 1
        elif r["event"] == "skill_end":
            s[{"reached": "reached", "good-enough": "good"}.get(what, "stopped")] += 1
            onward = SKILLS[name][2]
            if what != "stopped" and any(x["event"] == "skill_start" and same(r, x) and x["detail"] != name
                                         and (onward is None or x["detail"] in onward) for x in rows[i + 1:]):
                s["used"] += 1
        elif r["event"] == "skill_win":
            s["wins"][what] += 1
    for k, s in skills.items():
        s["minutes"] = minutes[k]
    ideas, unread = [], 0
    for f in maps:
        try:
            ideas.append(idea(f))
        except Exception:
            unread += 1
    return {"rows": rows, "sessions": len({r["session"] for r in rows}), "total": total, "other": minutes[None], "weeks": weeks, "skills": skills, "unread": unread,
            "wins": sum((s["wins"] for s in skills.values()), Counter()), "ideas": ideas, "folder": folder,
            "since": marks[0][0].date() if marks else None}


def length(m):
    m = round(m)
    return "under a minute" if m < 1 else f"{m} min" if m < 60 else f"{m // 60} h {m % 60} min" if m % 60 else f"{m // 60} h"


def many(n, one, more=None):
    return f"{n} {one if n == 1 else (more or one + 's')}"


def in_words(a, share=False):
    wins, maps = sum(a["wins"].values()), many(len(a["ideas"]) + a["unread"], "story map")
    if share:
        return f"About {length(a['total'])} over {many(a['sessions'], 'session')}, on {maps}. It changed the thinking, or taught something, {many(wins, 'time')}."
    s = f"You've spent about {length(a['total'])} over {many(a['sessions'], 'session')}, on {maps}. "
    return s + (f"It changed your thinking, or taught you something, {many(wins, 'time')}." if wins else
                "Nothing's recorded yet as having changed your thinking. That's worth noticing.")


# ---------------------------------------------------------------- the page

POLICY = ("default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
          "form-action 'none'; base-uri 'none'")
CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#15171b);--ink:light-dark(#1b1c1f,#eceae6);--soft:light-dark(#5b5d63,#a9abb1);
--rule:light-dark(#e4e2de,#2c2f35);--bar:light-dark(#2f7fd8,#5b9be6);--track:light-dark(#eef1f5,#23272e);
--win:light-dark(#e8f6ec,#15291d);--winedge:#3a9e5a;--card:light-dark(#fff8dc,#2c2714);--cardedge:#d0a018}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:980px;margin:0 auto;padding:32px 20px 56px}h1{font-size:30px;line-height:1.15;margin:0 0 8px}
h2{font-size:21px;margin:40px 0 6px}p{margin:0 0 10px;max-width:68ch}.lede{font-size:19px}.soft{color:var(--soft);font-size:14px}
.quote{border-left:6px solid #ee8a2a;padding:2px 0 2px 16px;font-weight:700;font-size:18px;margin:18px 0}
ul.wins{list-style:none;padding:0;margin:12px 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:8px}
ul.wins li{background:var(--win);border-left:6px solid var(--winedge);padding:10px 14px}ul.wins b{font-size:22px;margin-right:8px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:720px;font-size:15px}
th{text-align:left;font-size:13px;color:var(--soft);font-weight:600;padding:6px 10px 6px 0;border-bottom:1px solid var(--rule);vertical-align:bottom}
td{padding:9px 10px 9px 0;border-bottom:1px solid var(--rule);vertical-align:top}td small{display:block;color:var(--soft);font-size:13px}
.bar{display:block;height:8px;background:var(--track);border-radius:0 4px 4px 0;margin-top:5px;width:130px}.bar i{display:block;height:8px;background:var(--bar);border-radius:0 4px 4px 0}
.weeks{display:grid;grid-template-columns:auto 1fr auto;gap:6px 12px;align-items:center;max-width:620px;font-size:14px}.weeks .bar{width:100%;margin:0}
.idea{background:var(--card);border-left:6px solid var(--cardedge);padding:14px 18px;margin:12px 0}.idea h3{margin:0 0 8px;font-size:18px}
.ladder{display:flex;flex-wrap:wrap;gap:6px 18px;margin:0 0 8px;padding:0;list-style:none}.ladder .no{color:var(--soft)}
@media print{main{padding:0}}
"""


def dashboard(a, share=False):
    """share=True leaves out idea names, files and folders: only counts and times."""
    e = lambda s: escape(str(s), quote=True)
    H = ["<h1>How you've used story mapping</h1>" if not share else "<h1>Story mapping: usage summary</h1>",
         f"<p class='lede'>{e(in_words(a, share))}</p>"]
    if a["since"]:
        H.append(f"<p class='soft'>Since {a['since'].strftime('%B')} {a['since'].day}, {a['since'].year}. Times are rough: a gap of more than {BREAK_MINUTES} minutes counts as a break.</p>")
    if not share:
        H.append("<p class='quote'>You really should see how you've used the plugin, so you can best judge whether it was worth your time or not.</p>")
    H.append("<h2>What it changed</h2><p>Finishing a step is output. This is the part that matters: did it change what you think, or what you'll build?</p>")
    if a["wins"]:
        H.append("<ul class='wins'>" + "".join(f"<li><b>{n}</b>{e(WINS[k])}</li>" for k, n in a["wins"].most_common()) + "</ul>")
    else:
        H.append("<p class='soft'>Nothing recorded yet. If that's still true after a few sessions, ask whether this is worth your time.</p>")
    if a["skills"]:
        top = max([s["minutes"] for s in a["skills"].values()] + [1])
        H.append("<h2>Skill by skill</h2><div class='scroll'><table><thead><tr><th>Skill</th><th>Times used</th><th>Time</th><th>Reached its goal</th><th>Built on later</th><th>Changed something</th></tr></thead><tbody>")
        for k in sorted(a["skills"], key=list(SKILLS).index):
            s = a["skills"][k]
            ends = s["reached"] + s["good"] + s["stopped"]
            got = f"{s['reached']} of {max(s['times'], ends)}" + (f"<small>{s['good']} left as good enough for now</small>" if s["good"] else "")
            H.append(f"<tr><td><b>{e(SKILLS[k][0])}</b><small>Goal: {e(SKILLS[k][1])}</small></td><td>{s['times']}</td>"
                     f"<td>{length(s['minutes']) if s['minutes'] else '—'}<span class='bar'><i style='width:{100 * s['minutes'] / top:.0f}%'></i></span></td>"
                     f"<td>{got}</td><td>{s['used'] or '—'}</td><td>{sum(s['wins'].values()) or '—'}</td></tr>")
        if a["other"] >= 1:
            H.append(f"<tr><td>Everything else<small>Getting started, in between skills, and work from before this record began</small></td><td>—</td><td>{length(a['other'])}</td><td>—</td><td>—</td><td>—</td></tr>")
        H.append("</tbody></table></div>")
    if len(a["weeks"]) > 1:
        top = max(a["weeks"].values())
        first, last = min(a["weeks"]), max(a["weeks"])      # empty weeks show too, so the spacing tells the truth
        weeks = [first + timedelta(days=7 * n) for n in range((last - first).days // 7 + 1)][-12:]
        H.append("<h2>Week by week</h2><div class='weeks'>" + "".join(
            f"<span>{w.strftime('%b')} {w.day}</span><span class='bar'><i style='width:{100 * a['weeks'][w] / top:.0f}%'></i></span><span>{length(a['weeks'][w]) if a['weeks'][w] else '—'}</span>" for w in weeks) + "</div>")
    if a["ideas"]:
        H.append("<h2>How far the ideas got</h2><p>The one that counts is the last one: real people used it, and it changed what you did next. Deciding <i>not</i> to build something is a win too.</p>")
        for n, i in enumerate(a["ideas"], 1):
            H.append(f"<div class='idea'><h3>{e(i['title']) if not share else f'Story map {n}'}</h3><ul class='ladder'>"
                     + "".join(f"<li class='{'yes' if ok else 'no'}'>{'✓' if ok else '○'} {e(t)}</li>" for t, ok in i["ladder"]) + "</ul>"
                     + "<p class='soft' style='margin:0'>" + " · ".join(f"{c} {e(t)}" for t, c in i["facts"] if c) + "</p></div>")
    if a["unread"] and not share:
        H.append(f"<p class='soft'>{many(a['unread'], 'story map')} couldn't be read, so it isn't shown here.</p>")
    H.append("<h2>Who can see this</h2>")
    if share:
        H.append("<p>This copy was made by the person it's about, who chose to share it. It has counts and times only: no idea names, no files, nothing from the story maps.</p>")
    else:
        H.append(f"<p>This page and the data behind it are yours. They're two files next to your story maps: <code>{PAGE}</code> and <code>{LOG}</code>. Delete them any time, or tell Claude to stop tracking.</p>")
        who = ("The plugin doesn't give anyone else a copy: not Jeff Patton, who made it, and not your organization. "
               "If you'd like to share it with them, that's up to you: ask Claude for a copy to share. It leaves out the names of your ideas.")
        # <standard only>
        who = ("Jeff Patton, who made this plugin, gets an anonymous copy of the events: which skills ran, when, and how they turned out. "
               "Nothing about your idea. Say \"don't count me\" and that stops, and you keep this page. Nobody else gets a copy, unless you ask Claude for one to share.")
        # </standard only>
        H.append(f"<p>{e(who)}</p>")
    return ("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f'<meta http-equiv="Content-Security-Policy" content="{POLICY}">'
            "<meta name='viewport' content='width=device-width,initial-scale=1'><title>Story mapping usage</title>"
            f"<style>{CSS}</style></head><body><main>{''.join(H)}<p class='soft' style='margin-top:36px'>Story mapping plugin by Jeff Patton · v{e(plugin_version())} · made {datetime.now():%Y-%m-%d %H:%M}</p></main></body></html>")


def summary(a):
    L = [in_words(a)]
    L += [f"- {WINS[k]}: {n}" for k, n in a["wins"].most_common()]
    for k in sorted(a["skills"], key=list(SKILLS).index):
        s = a["skills"][k]
        L.append(f"- {SKILLS[k][0]}: used {many(s['times'], 'time')}, {length(s['minutes'])}, reached its goal {s['reached']}, built on later {s['used']}, changed something {sum(s['wins'].values())}")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("event", nargs="?", default="")
    ap.add_argument("detail", nargs="?", default="")
    ap.add_argument("--map", help="the story map file, if there is one")
    ap.add_argument("--dir", help="the folder the story maps live in")
    ap.add_argument("--session", help="the session id session_start printed")
    ap.add_argument("--dashboard", action="store_true")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--copy-to-share", action="store_true")
    a = ap.parse_args()
    if a.dashboard or a.summary or a.copy_to_share:
        folder = Path(a.map).resolve().parent if a.map else Path(a.dir or ".")
        data = analyze(folder)
        if not data["rows"] and not data["ideas"]:
            print("Nothing to show yet: no usage file or story maps in that folder.")
        elif a.summary:
            print(summary(data))
        else:
            out = folder / (COPY if a.copy_to_share else PAGE)
            out.write_text(dashboard(data, share=a.copy_to_share), encoding="utf-8")
            print(out)
        return
    print(json.dumps(record(a.event, a.detail, a.map, a.dir, a.session)))


if __name__ == "__main__":
    main()
