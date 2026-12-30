#!/usr/bin/env python3
"""Render a .storymap.md file as a self-contained HTML view (or JSON).

Usage:
  python3 render_map.py path/to/name.storymap.md            # writes name.storymap.html beside it
  python3 render_map.py path/to/name.storymap.md -o out.html
  python3 render_map.py path/to/name.storymap.md --json     # prints parsed structure as JSON

The Markdown file is the master copy. This view is regenerated whenever the map changes.
Standard library only.
"""
import argparse
import base64
import hashlib
import html
import json
import mimetypes
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import jeff_figures as JF   # Jeff's house pen style (shared/pen-style.md)
except Exception:  # pragma: no cover
    JF = None

TAG_RE = re.compile(r"\[([^\[\]]+)\]")
RELEASE_RE = re.compile(r"^R\d+$", re.I)
JOURNEY_KINDS = ("pain", "joy", "question", "context", "workaround", "idea")
DEV_PHASES = ("opening", "mid", "end")
KNOWN_SECTIONS = {
    "Source Material", "Big Story", "Users", "Other Context", "Today's Journey", "Story Map", "Orientation Map",
    "Releases", "Development Strategy", "Open Questions & Holes", "Discussions We Still Need to Have", "Decisions",
    "Assumptions & Evidence", "Confidence Log", "Risks & Tests", "Measures", "Narrative", "Experience",
    "Delivery", "Change Log", "Build History", "Claude's Suggestions", "Where We Stopped", "Activity Log", "Progress",
}

# Epic canvas boxes: key, title, matching keywords (lowercase), zone
CANVAS_BOXES = [
    ("users", "Users & Customers", ["users & customers", "customers & users", "users and customers", "customers"], "problem"),
    ("problems", "Problems", ["problems", "problem"], "problem"),
    ("today", "Solutions Today", ["solutions today", "solution today"], "problem"),
    ("challenges", "Business Challenges", ["business challenges", "business challenge"], "problem"),
    ("solution", "Solution Idea", ["solution idea", "solution ideas", "solution"], "solution"),
    ("budget", "Budget", ["budget"], "solution"),
    ("value", "What Will Users Do To Get Value?", ["what will users do", "what users will do", "user value"], "value"),
    ("adoption", "Adoption Strategy", ["adoption"], "value"),
    ("metrics", "User Metrics", ["user metrics", "metrics"], "value"),
    ("impact", "Business Impact", ["business impact", "business benefit"], "value"),
]


# ---------------------------------------------------------------- parsing helpers

def split_front_matter(text):
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.split("#", 1)[0].strip()
            text = text[end + 4:]
    return meta, text


def split_sections(text, level):
    """Split on headings of exactly `level` #'s. Returns list of (title, body)."""
    prefix = "#" * level + " "
    out, title, buf = [], None, []
    for line in text.splitlines():
        if line.startswith(prefix) and not line.startswith(prefix + "#"):
            if title is not None or any(l.strip() for l in buf):
                out.append((title, "\n".join(buf)))
            title, buf = line[len(prefix):].strip(), []
        else:
            buf.append(line)
    if title is not None or any(l.strip() for l in buf):
        out.append((title, "\n".join(buf)))
    return out


def parse_bullets(body):
    """Top-level bullets. An indented sub-bullet stays with the bullet above it as a list line ("\n- …"),
    so a field's value can be a short title followed by a real list (house style: lists, not long paragraphs)."""
    items = []
    for line in body.splitlines():
        s = line.strip()
        indented = len(line) - len(line.lstrip()) >= 2
        m = re.match(r"^[-*]\s+(.*)$", s)
        if m and indented and items:
            items[-1] += "\n- " + m.group(1).strip()
        elif m:
            items.append(m.group(1).strip())
        elif s and not s.startswith("|") and not s.startswith(">"):
            if items:
                items[-1] += ("\n" if "\n" in items[-1] or indented else " ") + s
            else:
                items.append(s)
    return items


def parse_fields(body):
    """Bullets of the form '**Label:** value' -> ordered list of (label, value), plus loose bullets."""
    fields, loose = [], []
    for item in parse_bullets(body):
        m = re.match(r"^\*\*(.+?):?\*\*:?\s*(.*)$", item, re.S)
        if m:
            fields.append((m.group(1).strip().rstrip(":"), m.group(2).strip()))
        else:
            loose.append(item)
    return fields, loose


def field(fields, *names):
    for label, value in fields:
        if label.lower() in [n.lower() for n in names]:
            return value
    return ""


def parse_table(body):
    rows = [l.strip() for l in body.splitlines() if l.strip().startswith("|")]
    if len(rows) < 2:
        return None
    split = lambda r: [c.strip() for c in r.strip("|").split("|")]
    header = split(rows[0])
    data = [split(r) for r in rows[2:] if any(c for c in split(r))]
    return {"header": header, "rows": data}


STATUS_TAG_RE = re.compile(r"^(built|added|learned|S\d+)\b\s*(.*)$", re.I)
FOR_TAG_RE = re.compile(r"^for\s*:\s*(.+)$", re.I)


def parse_card(text):
    """A map card. Tags in [brackets]; [built <date>], [added] and [S#] are status tags, never drawn as badges."""
    tags = [t.strip() for t in TAG_RE.findall(text)]
    clean = TAG_RE.sub("", text).strip()
    kind = None
    m = re.match(r"^(%s)\s*:\s*(.*)$" % "|".join(JOURNEY_KINDS), clean, re.I)
    if m:
        kind, clean = m.group(1).lower(), m.group(2).strip()
    built = added = learned = None
    suggestion = ""
    shown, for_users = [], []
    for t in tags:
        fm = FOR_TAG_RE.match(t)
        if fm:   # [for: Invited Participant] or [for: Coach, Product Leader]: who the card is for, drawn as a name label
            for_users += [x.strip() for x in re.split(r"\s*(?:,|&|\+)\s*", fm.group(1)) if x.strip()]
            continue
        sm = STATUS_TAG_RE.match(t)
        if not sm:
            shown.append(t)
            continue
        word = sm.group(1).lower()
        if word == "built":
            built = sm.group(2).strip() or "yes"
        elif word == "added":
            added = sm.group(2).strip() or "yes"
        elif word == "learned":
            learned = sm.group(2).strip() or "yes"
        else:
            suggestion = sm.group(1).upper()
    releases = [t.upper() for t in shown if RELEASE_RE.match(t)]
    level = next((t.lower() for t in shown if t.lower() in ("good", "better", "best", "recover")), "")
    return {"text": clean, "tags": shown, "releases": releases, "kind": kind, "level": level,
            "built": built, "added": added, "learned": learned, "suggestion": suggestion, "for": for_users, "back": []}


# The back of the card (v0.16.0): indented lines under a card, "section: text".
BACK_SECTIONS = [("status", "Status"), ("for", "For"), ("why", "Why they'd want to"), ("looks", "Looks like"),
                 ("build", "Build notes"), ("risk", "Risks & questions"), ("sketch", "Sketches"), ("metrics", "Metrics"),
                 ("learned", "What we learned"), ("notes", "Notes"), ("ticket", "Ticket"), ("claude", "Claude's notes")]
BACK_ALIASES = {"why": "why", "looks like": "looks", "looks": "looks", "screen": "looks", "build": "build", "build notes": "build",
                "risk": "risk", "risks": "risk", "question": "risk", "questions": "risk", "sketch": "sketch", "sketches": "sketch",
                "metrics": "metrics", "metric": "metrics", "learned": "learned", "what we learned": "learned", "note": "notes",
                "notes": "notes", "ticket": "ticket", "claude": "claude", "claude's notes": "claude"}


def parse_back_line(text):
    """'why: …' -> ('why', '…', None); 'claude (2026-12-15): …' -> ('claude', '…', '2026-12-15'); else a note."""
    m = re.match(r"^([A-Za-z' ]+?)\s*(?:\(([^)]*)\))?\s*:\s*(.*)$", text)
    if m and m.group(1).strip().lower() in BACK_ALIASES:
        return (BACK_ALIASES[m.group(1).strip().lower()], m.group(3).strip(), (m.group(2) or "").strip() or None)
    return ("notes", text.strip(), None)


def parse_map(body):
    result = {"intro": [], "activities": []}
    act = step = None
    for raw in body.splitlines():
        line = raw.rstrip()
        if line.startswith("### "):
            title = re.sub(r"^Activity:\s*", "", line[4:].strip(), flags=re.I)
            who = ""
            parts = re.split(r"\s+[—–]\s+|\s+--\s+", title, maxsplit=1)
            if len(parts) == 2:
                title, who = parts
            act = {"title": title.strip(), "who": who.strip(), "steps": []}
            step = None
            result["activities"].append(act)
        elif line.startswith("#### "):
            title = re.sub(r"^Step:\s*", "", line[5:].strip(), flags=re.I)
            step = {"title": title, "details": []}
            if act is None:
                act = {"title": "", "who": "", "steps": []}
                result["activities"].append(act)
            act["steps"].append(step)
        elif re.match(r"^\s*[-*]\s+", line):
            item = re.sub(r"^\s*[-*]\s+", "", line)
            indented = len(line) - len(line.lstrip()) >= 2
            if step is not None and indented and step["details"]:
                step["details"][-1]["back"].append(parse_back_line(item))   # the back of the card
            elif step is not None:
                step["details"].append(parse_card(item))
            else:
                result["intro"].append(item)
        elif line.strip() and step is None and not line.strip().startswith(">"):
            result["intro"].append(line.strip())
    return result


def parse_canvas(body):
    fields, loose = parse_fields(body)
    boxes = {}
    for label, value in fields:
        l = label.lower()
        for key, _title, keys, _zone in CANVAS_BOXES:
            if key in boxes:
                continue
            if any(l == k or l.startswith(k) for k in keys):
                boxes[key] = value
                break
    return {"boxes": boxes, "loose": loose}


def _hyp_verb(text):
    """The words between [user] and [problem], exactly as written ("has", "have", "are", "keep running into"…)."""
    m = re.search(r"\[[^\[\]]+\]\s*([^\[\]]*?)\s*\[", text)
    return (m.group(1).strip() if m else "") or "have"


def parse_hypothesis(body):
    lines = [l.strip() for l in body.splitlines() if l.strip() and not l.strip().startswith(">")]
    text = " ".join(lines)
    brackets = re.findall(r"\[([^\[\]]+)\]", text)
    if len(brackets) >= 5:
        return {"kind": "full", "parts": {"user": brackets[0], "problem": brackets[1], "solution": brackets[2],
                          "outcome": brackets[3], "impact": brackets[4]},
                "verb": _hyp_verb(text), "text": text}
    if len(brackets) >= 3 and re.search(r"if we solve", text, re.I):
        # the problem hypothesis: We believe [these people] [have this problem], and if we solve it,
        # it will result in [this business impact]
        return {"kind": "problem", "parts": {"user": brackets[0], "problem": brackets[1], "impact": brackets[2]},
                "verb": _hyp_verb(text), "text": text}
    return {"parts": None, "text": text}


def hyp_label(title):
    """Who a hypothesis is for, from its heading: "Coaches' Hypothesis" -> "Coaches"; "Hypothesis — Self-improvers"
    -> "Self-improvers"; plain "Hypothesis" -> ""."""
    t = re.sub(r"\b(problem\s+)?hypothes[ie]s\b", "", title or "", flags=re.I)
    t = re.sub(r"\b(for|the)\s*$", "", t.strip(" —–-:·()").strip(), flags=re.I).strip(" —–-:·()")
    return re.sub(r"[’']s?$", "", t).strip()


SOLUTION_SIDE = ("solution", "budget", "value", "adoption", "metrics")


def problem_only(canvas):
    """True when only the problem side of the canvas is filled in (problem first, no solution chosen yet)."""
    b = (canvas or {}).get("boxes", {})
    return bool(b) and not any(b.get(k) for k in SOLUTION_SIDE)


def parse_solutions(body):
    """### Solutions We've Considered: | Solution | Description | From | Size | Status | Who |"""
    t = parse_table(body)
    if not t:
        return []
    h = [x.lower() for x in t["header"]]
    def col(row, *names):
        for n in names:
            for i, x in enumerate(h):
                if x.startswith(n) and i < len(row):
                    return row[i].strip()
        return ""
    out = []
    for r in t["rows"]:
        name = col(r, "solution", "name", "idea")
        if not name:
            continue
        st = col(r, "status").lower()
        out.append({"name": name, "desc": col(r, "description", "what"), "from": col(r, "from", "pain"),
                    "size": col(r, "size", "budget"), "who": col(r, "who", "source").lower(),
                    "status": "chosen" if st.startswith(("chosen", "going")) else
                              "board" if ("board" in st or ".storymap" in st) else
                              "parked" if st.startswith("park") else "candidate",
                    "raw_status": col(r, "status")})
    return out


def parse_users(body):
    users = []
    for title, sbody in split_sections(body, 3):
        if not title:
            continue
        fields, loose = parse_fields(sbody)
        card = field(fields, "Card").lower()
        persona_name, type_name = "", title
        parts = re.split(r"\s+[—–]\s+|\s+--\s+", title, maxsplit=1)
        if len(parts) == 2:
            persona_name, type_name = parts
        legacy_persona = field(fields, "Persona")
        if not card:
            if persona_name:
                card = "persona"
            elif field(fields, "About", "General", "Behavior", "Behaviors", "Behaviour", "Activities/Jobs", "Motivations"):
                card = "profile"
            else:
                card = "type"
        kind = (field(fields, "Kind") or "").lower()
        if not kind:
            t = (field(fields, "Type") + " " + title).lower()
            kind = "agent" if "agent" in t else "system" if "system" in t else "person"
        if kind in ("org", "organisation", "company"):
            kind = "organization"
        if kind == "organization" and card == "persona":     # an organization's third level is an example, never a "persona"
            card = "example"
        users.append({
            "title": title, "name": persona_name, "type": type_name, "card": card,
            "kind": kind if kind in ("person", "system", "agent", "organization") else "person",
            "picture": field(fields, "Picture"), "droid": field(fields, "Droid").lower(), "figure": field(fields, "Figure"),
            "description": field(fields, "Description", "Type", "Why different"),
            "why": field(fields, "Why different"),
            "about": field(fields, "About", "General"),
            "behavior": field(fields, "Behavior", "Behaviors", "Behaviour", "Behaviours", "Activities/Jobs", "Activities"),
            "motivations": field(fields, "Motivations", "Pains/Rewards/Motivations", "Pains"),
            "legacy_persona": legacy_persona, "works_at": field(fields, "Works at"),
            "other": [(l, v) for l, v in fields if l.lower() not in (
                "card", "kind", "picture", "droid", "figure", "description", "type", "why different", "about", "general",
                "activities/jobs", "activities", "behavior", "behaviors", "behaviour", "behaviours",
                "pains/rewards/motivations", "motivations",
                "pains", "persona", "works at")] + [("", x) for x in loose],
        })
    return users


def parse_releases(body):
    rels = []
    for title, sbody in split_sections(body, 3):
        if not title:
            continue
        m = re.match(r"^(R\d+)\s*[:.\-—–]?\s*(.*)$", title, re.I)
        rid, name = (m.group(1).upper(), m.group(2)) if m else (title, "")
        kind = ""
        km = re.search(r"\s+[—–-]\s+(build to (?:learn|earn)|release to (?:learn|earn))\s*$", name, re.I)
        if km:
            kind, name = km.group(1), name[:km.start()]
        fields, loose = parse_fields(sbody)
        rels.append({"id": rid, "name": name.strip(), "kind": kind, "fields": fields, "loose": loose})
    return rels


def parse_dev(body):
    plans = []
    for title, sbody in split_sections(body, 3):
        if not title:
            continue
        m = re.match(r"^(R\d+)", title, re.I)
        rid = m.group(1).upper() if m else ""
        head = sbody.split("\n#### ")[0] if "\n#### " in "\n" + sbody else sbody
        fields, loose = parse_fields(head if not head.startswith("#### ") else "")
        cards = []
        for ctitle, cbody in split_sections(sbody, 4):
            if not ctitle:
                continue
            phases = {p: [] for p in DEV_PHASES}
            other = []
            for item in parse_bullets(cbody):
                pm = re.match(r"^(opening|mid|end)(?:\s*game)?\s*:\s*(.*)$", item, re.I)
                if pm:
                    phases[pm.group(1).lower()].append(pm.group(2))
                else:
                    other.append(item)
            cards.append({"card": ctitle, "phases": phases, "other": other})
        plans.append({"title": title, "release": rid, "fields": fields, "loose": loose, "cards": cards})
    return plans


def parse_discussions(body, legacy=""):
    """Discussions table -> list of dicts. Legacy open-question bullets become 'still to have' discussions."""
    out = []
    t = parse_table(body)
    if t and t["rows"]:
        h = [x.lower() for x in t["header"]]
        col = lambda name: next((i for i, x in enumerate(h) if x.startswith(name)), None)
        ci = {k: col(k) for k in ("id", "discussion", "why", "where", "raised", "status")}
        for row in t["rows"]:
            g = lambda k: row[ci[k]].strip() if ci[k] is not None and ci[k] < len(row) else ""
            out.append({"id": g("id"), "topic": g("discussion"), "why": g("why"), "where": g("where"),
                        "raised": g("raised"), "status": g("status") or "still to have"})
    for i, item in enumerate(parse_bullets(body if not (t and t["rows"]) else "") + parse_bullets(legacy)):
        done = item.lower().startswith("[x]")
        out.append({"id": "", "topic": re.sub(r"^\[[ xX]\]\s*", "", item), "why": "", "where": "",
                    "raised": "", "status": "done" if done else "still to have"})
    return out


def parse_file(path):
    text = Path(path).read_text(encoding="utf-8")
    meta, text = split_front_matter(text)
    doc = {"meta": meta, "title": meta.get("title", Path(path).stem), "order": [], "raw": {}}
    for h1_title, h1_body in split_sections(text, 1):
        if h1_title and not meta.get("title"):
            doc["title"] = re.sub(r"\s+[—–-]\s+(Story|Orientation) Map$", "", h1_title)
        for title, body in split_sections(h1_body, 2):
            if title:
                doc["order"].append(title.strip())
                doc["raw"][title.strip()] = body
    s = doc["raw"]
    p = {}
    p["canvas"], p["hypothesis"], p["big_other"], p["solutions"] = None, None, [], []
    p["hypotheses"] = []
    for title, body in split_sections(s.get("Big Story", ""), 3):
        key = (title or "").lower()
        if "canvas" in key:
            p["canvas"] = parse_canvas(body)
        elif "hypothes" in key:
            # one or more: "Hypothesis", "Hypothesis — Coaches", "Coaches' Hypothesis", "Problem hypothesis"
            h = dict(parse_hypothesis(body), label=hyp_label(title))
            p["hypotheses"].append(h)
            if p["hypothesis"] is None:
                p["hypothesis"] = h
        elif "solutions we" in key or key.startswith("solutions considered") or key.startswith("possible solutions"):
            p["solutions"] = parse_solutions(body)
        elif body.strip():
            p["big_other"].append({"title": title or "", "lines": parse_bullets(body)})
    p["users"] = parse_users(s.get("Users", ""))
    p["context"] = parse_bullets(s.get("Other Context", ""))
    p["journey"] = parse_map(s["Today's Journey"]) if "Today's Journey" in s else None
    map_key = next((k for k in s if k in ("Story Map", "Orientation Map")), None)
    p["map"] = parse_map(s[map_key]) if map_key else None
    p["releases"] = parse_releases(s.get("Releases", ""))
    p["dev"] = parse_dev(s.get("Development Strategy", ""))
    p["discussions"] = parse_discussions(s.get("Discussions We Still Need to Have", ""), s.get("Open Questions & Holes", ""))
    p["decisions"] = parse_table(s.get("Decisions", "")) or {"header": [], "rows": [], "bullets": parse_bullets(s.get("Decisions", ""))}
    p["assumptions"] = parse_table(s.get("Assumptions & Evidence", ""))
    p["confidence"] = parse_table(s.get("Confidence Log", ""))
    p["measures"] = parse_table(s.get("Measures", ""))
    p["risks"] = [{"name": t, "lines": parse_bullets(b)} for t, b in split_sections(s.get("Risks & Tests", ""), 3) if t]
    p["risk_board"] = parse_risk_board(s.get("Risks & Tests", ""))
    p["narrative"] = s.get("Narrative", "").strip()
    # housekeeping lines (the update check and usage counting, core principles §11f-§11h) are never shown on the board
    p["experience"] = [x for x in parse_bullets(s.get("Experience", ""))
                       if not re.match(r"\*\*(Update offered|Counting note shown|Usage counting|Usage tracking|Tracking note shown):?\*\*", x, re.I)]
    p["delivery"] = parse_bullets(s.get("Delivery", ""))
    p["changelog"] = parse_bullets(s.get("Change Log", ""))
    p["build_history"] = [{"title": t, "lines": parse_bullets(b)} for t, b in split_sections(s.get("Build History", ""), 3) if t]
    p["suggestions"] = parse_table(s.get("Claude's Suggestions", ""))
    p["progress"] = parse_progress(s.get("Progress", ""), p, s)
    p["extra"] = [{"title": t, "body": s[t]} for t in doc["order"] if t not in KNOWN_SECTIONS and s[t].strip()]
    doc["parsed"] = p
    return doc


# ---------------------------------------------------------------- drafts

def _differs(a, b):
    norm = lambda t: re.sub(r"\s+", " ", str(t or "")).strip().lower()
    return norm(a) != norm(b)


def merge_draft(doc, draft):
    """Overlay Claude's draft (same file format) on the confirmed file. Anything only in the draft is marked draft."""
    p, d = doc["parsed"], draft["parsed"]
    # canvas boxes
    if d.get("canvas"):
        if not p.get("canvas"):
            p["canvas"] = {"boxes": {}, "loose": []}
        p["canvas"].setdefault("draft_boxes", set())
        p["canvas"].setdefault("rewrites", {})
        for k, v in d["canvas"]["boxes"].items():
            if k not in p["canvas"]["boxes"] and v:
                p["canvas"]["boxes"][k] = v
                p["canvas"]["draft_boxes"].add(k)
            elif v and _differs(p["canvas"]["boxes"].get(k, ""), v):
                # a suggested rewrite of kept content: shown beside the kept text, never in place of it
                p["canvas"]["rewrites"][k] = v
    # hypotheses: matched by their label (who they're for); a new one is a suggestion, a changed one a suggested rewrite
    ph = p.setdefault("hypotheses", [])
    for dh in d.get("hypotheses") or ([d["hypothesis"]] if d.get("hypothesis") else []):
        if not dh.get("text"):
            continue
        i = next((i for i, h in enumerate(ph) if h.get("label", "").lower() == dh.get("label", "").lower()), None)
        if i is None and not dh.get("label") and len(ph) == 1:
            i = 0
        if i is None or not ph[i].get("text"):
            if i is None:
                ph.append(dict(dh, draft=True))
            else:
                ph[i] = dict(dh, draft=True)
        elif _differs(ph[i]["text"], dh["text"]):
            ph[i] = dict(ph[i], rewrite=dh)
    if ph:
        p["hypothesis"] = ph[0]
    names = {u["title"].lower() for u in p["users"]}
    for u in d["users"]:
        if u["title"].lower() not in names:
            p["users"].append(dict(u, draft=True))
    for key in ("journey", "map"):
        dm = d.get(key)
        if not dm:
            continue
        if not p.get(key):
            p[key] = {"intro": [], "activities": []}
        pm = p[key]
        b, e, _ = begin_end(pm)
        db, de, _ = begin_end(dm)
        if (db and not b) or (de and not e):
            nb, ne = b or db, e or de
            pm["draft_begin"], pm["draft_end"] = bool(db and not b), bool(de and not e)
            pm["intro"] = [l for l in pm["intro"] if not re.search(r"Begins?:|Ends?:", l, re.I)] + [f"Begins: {nb} · Ends: {ne}"]
        acts = {a["title"].lower(): a for a in pm["activities"]}
        for da in dm["activities"]:
            pa = acts.get(da["title"].lower())
            if not pa:
                pa = {"title": da["title"], "who": da["who"], "steps": [], "draft": True}
                pm["activities"].append(pa)
                acts[da["title"].lower()] = pa
            steps = {s["title"].lower(): s for s in pa["steps"]}
            for ds in da["steps"]:
                ps = steps.get(ds["title"].lower())
                if not ps:
                    ps = {"title": ds["title"], "details": [], "draft": True}
                    pa["steps"].append(ps)
                    steps[ds["title"].lower()] = ps
                have = {c["text"].lower() for c in ps["details"]}
                for c in ds["details"]:
                    if c["text"].lower() not in have:
                        ps["details"].append(dict(c, draft=True))
    rels = {r["id"]: r for r in p["releases"]}
    for dr in d["releases"]:
        pr = rels.get(dr["id"])
        if not pr:
            p["releases"].append(dict(dr, draft=True))
            continue
        labels = {l.lower(): v for l, v in pr["fields"]}
        for l, v in dr["fields"]:
            if l.lower() not in labels:
                pr["fields"].append((l, v))
                pr["draft"] = True
            elif v and _differs(labels[l.lower()], v):
                pr.setdefault("rewrites", {})[l] = v
    # assumptions and measures (table rows, by ID); risk checks and tests (by heading)
    p.setdefault("draft_ids", set())
    for key in ("assumptions", "measures"):
        dt = d.get(key)
        if not dt or not dt.get("rows"):
            continue
        if not p.get(key):
            p[key] = {"header": dt["header"], "rows": []}
        have = {(r[0] if r else "").strip().upper() for r in p[key]["rows"]}
        for r in dt["rows"]:
            rid = (r[0] if r else "").strip().upper()
            if rid and rid not in have:
                p[key]["rows"].append(r)
                p["draft_ids"].add(rid)
    prb, drb = p.setdefault("risk_board", {"checks": [], "tests": []}), d.get("risk_board") or {"checks": [], "tests": []}
    for kind in ("checks", "tests"):
        have = {x["title"].lower() for x in prb[kind]}
        for x in drb[kind]:
            if x["title"].lower() not in have:
                prb[kind].append(dict(x, draft=True))
    plans = {x["release"] for x in p["dev"]}
    for dp in d["dev"]:
        if dp["release"] not in plans:
            p["dev"].append(dict(dp, draft=True))
    p["has_draft"] = True
    return doc


# ---------------------------------------------------------------- pictures: faces and droids

def _h(seed):
    return int(hashlib.md5(seed.encode("utf-8")).hexdigest(), 16)


HOUSE_INK = "#111"


def house_face(seed, size=110, persona=False):
    """A person in the plugin's house style: indie manga comedy meets flat-color pop.
    Thick black outlines, bright flat colors, big expressive eyes, and the head sitting on the shoulders."""
    v = _h(seed)
    bg = ["#FF7A59", "#FFD23F", "#7FD1C7", "#B79CFF", "#9AD0F5"][v % 5]
    shirt = ["#2E5BFF", "#E2463B", "#2FA36B", "#7B5CD6", "#F28C28"][(v >> 3) % 5]
    skin = ["#F2C29B", "#E0A878", "#C68856", "#8D5B3A", "#F6D3B3"][(v >> 6) % 5]
    hair_c = ["#3B2A20", "#1E1E1E", "#8A4B22", "#D9A441", "#6B6B6B"][(v >> 9) % 5]
    style = (v >> 12) % 4
    ink = HOUSE_INK
    back = ""
    if style == 0:    # spiky
        hair = '<path d="M33 50 Q34 18 60 20 Q86 18 87 50 L79 36 L72 46 L64 30 L56 44 L48 32 L41 46 Z" fill="HC" stroke="INK" stroke-width="2.5" stroke-linejoin="round"/>'
    elif style == 1:  # short cap
        hair = '<path d="M32 50 A28 28 0 0 1 88 50 Q74 34 56 38 Q42 40 32 50 Z" fill="HC" stroke="INK" stroke-width="2.5" stroke-linejoin="round"/>'
    elif style == 2:  # long
        back = '<path d="M30 52 Q28 18 60 18 Q92 18 90 52 L94 96 L74 96 L78 56 L42 56 L46 96 L26 96 Z" fill="HC" stroke="INK" stroke-width="2.5" stroke-linejoin="round"/>'
        hair = '<path d="M32 52 A28 28 0 0 1 88 52 Q78 32 60 40 Q44 32 32 52 Z" fill="HC" stroke="INK" stroke-width="2.5" stroke-linejoin="round"/>'
    else:             # curly
        hair = "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="HC" stroke="INK" stroke-width="2.2"/>'
                       for x, y in [(36, 44), (44, 32), (55, 26), (66, 26), (77, 32), (85, 44)])
    hair, back = (x.replace("HC", hair_c).replace("INK", ink) for x in (hair, back))
    mouth = ["M51 67 Q60 76 69 67", "M52 68 Q60 72 68 68", "M50 66 Q60 80 70 66"][(v >> 15) % 3]
    brows = (f'<path d="M45 45 q5 -3 10 0 M65 45 q5 -3 10 0" stroke="{ink}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
             if persona else "")
    glasses = (f'<circle cx="50" cy="56" r="8" fill="none" stroke="{ink}" stroke-width="2.2"/>'
               f'<circle cx="70" cy="56" r="8" fill="none" stroke="{ink}" stroke-width="2.2"/>'
               f'<path d="M58 56 h4" stroke="{ink}" stroke-width="2.2"/>') if persona and (v >> 18) % 3 == 0 else ""
    return (f'<svg viewBox="0 0 120 120" width="{size}" height="{size}" aria-hidden="true">'
            f'<rect x="0" y="0" width="120" height="120" rx="14" fill="#FFE3D3"/>'
            f'<circle cx="60" cy="60" r="48" fill="{bg}"/>{back}'
            f'<path d="M16 120 Q16 88 60 80 Q104 88 104 120 Z" fill="{shirt}" stroke="{ink}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<path d="M51 72 L51 86 Q60 92 69 86 L69 72 Z" fill="{skin}" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M51 80 Q60 86 69 80 L69 76 L51 76 Z" fill="#000" opacity=".12"/>'
            f'<circle cx="60" cy="52" r="28" fill="{skin}" stroke="{ink}" stroke-width="3.5"/>{hair}{brows}'
            f'<ellipse cx="50" cy="57" rx="4.5" ry="6.5" fill="{ink}"/><ellipse cx="70" cy="57" rx="4.5" ry="6.5" fill="{ink}"/>'
            f'<circle cx="48.5" cy="54" r="1.7" fill="#fff"/><circle cx="68.5" cy="54" r="1.7" fill="#fff"/>{glasses}'
            f'<path d="{mouth}" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/></svg>')


def cartoon_face(seed, size=110):
    return house_face(seed, size)


def sketch_face(seed, size=130):
    return house_face(seed, size, persona=True)


DROIDS = {
    # Original droid designs for system and agent users.
    "sentinel": (  # tall, deadpan security unit with a single visor
        '<rect x="44" y="10" width="32" height="30" rx="4" fill="#3a3f47" stroke="#111" stroke-width="2"/>'
        '<rect x="47" y="21" width="26" height="6" rx="3" fill="#7fe3ff"/>'
        '<line x1="60" y1="10" x2="60" y2="2" stroke="#111" stroke-width="2"/><circle cx="60" cy="2" r="2.5" fill="#ff6b5b"/>'
        '<rect x="56" y="40" width="8" height="6" fill="#3a3f47"/>'
        '<rect x="38" y="46" width="44" height="40" rx="6" fill="#4b525c" stroke="#111" stroke-width="2"/>'
        '<rect x="46" y="54" width="28" height="4" fill="#7fe3ff" opacity=".6"/>'
        '<rect x="28" y="48" width="8" height="34" rx="4" fill="#3a3f47" stroke="#111" stroke-width="1.5"/>'
        '<rect x="84" y="48" width="8" height="34" rx="4" fill="#3a3f47" stroke="#111" stroke-width="1.5"/>'
        '<rect x="44" y="86" width="9" height="26" fill="#3a3f47" stroke="#111" stroke-width="1.5"/>'
        '<rect x="67" y="86" width="9" height="26" fill="#3a3f47" stroke="#111" stroke-width="1.5"/>'),
    "scrapper": (  # opinionated patchwork unit with mismatched eyes and a little flag
        '<path d="M34 30 L86 30 L92 86 L28 86Z" fill="#c98a4b" stroke="#111" stroke-width="2"/>'
        '<rect x="34" y="56" width="22" height="18" fill="#9fb7c9" stroke="#111" stroke-width="1.5"/>'
        '<rect x="64" y="62" width="18" height="16" fill="#e2c35a" stroke="#111" stroke-width="1.5"/>'
        '<circle cx="48" cy="44" r="9" fill="#fff" stroke="#111" stroke-width="2"/><circle cx="50" cy="44" r="4" fill="#111"/>'
        '<rect x="66" y="38" width="12" height="12" fill="#fff" stroke="#111" stroke-width="2"/><rect x="70" y="42" width="4" height="4" fill="#111"/>'
        '<path d="M80 30 L88 14 L84 6" fill="none" stroke="#111" stroke-width="2"/><path d="M84 6 l12 3 l-10 5Z" fill="#ff6b5b" stroke="#111" stroke-width="1"/>'
        '<circle cx="36" cy="36" r="1.8" fill="#111"/><circle cx="84" cy="80" r="1.8" fill="#111"/><circle cx="34" cy="80" r="1.8" fill="#111"/>'
        '<rect x="38" y="86" width="14" height="22" fill="#8a5a2b" stroke="#111" stroke-width="1.5"/>'
        '<rect x="68" y="86" width="14" height="22" fill="#8a5a2b" stroke="#111" stroke-width="1.5"/>'
        '<path d="M28 60 L14 70 L18 76" fill="none" stroke="#111" stroke-width="3" stroke-linecap="round"/>'),
    "worrier": (  # nervous little cube with a screen face
        '<rect x="30" y="26" width="60" height="58" rx="8" fill="#e8eef3" stroke="#111" stroke-width="2"/>'
        '<rect x="38" y="34" width="44" height="32" rx="4" fill="#24313b"/>'
        '<path d="M46 44 l8 3 M74 44 l-8 3" stroke="#9cf0b5" stroke-width="2"/>'
        '<circle cx="51" cy="51" r="3" fill="#9cf0b5"/><circle cx="69" cy="51" r="3" fill="#9cf0b5"/>'
        '<path d="M52 61 q8 -5 16 0" fill="none" stroke="#9cf0b5" stroke-width="2"/>'
        '<path d="M92 30 q4 6 0 9 q-4 -3 0 -9Z" fill="#7fc8ff" stroke="#111" stroke-width="1"/>'
        '<rect x="40" y="84" width="10" height="16" fill="#b9c4cc" stroke="#111" stroke-width="1.5"/>'
        '<rect x="70" y="84" width="10" height="16" fill="#b9c4cc" stroke="#111" stroke-width="1.5"/>'
        '<rect x="34" y="100" width="22" height="7" rx="3" fill="#7d8a94"/><rect x="64" y="100" width="22" height="7" rx="3" fill="#7d8a94"/>'),
    "tinker": (  # curious one-legged tinkerer with a magnifier eye
        '<path d="M60 26 L92 80 L28 80Z" fill="#6fae8f" stroke="#111" stroke-width="2"/>'
        '<line x1="60" y1="26" x2="60" y2="12" stroke="#111" stroke-width="2"/>'
        '<circle cx="60" cy="10" r="9" fill="#fff" stroke="#111" stroke-width="2.5"/><circle cx="62" cy="10" r="3.5" fill="#111"/>'
        '<path d="M66 16 l10 10" stroke="#111" stroke-width="3"/>'
        '<path d="M86 66 L104 58 L108 50 M104 58 L110 62" fill="none" stroke="#111" stroke-width="2.5" stroke-linecap="round"/>'
        '<path d="M60 80 q-8 6 0 10 q8 4 0 10 q-8 4 0 10" fill="none" stroke="#111" stroke-width="2.5"/>'
        '<ellipse cx="60" cy="114" rx="14" ry="4" fill="#4d7f66"/>'
        '<circle cx="52" cy="62" r="3" fill="#ffe27a" stroke="#111"/><circle cx="62" cy="66" r="3" fill="#ff8a7a" stroke="#111"/>'),
}


def droid_svg(name, seed, size=110):
    key = name if name in DROIDS else list(DROIDS)[_h(seed) % len(DROIDS)]
    return f'<svg viewBox="0 0 120 120" width="{size}" height="{size}" aria-hidden="true">{DROIDS[key]}</svg>'


SIMPLE_POSES = ("standing", "waving", "walking", "thinking", "cheering", "pointing")


def figure_kwargs(user):
    """Parse a user's `Figure:` field ("pose: nurse; props: clipboard; hair: curly; glasses: round") into keyword args."""
    kw = {}
    for part in re.split(r"[;\n]", user.get("figure") or ""):
        if ":" not in part:
            continue
        k, v = [x.strip().lower() for x in part.split(":", 1)]
        k = k.replace(" ", "_")
        if k == "props":
            kw["props"] = [x.strip() for x in v.split(",") if x.strip()]
        elif k == "glasses":
            kw["glasses"] = False if v in ("no", "none", "false") else v
        elif v:
            kw[k] = v
    return kw


def pen_figure(user, kind=None):
    """The Pen for a person's figure in Jeff's pen style: a stick figure for a user type, a head for a profile or persona.
    Tailored by the user's `Figure:` field; the same name always gives the same drawing. None if the module is missing."""
    if JF is None:
        return None
    kw = figure_kwargs(user)
    if user.get("kind") == "organization":          # a building that reflects the organization's size
        return JF.building_pen(user["title"], size=kw.get("building") or kw.get("size") or "mixed",
                               style="outline" if user["card"] == "type" or kind == "small" else "shaded")
    kind = kind or ("stick" if user["card"] == "type" else "face")
    try:
        if kind == "stick":
            pose = kw.get("pose") if kw.get("pose") in JF.STICK_POSES else SIMPLE_POSES[_h(user["title"]) % len(SIMPLE_POSES)]
            props = [x for x in kw.get("props", []) if x in ("phone", "coffee", "bag")]
            return JF.stick_pen(user["title"], pose=pose, props=props)
        fk = {k: v for k, v in kw.items() if k in ("hair", "expression", "glasses", "facial_hair", "props", "prop_tag")}
        if "props" in fk:
            fk["props"] = [x for x in fk["props"] if x in JF.PROPS]
        if fk.get("hair") and fk["hair"] not in JF.HAIR:
            fk.pop("hair")
        return JF.profile_face_pen(user["title"], **fk)
    except Exception:
        return JF.profile_face_pen(user["title"]) if kind != "stick" else JF.stick_pen(user["title"], pose="standing")


def pen_svg(user, size, kind=None):
    pen = pen_figure(user, kind)
    if pen is None:
        return None
    svg = pen.svg()
    svg = re.sub(r'(<svg[^>]*?)\s(width|height)="[^"]*"', r"\1", svg, count=2)
    return svg.replace("<svg ", f'<svg class="jfig" height="{size}" ', 1)


def picture_html(user, base_dir, size=110):
    pic = user.get("picture")
    if pic:
        src = pic
        if not re.match(r"^(https?:|data:)", pic):
            fp = (base_dir / pic)
            if fp.exists():
                mime = mimetypes.guess_type(fp.name)[0] or "image/png"
                src = f"data:{mime};base64," + base64.b64encode(fp.read_bytes()).decode()
        return f'<img src="{E(src)}" alt="{E(user["title"])}" style="width:{size}px;height:{size}px;object-fit:cover;border-radius:6px">'
    if user["kind"] in ("system", "agent"):
        return droid_svg(user.get("droid", ""), user["title"], size)
    if user["card"] == "persona":
        return sketch_face(user["title"], size)          # proto-personas: manga house art (art-style.md)
    if user["kind"] == "organization" and user["card"] == "example" and size > 40 and JF is not None:   # one made-up place, in color
        fig = figure_kwargs(user)
        svg = JF.building_scene(user["name"] or user["title"], size=fig.get("building") or fig.get("size") or "medium")
        return svg.replace("<svg ", '<svg class="jfig orgscene" ', 1)
    if user["kind"] == "organization":               # a plain building at tag size, whatever the card
        return pen_svg(user, size, "small" if size <= 40 else None) or ""
    return pen_svg(user, size) or cartoon_face(user["title"], size)   # types and profiles: Jeff's pen style


# ---------------------------------------------------------------- rendering helpers

E = lambda t: html.escape(str(t), quote=True)


def inline_md(t):
    t = E(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    t = re.sub(r"^\[ \]\s*", "☐ ", t)
    t = re.sub(r"^\[x\]\s*", "☑ ", t, flags=re.I)
    return t


def block_md(t):
    """Like inline_md, but "- " lines become a real list and other line breaks are kept."""
    out, lis = [], []
    for line in str(t).split("\n"):
        m = re.match(r"^\s*[-*]\s+(.*)$", line)
        if m:
            lis.append(f"<li>{inline_md(m.group(1))}</li>")
            continue
        if lis:
            out.append("<ul>" + "".join(lis) + "</ul>")
            lis = []
        if line.strip():
            out.append(f"<div>{inline_md(line)}</div>")
    if lis:
        out.append("<ul>" + "".join(lis) + "</ul>")
    return "".join(out)


METRICS_LATER = "It'll be a lot easier when we have a map. It'll contain lots of things we can measure about your solution."

DISCUSSIONS = []  # set per render

SECTION_PROMPTS = {
    "Source Material": "Notes, documents, or research about the idea that we can work from.",
    "Big Story": "What's the idea, who's it for, and what will change if it works?",
    "Opportunity/Epic Canvas": "Frame the big story on the epic canvas.",
    "Hypothesis": "Who has what problem, what we'll build, what they'll do, and what it means for us.",
    "Users": "Who is this for, and how are they different in ways that matter?",
    "Other Context": "Product principles, constraints, and dependencies.",
    "Today's Journey": "How do people do this today, and where does it hurt?",
    "Story Map": "Tell the story of how people will use the solution, from beginning to end.",
    "Releases": "Who gets the first release, and what should change for them?",
    "Development Strategy": "For each release, what do we build and review first?",
    "Decisions": "The decisions we make along the way.",
    "Assumptions & Evidence": "What do we know, and what are we betting on?",
    "Confidence Log": "How confident are we that this is a good idea, and what would we bet?",
    "Risks & Tests": "Which bets are riskiest, and how will we test them?",
    "Measures": "How will we know people use it and get value?",
    "Narrative": "Hear the story told from beginning to end.",
    "Experience": "See it: a design comic, UI screens, a storyboard, or a prototype.",
    "Delivery": "Getting a release to the people who will build it.",
}


def _where_matches(where, key):
    w, k = (where or "").strip().lower(), key.strip().lower()
    return bool(w) and (w == k or w.startswith(k + ":") or w.startswith(k + " ›") or w.startswith(k + " >"))


def pending_for(key):
    return [d for d in DISCUSSIONS if _where_matches(d["where"], key) and not d["status"].lower().startswith("done")]


def placeholder(key, prompt=None, small=False):
    """The label shown wherever something isn't filled in yet."""
    items = pending_for(key)
    skipped = [d for d in items if "skip" in d["status"].lower()]
    if skipped and len(skipped) == len(items):
        label, cls = "A discussion we skipped — we'll have it later", "ph skipped"
    else:
        label, cls = "A discussion we still need to have", "ph"
    lis = "".join(f'<li><b>{E(d["id"])}</b> {inline_md(d["topic"])}'
                  f'{(" <span class=phwhy>— " + inline_md(d["why"]) + "</span>") if d["why"] and not small else ""}'
                  f'{" <span class=phskip>(skipped)</span>" if "skip" in d["status"].lower() and len(skipped) != len(items) else ""}</li>'
                  for d in items)
    body = f"<ul>{lis}</ul>" if lis else (f"<p>{E(prompt)}</p>" if prompt and not small else "")
    return f'<div class="{cls}{" phsmall" if small else ""}"><div class="phlabel">{label}</div>{body}</div>'


def badges(tags):
    out = []
    for t in tags:
        cls = "b"
        if RELEASE_RE.match(t):
            cls += " rel"
        elif t.lower() in ("good", "better", "best"):
            cls += " gbb"
        elif t.lower() == "recover":
            cls += " rec"
        elif re.match(r"^[AF]\d+$", t):
            cls += " asm"
        elif re.match(r"^M\d+$", t):
            cls += " mes"
        elif t.lower() == "hole" or re.match(r"^D\d+$", t):
            cls += " hole"
        out.append(f'<span class="{cls}">{E(t)}</span>')
    return "".join(out)


def render_table(t):
    if not t or not t.get("rows"):
        return '<p class="empty">None yet.</p>'
    head = "".join(f"<th>{E(h)}</th>" for h in t["header"])
    body = "".join("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in r) + "</tr>" for r in t["rows"])
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def render_generic(body):
    """Render an unknown section: tables, bullets, paragraphs."""
    out, buf_list, buf_table, buf_para = [], [], [], []

    def flush():
        if buf_table:
            out.append(render_table(parse_table("\n".join(buf_table))))
            buf_table.clear()
        if buf_list:
            out.append("<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in buf_list) + "</ul>")
            buf_list.clear()
        if buf_para:
            out.append(f"<p>{inline_md(' '.join(buf_para))}</p>")
            buf_para.clear()

    for line in body.splitlines():
        s = line.strip()
        if s.startswith("|"):
            if buf_list or buf_para:
                flush()
            buf_table.append(s)
        elif re.match(r"^[-*]\s+", s):
            if buf_table or buf_para:
                flush()
            buf_list.append(re.sub(r"^[-*]\s+", "", s))
        elif s.startswith("#"):
            flush()
            out.append(f"<h3>{inline_md(s.lstrip('#').strip())}</h3>")
        elif s:
            if buf_table or buf_list:
                flush()
            buf_para.append(s)
        else:
            flush()
    flush()
    return "".join(out)


# ---------------------------------------------------------------- sections

def render_canvas(canvas):
    boxes = canvas["boxes"]
    cells = []
    for key, title, _keys, zone in CANVAS_BOXES:
        val = boxes.get(key, "")
        isd = key in canvas.get("draft_boxes", set())
        body = f"<p>{narrow_list(val)}</p>" if (val and "\n" not in val.strip() and "; " in val) else block_md(val or "")
        inner = (body + (DRAFT_BADGE if isd else "")) if val else placeholder(f"Canvas: {title}", small=True)
        rw = canvas.get("rewrites", {}).get(key)
        if rw:
            inner += f'<div class="rewrite"><div class="rwlab">Suggested rewrite</div>{block_md(rw)}</div>'
        if not val and key == "metrics":
            inner += f'<p class="phlater">{E(METRICS_LATER)}</p>' 
        # Text fit: the grid grows each box to its content; long content also gets a slightly smaller font.
        n = len(val or "")
        fit = " dense2" if n > 420 else " dense" if n > 240 else ""
        cells.append(f'<div class="cbox z-{zone}{fit}{" draftbox" if isd else ""}" style="grid-area:{key}"><h4>{E(title)}</h4>'
                     f'<div class="cval">{inner}</div></div>')
    extra = ""
    if canvas["loose"]:
        extra = "<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in canvas["loose"]) + "</ul>"
    if problem_only(canvas):
        # problem first: the solution side waits, as one calm placeholder (not a row of empty boxes)
        cells = [c for c in cells if not re.search(r'grid-area:(solution|budget|value|adoption|metrics|impact)"', c)]
        cells.append('<div class="cbox solwait" style="grid-column:3/6;grid-row:1/4"><h4>Solutions come later</h4>'
                     '<div class="cval"><p>We\'ll come back to this side after we understand the people and how they cope today. '
                     'Then we\'ll explore possible solutions together, and only the one you go forward with gets its own canvas.</p></div></div>')
    return f'<div class="canvas">{"".join(cells)}</div>{extra}'


def short_users(h):
    """A short name for who a hypothesis is for, when its heading doesn't say: the first few words of its people."""
    u = ((h.get("parts") or {}).get("user") or "").split()
    return " ".join(u[:4]) + ("…" if len(u) > 4 else "")


def clean_end(t):
    """No stray trailing colon (or comma) left over from the template."""
    return re.sub(r"[\s:;,]+$", "", t or "")


def render_hypothesis(h):
    if not h:
        return ""
    if h.get("rewrite"):
        base = render_hypothesis(dict(h, rewrite=None))
        rw = render_hypothesis(dict(h["rewrite"], draft=False, rewrite=None))
        return base + f'<div class="rewrite hrewrite"><div class="rwlab">Suggested rewrite — keep it, change it, or throw it away</div>{rw}</div>'
    if h.get("draft"):
        return render_hypothesis(dict(h, draft=False)).replace('<div class="hyp">', '<div class="hyp draft">' + DRAFT_BADGE, 1)
    if not h.get("parts"):
        return f'<div class="hyp"><p>{inline_md(h["text"])}</p></div>'
    p = h["parts"]
    if h.get("kind") == "problem":
        rows = [("People &amp; problem", "r", f'{E(p["user"])} {E(h["verb"])} {E(p["problem"])}.'),
                ("Impact", "g", f'And if we solve it, it will result in {E(p["impact"])}')]
        return ('<div class="hyp"><div class="hypwe">We believe</div><div class="hyprows">'
                + "".join(f'<div class="hyplab">{lab}</div><div class="hyppart hl-{c}">{txt}</div>' for lab, c, txt in rows)
                + '</div></div>')
    rows = [("People &amp; needs", "r", f'{E(p["user"])} {E(h["verb"])} {E(clean_end(p["problem"]))}'),
            ("Solution", "b", f'If we build {E(p["solution"])}'),
            ("Outcome", "g", f'They will {E(p["outcome"])}'),
            ("Impact", "g", f'Resulting in {E(p["impact"])}')]
    return ('<div class="hyp"><div class="hypwe">We believe</div><div class="hyprows">'
            + "".join(f'<div class="hyplab">{lab}</div><div class="hyppart hl-{c}">{txt}</div>' for lab, c, txt in rows)
            + '</div></div>')


USER_CARD_BG = "#fafafa"   # user cards: almost white
USER_KIND_LABELS = {"type": "User type", "profile": "User profile", "persona": "Proto-persona"}
ORG_KIND_LABELS = {"type": "Organization type", "profile": "Organization profile", "example": "Example organization"}


def kind_name(u):
    """The small label above a user card."""
    return (ORG_KIND_LABELS if u["kind"] == "organization" else USER_KIND_LABELS).get(u["card"], "User")


def render_solutions(sols):
    """Solutions we've considered: small stacked cards (name, a sentence, the pain it came from, a size).
    The chosen one is highlighted; Claude's suggestions have a dashed outline; parked ones are dimmed."""
    if not sols:
        return ""
    cards = []
    for x in sols:
        cls = {"chosen": " chosen", "parked": " parked", "board": " parked"}.get(x["status"], "")
        if "claude" in x["who"]:
            cls += " claude"
        who = "Claude's" if "claude" in x["who"] else ("yours" if x["who"] else "")
        foot = []
        if x["status"] == "board":
            foot.append(f'<span>{inline_md(x["raw_status"])}</span>')
        elif x["status"] == "parked":
            foot.append("<span>parked</span>")
        elif x["from"]:
            foot.append(f'<span>from: {E(x["from"])}</span>')
        else:
            foot.append("<span></span>")
        if x["size"]:
            foot.append(f'<span class="solsize">{E(x["size"])}</span>')
        cards.append(f'<div class="solcard{cls}">' + ('<span class="solgo">Going forward</span>' if x["status"] == "chosen" else "")
                     + (f'<span class="solwho">{who}</span>' if who and x["status"] != "chosen" else "")
                     + f'<h4>{E(x["name"])}</h4>' + (f'<p>{inline_md(x["desc"])}</p>' if x["desc"] else "<p></p>")
                     + f'<div class="solfoot">{"".join(foot)}</div></div>')
    n = len(sols)
    return (f'<div class="sols"><h3>Solutions we\'ve considered</h3><p class="solcount">{n} so far. '
            'Your first idea is never your best.</p><div class="solstack">' + "".join(cards) + '</div></div>')


def narrow_list(val):
    """A list hidden in a paragraph, for a narrow space: one item per line, no bullets."""
    items = [x.strip() for x in re.split(r";\s+|\n", val or "") if x.strip()]
    return "<br>".join(inline_md(x) for x in items) if len(items) > 1 else inline_md(val or "")


def render_user_card(u, base_dir):
    """A user card with a small label above it saying what kind of card it is (and whether it's a draft)."""
    isd = bool(u.get("draft"))
    label = (f'<div class="ukind">{E(kind_name(u))}'
             f'{(" " + DRAFT_BADGE) if isd else ""}</div>')
    kind_label = {"person": "", "system": "system", "agent": "AI agent", "organization": ""}[u["kind"]]
    dc = " draft" if isd else ""
    if u["card"] == "type":
        pic = picture_html(u, base_dir, 64 if u["kind"] in ("system", "agent") or u.get("picture") else 150)
        body = (f'<div class="ucard utype{dc}"><div class="uhead"><span class="uname">{E(u["title"])}</span>'
                f'<span class="urole">{E(kind_label)}</span></div>'
                f'<div class="utype-body">{f"<div class=upic>{pic}</div>" if pic else ""}'
                f'<p>{inline_md(u["description"])}</p></div></div>')
        return f'<div class="uwrap" data-user="{E(u["title"])}">{label}{body}</div>'
    if u["card"] in ("persona", "example"):
        name, utype = (u["name"] or u["title"]), (u["type"] if u["name"] else kind_label)
    else:
        name, utype = u["type"], kind_label
    head = (f'<span class="uname">{E(name)}</span>'
            f'{("<span class=urole>" + E(utype) + "</span>") if utype else ""}')

    def quad(title, val, cls=""):
        return (f'<div class="uq {cls}"><h5>{E(title)}</h5>'
                f'<p>{narrow_list(val) if val else "<span class=empty>—</span>"}</p></div>')

    about = u["about"]
    if u["works_at"]:
        about = (about + "\n" if about else "") + "*works at:* " + u["works_at"]
    if u["why"] and u["card"] in ("profile", "persona", "example"):
        about = (about + "\n" if about else "") + "*different because:* " + u["why"]   # its own line, never " · "
    others = "".join(f"<li>{('<strong>' + E(l) + ':</strong> ') if l else ''}{inline_md(v)}</li>" for l, v in u["other"])
    if u["kind"] == "organization":      # just a building and About, until we know what else belongs here
        body = (f'<div class="ucard uprofile uorg{" uexample" if u["card"] == "example" else ""}{dc}"><div class="uhead">{head}</div><div class="ugrid">'
                f'<div class="uq upic">{picture_html(u, base_dir, 130)}</div>{quad("About", about)}</div>'
                f'{("<ul class=uother>" + others + "</ul>") if others else ""}</div>')
        return f'<div class="uwrap" data-user="{E(u["title"])}">{label}{body}</div>'
    legacy = f'<p class="upersona">{inline_md(u["legacy_persona"])}</p>' if u["legacy_persona"] else ""
    body = (f'<div class="ucard uprofile{dc}"><div class="uhead">{head}</div><div class="ugrid">'
            f'<div class="uq upic">{picture_html(u, base_dir, 130)}</div>'
            f'{quad("About", about)}{quad("Behavior", u["behavior"])}{quad("Motivations", u["motivations"])}'
            f'</div>{legacy}{("<ul class=uother>" + others + "</ul>") if others else ""}</div>')
    return f'<div class="uwrap" data-user="{E(u["title"])}">{label}{body}</div>'


def find_user(who, users):
    w = (who or "").strip().lower()
    if not w:
        return None
    for u in users:
        if w in (u["title"].lower(), u["type"].lower(), (u["name"] or "").lower()):
            return u
    for u in users:
        if w in u["title"].lower() or u["title"].lower() in w:
            return u
    return None


def split_who(who):
    """An activity can be done by several kinds of user: "Dana, Grandparent Helper" (also & or +)."""
    return [n.strip() for n in re.split(r"\s*(?:,|&|\+)\s*", who or "") if n.strip()]


GENERIC_FIGURE = ('<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="3.2" r="2.2" fill="none" '
                  'stroke="#333" stroke-width="1.3"/><path d="M7 5.6v4.2M3.6 7.4h6.8M7 9.8l-2.6 3.4M7 9.8l2.6 3.4" fill="none" '
                  'stroke="#333" stroke-width="1.3" stroke-linecap="round"/></svg>')


def user_tags(names, users, base_dir):
    """Who a card is for: small outlined name labels with the user's figure. Tags never change the card's words.
    No tag means everyone. Neutral on purpose: color already means card kind on the map."""
    out = []
    for n in names or []:
        u = find_user(n, users)
        fig = picture_html(u, base_dir, 16) if u else GENERIC_FIGURE
        out.append(f'<span class="utag" title="For {E(n)}">{fig}<span>{E(n)}</span></span>')
    return "".join(out)


def who_card(who, users, base_dir):
    names = split_who(who)
    if len(names) > 1:
        return '<div class="whos">' + "".join(who_card(n, users, base_dir) for n in names) + '</div>'
    u = find_user(who, users)
    if u:
        pic = picture_html(u, base_dir, 40)
    else:
        pic = cartoon_face(who, 40)
    return f'<div class="who"><div class="whopic">{pic}</div><div class="whoname">{E(who)}</div></div>'


def measure_names(metrics_text, measures):
    ids = re.findall(r"\bM\d+\b", metrics_text or "")
    names = {}
    if measures and measures.get("rows"):
        for r in measures["rows"]:
            if r and re.match(r"^M\d+$", r[0]):
                names[r[0]] = r[1] if len(r) > 1 else r[0]
    if ids:
        return [f"{i}: {names.get(i, '')}".rstrip(": ") for i in ids]
    return [x.strip() for x in re.split(r";|\n", metrics_text or "") if x.strip()]


def begin_end(m):
    """Pull 'Begins: … · Ends: …' out of a map's intro lines."""
    b = en = ""
    rest = []
    for line in m.get("intro", []):
        mb = re.search(r"Begins?:\s*(.*?)(?:\s*[·|]\s*Ends?:|$)", line, re.I)
        me = re.search(r"Ends?:\s*(.*)$", line, re.I)
        if mb or me:
            b = (mb.group(1).strip() if mb else b)
            en = (me.group(1).strip() if me else en)
        else:
            rest.append(line)
    return b, en, rest


def draft_cls(x):
    return " draft" if isinstance(x, dict) and x.get("draft") else ""


DRAFT_BADGE = ""  # Claude's suggestions are shown by a dashed outline, explained in the color key — never the word "draft"


# ---------------------------------------------------------------- the color key
# One palette for every card on every board. Backgrounds are always very light so the words are easy to read;
# the strong color is the heavy edge on the left. Every color means something, and the key says what.
PALETTE = {  # kind: (background, edge, label)
    "activity": ("#fdf4ea", "#e07b1f", "Activity"),
    "step": ("#eef4fb", "#2f7fc9", "Step"),
    "detail": ("#fffbe8", "#d1a400", "Detail"),
    "good": ("#fffbe8", "#d1a400", "Good"),
    "better": ("#eff7ef", "#3c9a46", "Better"),
    "best": ("#f5f1fc", "#7e57c2", "Best"),
    "recover": ("#fdf0f0", "#d64545", "Recover"),
    "pain": ("#fdf0f0", "#d64545", "Pain"),
    "joy": ("#eff7ef", "#3c9a46", "Joy"),
    "question": ("#f5f1fc", "#7e57c2", "Question"),
    "context": ("#f7f6f3", "#8a877f", "Context"),
    "workaround": ("#f7f6f3", "#8a877f", "Workaround"),
    "idea": ("#f7f6f3", "#8a877f", "Idea"),
}
STATUS_COLORS = {"built": "#2e7d32", "notyet": "#8a8f96", "added": "#00897b", "learned": "#00796b", "suggestion": "#8a877f"}
STATUS_LABELS = {"built": "✓ Built", "notyet": "Not yet built", "added": "+ Added after build", "learned": "◆ Learned",
                 "suggestion": "Claude's suggestion, not kept yet"}


def card_kind(c):
    return c.get("kind") or c.get("level") or "detail"


def nice_when(v):
    """'2026-11-26 12:10' -> 'Nov 26 · 12:10'; anything else as written."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{1,2}:\d{2}))?", (v or "").strip())
    if not m:
        return "" if (v or "").lower() == "yes" else (v or "")
    mon = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(m.group(2)) - 1]
    return f"{mon} {int(m.group(3))}" + (f" · {m.group(4)}" if m.group(4) else "")


def card_status(c, building):
    """The status line at the bottom of a card: built, not yet built (once building has started), added after build."""
    out = []
    if c.get("built"):
        w = nice_when(c["built"])
        out.append(f'<span class="cstat st-built">{STATUS_LABELS["built"]}{(" " + E(w)) if w else ""}</span>')
    elif building:
        out.append(f'<span class="cstat st-notyet">{STATUS_LABELS["notyet"]}</span>')
    if c.get("added"):
        out.append(f'<span class="cstat st-added">{STATUS_LABELS["added"]}</span>')
    if c.get("learned"):
        out.append(f'<span class="cstat st-learned">{STATUS_LABELS["learned"]}</span>')
    return "".join(out)


def color_key(kinds, statuses=(), suggestion=False, title="Color key"):
    """A small key that says what each color and mark means. Shown next to whatever it explains."""
    chips = []
    for k in kinds:
        bg, edge, label = PALETTE[k.split("+")[0]]
        if k == "good+detail":
            label = "Good, or a plain detail"
        chips.append(f'<span class="kchip" style="--bg:{bg};--edge:{edge}">{E(label)}</span>')
    for st in statuses:
        chips.append(f'<span class="kstat st-{st}">{E(STATUS_LABELS[st])}</span>')
    if suggestion:
        chips.append(f'<span class="kchip ksug">{E(STATUS_LABELS["suggestion"])}</span>')
    return f'<div class="ckey"><b>{E(title)}</b>{"".join(chips)}</div>'


def map_key(m, releases, journey=False):
    """The color key for a map: only the kinds and statuses that appear on it."""
    present, statuses, sug = [], [], False
    cards = [c for a in m["activities"] for s in a["steps"] for c in s["details"]]
    order = (["pain", "joy", "question", "context", "workaround", "idea"] if journey
             else ["detail", "good", "better", "best", "recover"])
    have = {card_kind(c) for c in cards}
    kinds = ["activity", "step"] + [k for k in order if k in have]
    if "detail" in kinds and "good" in kinds:  # a plain detail and a "good" option share a color: one chip
        kinds.remove("detail")
        kinds[kinds.index("good")] = "good+detail"
    # context, workaround and idea share a color: show it once
    if journey and len([k for k in ("context", "workaround", "idea") if k in kinds]) > 1:
        kinds = [k for k in kinds if k not in ("workaround", "idea")]
    if any(c.get("built") for c in cards):
        statuses += ["built", "notyet"]
    if any(c.get("added") for c in cards):
        statuses.append("added")
    if any(c.get("learned") for c in cards):
        statuses.append("learned")
    sug = any(c.get("draft") for c in cards) or any(a.get("draft") for a in m["activities"]) or \
        any(s.get("draft") for a in m["activities"] for s in a["steps"])
    return color_key(kinds, statuses, sug)


VIEW_OVERRIDE = ""   # --view orientation
TAGINFO = {}   # F#/A#/D#/M# -> its words, so a card's back can show what its tags mean (set in render_html)


def card_back(c):
    """The back of a card as [[section, label, text], …]: status and tags first, then what's written on the back."""
    out = []
    st = []
    if c.get("built"):
        w = nice_when(c["built"])
        st.append("built" + (" " + w if w else ""))
    if c.get("added"):
        st.append("added after build")
    if c.get("learned"):
        st.append("changed because of what we learned")
    if st:
        out.append(["status", "Status", "; ".join(st)])
    if c.get("for"):
        out.append(["for", "For", ", ".join(c["for"])])
    risks = [t for t in c["tags"] if re.match(r"^[AFD]\d+$", t, re.I)]
    mets = [t for t in c["tags"] if re.match(r"^M\d+$", t, re.I)]
    for sec, text, date in c.get("back") or []:
        out.append([sec, dict(BACK_SECTIONS).get(sec, "Notes"), (date + ": " if date else "") + text])
    if risks:
        out.append(["risk", "Risks & questions", "; ".join(f"{t} {TAGINFO.get(t.upper(), '')}".strip() for t in risks)])
    if mets:
        out.append(["metrics", "Metrics", "; ".join(f"{t} {TAGINFO.get(t.upper(), '')}".strip() for t in mets)])
    order = [k for k, _ in BACK_SECTIONS]
    out.sort(key=lambda x: order.index(x[0]) if x[0] in order else 99)
    return out


def orient_view_html(m):
    """The orientation view of a big map (v0.16.0): activities with their steps hanging below, faint dots per step."""
    begin, end, _ = begin_end(m)
    cols = []
    n_steps = n_cards = 0
    for a in m["activities"]:
        if not a["steps"]:
            continue
        steps = ""
        for st in a["steps"]:
            ds = st["details"]
            n_steps += 1
            n_cards += len(ds)
            if ds:
                dots = "".join(f'<i class="{"b" if d.get("built") else "n"}" title="{E(d["text"])}"></i>' for d in ds)
                rels = sorted({(d["releases"][:1] or ["—"])[0] for d in ds})
                hint = f'<div class="om-hint">{dots}<span>{len(ds)} · {E(" ".join(rels))}</span></div>'
            else:
                hint = '<div class="om-hint"><span>no cards yet</span></div>'
            steps += f'<div class="om-step">{inline_md(st["title"])}{hint}</div>'
        cols.append(f'<div class="om-col"><div class="om-who">{E(a["who"])}</div>'
                    f'<div class="om-act">{inline_md(a["title"])}</div>{steps}</div>')
    b = f'<div class="om-begin" title="Begins">{inline_md(begin)}</div>' if begin else ""
    e = f'<div class="om-end" title="Ends">{inline_md(end)}</div>' if end else ""
    return (f'<div id="om" hidden><div class="om-row">{b}{"".join(cols)}{e}</div>'
            f'<p class="om-foot">{len(cols)} activities · {n_steps} steps · {n_cards} detail cards folded away. '
            f'The faint dots under each step are its cards (filled = built), with the releases they\'re in. '
            f'Switch to <b>Full map</b> to see the details and releases.</p></div>')


def render_map_grid(m, releases, users, measures, base_dir, journey=False):
    steps = [(ai, a, s) for ai, a in enumerate(m["activities"]) for s in a["steps"]]
    if not steps:
        return '<p class="empty">No steps mapped yet.</p>'
    cols = len(steps)
    begin, end, _ = begin_end(m)
    out = [f'<div class="grid" style="grid-template-columns: var(--lane) repeat({cols}, var(--cw)) var(--cw);">']
    # who row — only when the user changes
    out.append('<div class="lane-label">who</div>')
    prev = None
    for a in m["activities"]:
        if not a["steps"]:
            continue
        w = a["who"]
        cell = who_card(w, users, base_dir) if (w and w != prev) else ""
        prev = w or prev
        out.append(f'<div class="cellslot" style="grid-column: span {len(a["steps"])}">{cell}</div>')
    out.append('<div></div>')
    # activities row — one card at the first step
    out.append('<div class="lane-label">activities</div>')
    for a in m["activities"]:
        if not a["steps"]:
            continue
        out.append(f'<div class="card activity{draft_cls(a)}" data-act="{E(a["title"])}"><div class="ctext">{inline_md(a["title"])}</div></div>')
        for _ in a["steps"][1:]:
            out.append('<div></div>')
    out.append('<div></div>')
    # steps row — Begin circle at the left, End stop sign at the right
    if begin:
        out.append(f'<div class="beginwrap"><div class="begin{" draft" if m.get("draft_begin") else ""}" title="Begins">'
                   f'<span>{inline_md(begin)}</span></div></div>')
    else:
        out.append('<div class="lane-label">steps</div>')
    for _, _, s in steps:
        out.append(f'<div class="card step{draft_cls(s)}" data-step="{E(s["title"])}"><div class="ctext">{inline_md(s["title"])}</div></div>')
    if end:
        out.append(f'<div class="endwrap"><div class="stop{" draft" if m.get("draft_end") else ""}" title="Ends">'
                   f'<span>{inline_md(end)}</span></div></div>')
    else:
        out.append('<div></div>')

    def cell(cards, building=False, in_lane=False, step=None, rel=""):
        inner = []
        for c in cards:
            k = card_kind(c)
            tags = [t for t in c["tags"] if not (in_lane and RELEASE_RE.match(t)) and t.lower() not in ("good", "better", "best", "recover")]
            label = PALETTE[k][2] if k != "detail" else ""
            nb = " notyet" if building and not c.get("built") else ""
            # the verb phrase first; the kind (Good, Better…) goes small at the bottom with tags and status
            foot = (user_tags(c.get("for"), users, base_dir) + (f"<span class=ctype>{E(label)}</span>" if label else "")
                    + badges(tags) + card_status(c, building))
            back = "" if journey else f' data-back="{E(json.dumps(card_back(c)))}"'
            lc = " learned" if c.get("learned") else ""
            inner.append(f'<div class="card detail k-{k}{nb}{lc}{draft_cls(c)}" data-card="{E(c["text"])}"{back}>'
                         f'<div class="ctext">{inline_md(c["text"])}</div>'
                         f'{("<div class=cfoot>" + foot + "</div>") if foot else ""}</div>')
        attrs = f' data-step="{E(step)}" data-rel="{E(rel)}"' if step is not None and not journey else ""
        return f'<div class="cell"{attrs}>' + "".join(inner) + "</div>"

    if journey or not releases:
        out.append('<div class="lane-label">details</div>')
        for _, _, s in steps:
            out.append(cell(s["details"], step=s["title"]))
        out.append('<div></div>')
    else:
        rel_ids = [r["id"] for r in releases]
        for r in releases:
            mets = measure_names(field(r["fields"], "Metrics"), measures)
            mhtml = ("<div class='relmet'><b>Release metrics</b><ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in mets)
                     + "</ul></div>") if mets else ""
            lane = [[c for c in s["details"] if c["releases"] and c["releases"][0] == r["id"]] for _, _, s in steps]
            allc = [c for col in lane for c in col]
            nbuilt = sum(1 for c in allc if c.get("built"))
            building = nbuilt > 0
            prog = (f'<div class="relprog"><div class="relbar"><span style="width:{int(100 * nbuilt / max(1, len(allc)))}%"></span></div>'
                    f'{nbuilt} of {len(allc)} built</div>') if building else ""
            nlearned = sum(1 for c in allc if c.get("learned"))
            wwl = field(r["fields"], "What we learned")
            learned_html = ""
            if wwl or nlearned or field(r["fields"], "Released"):
                score = f'<div class="relscore">{nlearned} change{"" if nlearned == 1 else "s"} from learning</div>' if nlearned else ""
                learned_html = (f'<div class="relwwl"><b>What we learned</b>{score}'
                                + (f'<p>{inline_md(wwl)}</p>' if wwl else "")
                                + f'<a href="#learned-{E(r["id"].lower())}">the full story</a></div>')
            out.append(f'<div class="lane-label rel-label{draft_cls(r)}" data-rel="{E(r["id"])}" data-learned="{nlearned}">'
                       f'<div class="relname"><b>{E(r["id"])}</b> {inline_md(r["name"])}</div>{prog}{mhtml}{learned_html}</div>')
            for (_, _, st), col in zip(steps, lane):
                out.append(cell(col, building, True, st["title"], r["id"]).replace('class="cell"', 'class="cell lanecell"', 1))
            out.append('<div class="rel-label"></div>')
        out.append('<div class="lane-label rel-label"><div class="relname">not yet in a release</div></div>')
        for _, _, s in steps:
            out.append(cell([c for c in s["details"] if not c["releases"] or c["releases"][0] not in rel_ids], False, False, s["title"], "").replace('class="cell"', 'class="cell lanecell"', 1))
        out.append('<div class="rel-label"></div>')
    out.append("</div>")
    return "".join(out)


def release_output(r, m):
    """Cards in the release's slice, grouped by activity › step."""
    if not m:
        return []
    groups = []
    for a in m["activities"]:
        for s in a["steps"]:
            cards = [c["text"] for c in s["details"] if c["releases"] and c["releases"][0] == r["id"]]
            if cards:
                groups.append((f'{a["title"]} › {s["title"]}', cards))
    return groups


def render_release(r, m, measures):
    f = r["fields"]
    out_groups = release_output(r, m)
    output_html = ""
    if field(f, "Description"):
        output_html += f'<p>{inline_md(field(f, "Description"))}</p>'
    if out_groups:
        output_html += "".join(f'<div class="og"><span class="ogh">{E(g)}</span><ul>'
                               + "".join(f"<li>{inline_md(c)}</li>" for c in cards) + "</ul></div>"
                               for g, cards in out_groups)
    if not output_html:
        output_html = placeholder(f'Release {r["id"]}: Description', small=True)
    mets = measure_names(field(f, "Metrics"), measures)
    rk = f'Release {r["id"]}'
    ph = lambda fld: placeholder(f"{rk}: {fld}", small=True)
    met_html = ("<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in mets) + "</ul>") if mets else ph("Metrics")
    chain = (f'<div class="chain">'
             f'<div class="link z-solution"><h4>Output</h4>{output_html}</div><div class="arrow">→</div>'
             f'<div class="link z-value"><h4>Target outcome</h4>{("<p>" + inline_md(field(f, "Target outcome", "Outcomes", "Outcome")) + "</p>") if field(f, "Target outcome", "Outcomes", "Outcome") else ph("Target outcome")}</div>'
             f'<div class="arrow">→</div><div class="link z-value"><h4>Metrics</h4>{met_html}</div><div class="arrow">→</div>'
             f'<div class="link z-value"><h4>Impact</h4>{("<p>" + inline_md(field(f, "Impact")) + "</p>") if field(f, "Impact") else ph("Impact")}</div></div>')
    wwl_fields = [(l, v) for l, v in f if l.lower() in ("released", "results", "how it felt", "surprises", "what we learned", "decision")]
    if wwl_fields:
        lcards = [c["text"] for a in (m or {}).get("activities", []) for s_ in a["steps"] for c in s_["details"]
                  if c.get("learned") and c["releases"] and c["releases"][0] == r["id"]]
        chain = chain + (
            f'<div class="link z-learned wwl" id="learned-{E(r["id"].lower())}"><h4>What we learned</h4>'
            + "".join(f"<p><strong>{E(l)}:</strong> {inline_md(v)}</p>" for l, v in wwl_fields)
            + (f'<p><strong>{len(lcards)} change{"" if len(lcards) == 1 else "s"} from learning:</strong></p><ul>'
               + "".join(f"<li>{inline_md(x)}</li>" for x in lcards) + "</ul>" if lcards else "")
            + "</div>")
    shown = {"description", "target outcome", "outcomes", "outcome", "metrics", "impact", "target users",
             "released", "results", "how it felt", "surprises", "what we learned", "decision"}
    rest = "".join(f"<li><strong>{E(l)}:</strong> {inline_md(v)}</li>" for l, v in f if l.lower() not in shown)
    rest += "".join(f"<li>{inline_md(x)}</li>" for x in r["loose"])
    tu = field(f, "Target users")
    shown_in_box = [x for x, filled in (("Metrics", bool(mets)), ("Target outcome", bool(field(f, "Target outcome", "Outcomes", "Outcome"))),
                                        ("Impact", bool(field(f, "Impact"))), ("Description", bool(out_groups or field(f, "Description")))) if not filled]
    pend = [d for d in pending_for(f'Release {r["id"]}') if not any(_where_matches(d["where"], f'Release {r["id"]}: {x}') for x in shown_in_box)]
    extra_ph = "".join(f'<li><b>{E(d["id"])}</b> {inline_md(d["topic"])} <span class=phskip>({E(d["status"])})</span></li>' for d in pend)
    kind = f'<span class="rkind">{E(r["kind"])}</span>' if r["kind"] else ""
    dc = " draft" if r.get("draft") else ""
    return (f'<div class="release{dc}"><h3>{DRAFT_BADGE if dc else ""}{E(r["id"])}: {inline_md(r["name"])} {kind}</h3>'
            f'{f"<div class=tusers><strong>Target users:</strong> {inline_md(tu)}</div>" if tu else ""}'
            f'{chain}{f"<ul class=rrest>{rest}</ul>" if rest else ""}'
            + (('<div class="rewrite"><div class="rwlab">Suggested rewrites</div><ul>'
                + "".join(f"<li><strong>{E(l)}:</strong> {inline_md(v)}</li>" for l, v in r["rewrites"].items()) + "</ul></div>")
               if r.get("rewrites") else "")
            + f'{f"<div class=ph phsmall><div class=phlabel>Discussions for this release</div><ul>{extra_ph}</ul></div>" if extra_ph else ""}</div>')


def render_dev(plan):
    f = plan["fields"]
    head = "".join(f"<li><strong>{E(l)}:</strong> {inline_md(v)}</li>" for l, v in f)
    head += "".join(f"<li>{inline_md(x)}</li>" for x in plan["loose"])
    rows, warn = [], []
    for c in plan["cards"]:
        ph = c["phases"]
        if not ph["opening"] and not ph["mid"] and ph["end"]:
            warn.append(c["card"])
        cells = "".join("<td>" + ("<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in ph[p]) + "</ul>" if ph[p] else
                                  ("<span class=empty>not played yet</span>" if p == "opening" else "")) + "</td>"
                        for p in DEV_PHASES)
        note = "".join(f"<div class=small>{inline_md(x)}</div>" for x in c["other"])
        rows.append(f"<tr><td><strong>{inline_md(c['card'])}</strong>{note}</td>{cells}</tr>")
    table = ("<table class='dev'><thead><tr><th>Card</th><th>Opening game</th><th>Mid game</th><th>End game</th></tr></thead>"
             f"<tbody>{''.join(rows)}</tbody></table>") if rows else ""
    w = (f'<p class="warn">New cards first played in end game: {", ".join(E(x) for x in warn)}. '
         f'End game is for refining what is already built.</p>') if warn else ""
    return f'<div class="devplan{" draft" if plan.get("draft") else ""}"><h3>{DRAFT_BADGE if plan.get("draft") else ""}{inline_md(plan["title"])}</h3><ul>{head}</ul>{table}{w}</div>'


CSS = """
:root{--paper:#faf8f3;--ink:#1f2328;--muted:#6b6f76;--line:#e3dfd6;--cw:150px;--ch:90px;--lane:150px;
--act:#f6a04d;--step:#5aa9e6;--det:#ffe680;--pain:#ff9a9a;--joy:#9be3a5;--ctx:#e8e8e8;
--zr:#fde3e3;--zb:#dcebf8;--zg:#e6f4dc;--hr:#fdf0f0;--hb:#eef4fb;--hg:#f1f9ec}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);
font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header{padding:1.5rem 2rem .5rem}h1{margin:0;font-size:1.6rem}header p{margin:.25rem 0 0;color:var(--muted)}
section{padding:.6rem 2rem 1rem}h2{font-size:1.15rem;margin:1.2rem 0 .7rem;border-bottom:1px solid var(--line);padding-bottom:.3rem}
h3{font-size:1rem;margin:.6rem 0 .5rem}
.panel{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.8rem 1rem}
.panel ul,.release ul,.devplan ul{margin:.2rem 0;padding-left:1.1rem}
.empty{color:var(--muted);font-style:italic}.small{font-size:.8rem;color:var(--muted)}
/* epic canvas */
.framerow{display:flex;gap:1.4rem;align-items:flex-start;flex-wrap:wrap}
.fcanvas{flex:1 1 760px;min-width:0;max-width:1150px}.fhyp{flex:0 1 400px;min-width:300px}
.fhyp .hyp{font-size:1.05rem;line-height:1.85}
.fhyps{flex:1 1 820px}.hypset{display:flex;gap:1rem;flex-wrap:wrap;align-items:flex-start}.hypone{flex:1 1 380px;min-width:300px;max-width:520px}
.hypfor{font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#5c564b;margin:0 0 .3rem}
.canvas{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));grid-template-rows:minmax(130px,auto) minmax(130px,auto) minmax(120px,auto);
grid-template-areas:"users problems solution value metrics" "users today solution adoption metrics" "challenges challenges budget impact impact";
border:4px solid #3b3b3b;background:#3b3b3b;gap:3px;max-width:1150px}
.cbox{padding:.5rem .65rem;background:#fff;min-width:0;overflow-wrap:anywhere}.cbox h4{margin:0 0 .35rem;font-size:1rem;line-height:1.15}
.cbox .cval{font-size:.88rem}.cbox.dense .cval{font-size:.8rem;line-height:1.3}.cbox.dense2 .cval{font-size:.74rem;line-height:1.25}.z-problem{background:#f5f5f5;box-shadow:inset 0 0 0 2px #c0504d}.z-solution{background:#f5f5f5;box-shadow:inset 0 0 0 2px #3b6fb6}.z-value{background:#f5f5f5;box-shadow:inset 0 0 0 2px #3f8f4f}
/* hypothesis */
.hyp{background:#fff;border:1px solid var(--line);border-radius:8px;padding:1rem 1.4rem;font-size:1.2rem;line-height:1.9;max-width:1150px}
.hypwe{margin-bottom:.3rem}.hyprows{display:grid;grid-template-columns:max-content 1fr;align-items:stretch}
.hyplab{font-size:.72rem;font-weight:700;color:#6b6b6b;padding:.45rem .8rem .2rem 0;text-transform:none}
.hyppart{padding:.3rem .6rem;line-height:1.4}.cval ul{margin:.2rem 0 .2rem 1.1rem;padding:0}.cval div{margin:.1rem 0}
.phlater{font-size:.8rem;color:#6b6b6b;margin:.4rem 0 0}
.hl{padding:.08rem .35rem;border-radius:4px}.hl-r{background:var(--hr)}.hl-b{background:var(--hb)}.hl-g{background:var(--hg)}
.hyppart.hl-r{background:#fde3e3;border-left:5px solid #d64545}.hyppart.hl-b{background:#dcebf8;border-left:5px solid #2f7fc9}.hyppart.hl-g{background:#e6f4dc;border-left:5px solid #3c9a46}
/* user cards */
.users{display:flex;flex-wrap:wrap;gap:1.2rem;align-items:flex-start}
.uwrap{display:flex;flex-direction:column;gap:.3rem}
.ukind{font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#5c564b;display:flex;gap:.4rem;align-items:center}
.ukind .dbadge{margin-top:0;text-transform:none;letter-spacing:.01em}
.ucard{background:#fff;border:4px solid #111;border-radius:6px;box-shadow:5px 6px 0 #d8d8d8;padding:.8rem 1rem;
font-family:"Comic Neue","Chalkboard SE","Comic Sans MS","Marker Felt","Trebuchet MS",sans-serif}
.utype{width:280px;padding:.6rem .8rem}.utype .uname{font-size:1.15rem}
.uprofile{width:500px}.uhead{display:flex;align-items:baseline;gap:.7rem;margin-bottom:.5rem;flex-wrap:wrap;
border-bottom:3px solid #111;padding-bottom:.35rem}
.uname{font-size:1.5rem;font-weight:800;font-style:italic;text-transform:uppercase;letter-spacing:.02em}
.urole{font-size:.85rem;text-transform:uppercase;letter-spacing:.06em}
.ugrid{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:auto auto;gap:0;border:3px solid #111;border-radius:4px}
.uq{padding:.5rem .6rem;min-width:0;overflow-wrap:anywhere}.ugrid .uq:nth-child(1),.ugrid .uq:nth-child(3){border-right:3px solid #111}
.ugrid .uq:nth-child(1),.ugrid .uq:nth-child(2){border-bottom:3px solid #111}
.upic{display:flex;justify-content:center;align-items:center}
.uq h5{margin:0 0 .2rem;font-size:.95rem;text-transform:uppercase;color:#555}.uq p{margin:0;font-size:.85rem;text-transform:uppercase;line-height:1.3}
.utype-body{display:flex;gap:.7rem;align-items:center}.utype-body p{margin:0;font-size:.9rem}
.uother{font-size:.8rem;margin:.5rem 0 0}.upersona{font-size:.85rem;margin:.5rem 0 0}
/* maps */
.scroll{overflow-x:auto;padding-bottom:1rem}
.grid{display:grid;gap:10px;align-items:start;width:max-content}
.lane-label{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;padding:.3rem .2rem}
.rel-label{text-transform:none;letter-spacing:0;color:var(--ink);font-size:.8rem;border-top:3px dashed #9aa0a6;padding-top:.5rem;align-self:stretch}
.relname{margin-bottom:.3rem}.relmet{font-size:.72rem}.relmet ul{margin:.15rem 0 0;padding-left:1rem}
.cellslot{min-height:1px}
.who{width:58px;height:82px;background:#fff;border:2px solid #444;border-radius:6px;box-shadow:2px 2px 0 #ccc;
display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:3px 2px;overflow:hidden}
.whos{display:flex;gap:6px;align-items:flex-start}.whopic{width:44px;height:44px;display:flex;align-items:center;justify-content:center;overflow:hidden;border-radius:4px}
.whopic img{width:44px!important;height:44px!important}.whoname{font-size:.58rem;line-height:1.05;text-align:center;font-weight:600}
/* cards: a very light background for the words, a heavy colored edge on the left, text at the top, status at the bottom */
.card{width:var(--cw);min-height:var(--ch);border-radius:4px;padding:.45rem .55rem .4rem .7rem;
background:var(--bg,#fff);border:1px solid rgba(0,0,0,.08);border-left:6px solid var(--edge,#8a877f);
box-shadow:0 1px 2px rgba(0,0,0,.12);word-wrap:break-word;font-size:.85rem;line-height:1.25;
display:flex;flex-direction:column;justify-content:flex-start}
.ctext{flex:0 0 auto}.ctype{font-size:.58rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:var(--edge)}
.cfoot{margin-top:auto;padding-top:.35rem;display:flex;flex-wrap:wrap;gap:.2rem .3rem;align-items:center}
.activity{--bg:#ffead3;--edge:#e07b1f;font-weight:700;font-size:.92rem}.step{--bg:#e2eefb;--edge:#2f7fc9;font-weight:600;color:#0e2c48}
.cell{display:flex;flex-direction:column;gap:8px;min-height:1rem}
.k-detail,.k-good{--bg:#fff7cf;--edge:#d1a400}.k-better{--bg:#e3f3e1;--edge:#3c9a46}.k-best{--bg:#ede5fa;--edge:#7e57c2}
.k-recover,.k-pain{--bg:#fde5e5;--edge:#d64545}.k-joy{--bg:#e3f3e1;--edge:#3c9a46}.k-question{--bg:#ede5fa;--edge:#7e57c2}
.k-context,.k-workaround,.k-idea{--bg:#f1f0ec;--edge:#8a877f}
.k-good .ctype{color:#8a6d00}
.card.notyet{opacity:.78;border-style:dashed;border-left-style:solid}
.cstat{font-size:.66rem;font-weight:700;white-space:nowrap}
.utag{display:inline-flex;align-items:center;gap:3px;border:1px solid #9a968d;border-radius:9px;background:#fff;color:#2c2c2a;
font-size:.64rem;font-weight:600;line-height:1.1;padding:1px 6px 1px 3px;max-width:100%}.utag svg,.utag img{width:14px!important;height:14px!important;flex:0 0 14px}
.utag span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.st-built{color:#2e7d32}.st-notyet{color:#6b6f76;font-weight:600}.st-added{color:#00897b}
.badges{margin-top:auto;padding-top:.3rem}
/* the color key */
.ckey{display:flex;flex-wrap:wrap;gap:.35rem .5rem;align-items:center;font-size:.75rem;margin:.4rem 0 .6rem;color:#3a3d42}
.ckey b{margin-right:.2rem;text-transform:uppercase;letter-spacing:.06em;font-size:.68rem;color:var(--muted)}
.kchip{background:var(--bg);border:1px solid rgba(0,0,0,.1);border-left:5px solid var(--edge);border-radius:3px;padding:.05rem .45rem}
.kchip.ksug{--bg:#fff;--edge:#8a877f;outline:2px dashed #8a877f;outline-offset:1px}
.kstat{font-weight:700;padding:.05rem .2rem}
/* panels: a movable card holding a lot of information, with a clear bold title */
.xpanel{background:#fff;border:1px solid var(--line);border-left:6px solid var(--edge);border-radius:6px;padding:.7rem 1rem .8rem;max-width:1150px}
.xtitle{font-weight:800;font-size:1.12rem;letter-spacing:.01em}.xsum{color:var(--muted);font-size:.8rem;margin-left:.6rem;font-weight:400}
.xbody{margin-top:.5rem}.xbody table{margin-top:0}
details.xpanel>summary{cursor:pointer;list-style:none;display:flex;align-items:baseline}
details.xpanel>summary::-webkit-details-marker{display:none}
details.xpanel>summary::before{content:"▸";display:inline-block;width:1.1rem;color:var(--edge);font-size:1rem;transition:transform .15s}
details.xpanel[open]>summary::before{transform:rotate(90deg)}
section>.xpanel+.xpanel,section>details.xpanel{margin-top:.8rem}
/* what we've built */
.bhist{display:flex;flex-direction:column;gap:.55rem;border-left:3px solid #d9e8d9;margin-left:.4rem;padding-left:1rem}
.bh{position:relative}.bh::before{content:"";position:absolute;left:-1.45rem;top:.25rem;width:11px;height:11px;border-radius:50%;
background:#fff;border:2.5px solid #2e7d32}.bh.bhrel::before{background:#2e7d32}
.bhwhen{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}.bhwhat{font-weight:700}
.bh ul{margin:.15rem 0 0;padding-left:1.1rem;font-size:.85rem}
.relprog{font-size:.72rem;color:#2e7d32;font-weight:700;margin:.2rem 0 .35rem}
.relbar{height:6px;background:#e6ebe6;border-radius:3px;overflow:hidden;margin-bottom:.15rem;width:120px}.relbar span{display:block;height:100%;background:#2e7d32}.b{display:inline-block;font-size:.62rem;padding:0 .28rem;margin:0 .18rem .1rem 0;border-radius:3px;background:rgba(0,0,0,.08)}
.b.rel{background:#1f2328;color:#fff}.b.gbb{background:#d9ecff}.b.rec{background:#ffd9d9}.b.asm{background:#ffe0b3}.b.mes{background:#d6f5dd}.b.hole{background:#f3c6ff}
.legend{font-size:.78rem;color:var(--muted)}
/* releases */
.release{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.8rem 1rem;margin-bottom:1rem;max-width:1150px}
.rkind{font-size:.75rem;font-weight:500;background:#eee;border-radius:10px;padding:.1rem .5rem;margin-left:.4rem}
.tusers{background:var(--zr);border-radius:6px;padding:.4rem .6rem;margin-bottom:.6rem;font-size:.9rem}
.chain{display:grid;grid-template-columns:1.6fr auto 1fr auto 1fr auto 1fr;align-items:stretch;gap:.3rem}
.link{border-radius:6px;padding:.5rem .6rem;font-size:.86rem}.link h4{margin:0 0 .3rem;font-size:.9rem}.link p{margin:0}
.arrow{align-self:center;font-size:1.3rem;color:#888}.og{margin:.25rem 0}.ogh{font-size:.75rem;color:var(--muted)}
.rrest{font-size:.85rem;margin-top:.6rem!important}
/* dev strategy */
.devplan{background:#fff;border:1px solid var(--line);border-radius:8px;padding:.8rem 1rem;margin-bottom:1rem;max-width:1150px}
.warn{background:#fff3cd;border-radius:6px;padding:.4rem .6rem;font-size:.85rem}
table{border-collapse:collapse;background:#fff;width:100%;font-size:.85rem;margin:.4rem 0}
th,td{border:1px solid var(--line);padding:.35rem .5rem;text-align:left;vertical-align:top}th{background:#f0ede6}
td ul{margin:0;padding-left:1rem}
.rabar{display:flex;gap:.6rem;align-items:center;margin-bottom:.6rem;font-size:.85rem}
.rabar button{font:inherit;padding:.35rem .8rem;border-radius:6px;border:1px solid #bbb;background:#fff;cursor:pointer}
.rabar #ra-play{background:#1f2328;color:#fff;border-color:#1f2328}
.narr p{margin:0 0 .8rem}.narr{background:#fff;border:1px solid var(--line);border-radius:8px;padding:1rem;max-width:52rem}
footer{padding:1rem 2rem 2rem;color:var(--muted);font-size:.78rem}
.ph{border:2px dashed #b9b2a3;border-radius:8px;padding:.6rem .8rem;background:repeating-linear-gradient(-45deg,#fbfaf6,#fbfaf6 10px,#f4f1ea 10px,#f4f1ea 20px);max-width:1150px}
.ph.skipped{border-color:#d8a24a;background:repeating-linear-gradient(-45deg,#fffaf0,#fffaf0 10px,#fbf0dc 10px,#fbf0dc 20px)}
.phlabel{font-weight:700;font-size:.9rem;color:#5c564b}.ph.skipped .phlabel{color:#8a5a12}
.ph p{margin:.3rem 0 0;color:#5c564b}.ph ul{margin:.3rem 0 0;padding-left:1.1rem}.phwhy,.phskip{color:var(--muted);font-size:.85em}
.phsmall{padding:.35rem .5rem;border-width:1.5px;font-size:.82rem}.phsmall .phlabel{font-size:.78rem}
.disc tr.d-skip td{background:#fffaf0}
.lanecell{border-top:3px dashed #9aa0a6;padding-top:.5rem;align-self:stretch}
.beginwrap,.endwrap{display:flex;align-items:center;justify-content:center;min-height:var(--ch)}
.begin{width:118px;height:118px;border-radius:50%;background:#7cc68a;border:3px solid #2f7a3e;display:flex;align-items:center;justify-content:center;
text-align:center;padding:12px;font-size:.78rem;font-weight:600;color:#123d1b;line-height:1.15;box-shadow:0 1px 3px rgba(0,0,0,.2)}
.stop{width:122px;height:122px;background:#d83a34;color:#fff;display:flex;align-items:center;justify-content:center;text-align:center;
padding:16px;font-size:.76rem;font-weight:700;line-height:1.15;clip-path:polygon(30% 0,70% 0,100% 30%,100% 70%,70% 100%,30% 100%,0 70%,0 30%)}
.begin.draft,.stop.draft{opacity:.75}
/* Claude's suggestions that haven't been kept yet: a dashed outline, explained in the color key. Never the word "draft". */
.draft{outline:2px dashed #8a877f;outline-offset:2px}
.cbox.draftbox{outline:2px dashed #8a877f;outline-offset:-4px}.hyp.draft{outline:2px dashed #8a877f}
.release.draft,.devplan.draft{outline:2px dashed #8a877f}.disc tr.d-done td{color:var(--muted)}
"""


# ---------------------------------------------------------------- evidence board (Claude Whiteboard) export

def _svg_for_board(svg):
    """Turn an inline SVG into a Whiteboard image src (one line, single quotes, no '#')."""
    s = svg.replace('"', "'")
    s = re.sub(r"<svg ", "<svg xmlns='http://www.w3.org/2000/svg' ", s, count=1)
    s = re.sub(r"^(<svg[^>]*?) width='\d+' height='\d+'", r"\1", s, count=1)
    s = s.replace(" aria-hidden='true'", "")
    s = s.replace("#", "%23").replace("\n", " ")
    return "data:image/svg+xml," + s


DRAFT_TAG = ""  # never the word "draft" on the board: Claude's suggestions get a gray outline, explained in the color key


PAD = 8   # inside margin on Whiteboard cards: small, so the words sit close to the edges


def tight_height(text, w, px):
    """Just enough height for words laid over a block (top and bottom margins of PAD)."""
    per_line = max(8, int((w - 2 * PAD) / (px * 0.52)))
    lines = sum(max(1, -(-len(line) // per_line)) for line in (text or "").split("\n"))
    return int(lines * px * 1.5 + 2 * PAD)


STICK_FIGURES = ("person-1.png", "person-2.png", "person-3.png")
STICK_SIZES = {"person-1.png": (107, 274), "person-2.png": (124, 233), "person-3.png": (155, 250), "group.png": (342, 296)}


def stick_figure(seed):
    """One of Jeff's own stick figures (shared/images/stick-figures/), the same one every time for the same user."""
    return STICK_FIGURES[_h(seed) % len(STICK_FIGURES)]


def fit_height(text, w, px):
    """Height a Whiteboard block needs for its words: about half the font size per letter, 1.5× per line, plus padding."""
    per_line = max(8, int((w - 28) / (px * 0.55)))
    lines = 0
    for line in (text or "").split("\n"):
        lines += max(1, -(-len(line) // per_line))
    return int(lines * px * 1.55 + 36)


SECTION_HEAD = 96   # room for a section's board-text heading


def whiteboard_progress(p, add, x0, y0, width):
    """The progress map on the Whiteboard: the hub (split framing dot, Explore above, users and today's journey
    below as a triangle), then a line of evenly spaced steps, envision and the any-time pair. Returns the bottom y.
    The Whiteboard can't draw half circles, so the split dot is two touching dots: problem (red), solution (blue)."""
    import math
    pr = p["progress"]
    st = pr["steps"]
    sc = width / 1170
    X = lambda v: x0 + v * sc
    Yc = lambda v: y0 + 40 + v * sc
    def fill(k, pal):
        s0 = st[k][0]
        return PM[pal][0] if s0 == "done" else PM[pal][1] if s0 == "open" else "#ffffff"
    Dd = 34
    def dot(cx, cy, k, pal, d=Dd):
        return add({"type": "shape", "kind": "ellipse", "x": X(cx) - d / 2, "y": Yc(cy) - d / 2, "w": d, "h": d,
                    "color": fill(k, pal), "stroke": PM[pal][2], "text": ""})
    def label(cx, cy, k, w=150):
        note = st[k][1]
        add({"type": "text", "x": X(cx) - w / 2, "y": Yc(cy) + Dd / 2 + 8,
             "text": f"**{STEP_LABELS.get(k, k)}**" + (f"\n{_plain(note)}" if note else ""), "size": "small", "wrap": w, "textAlign": "center"})
        if pr["now"] == k:
            add({"type": "text", "x": X(cx) + Dd / 2 + 6, "y": Yc(cy) - Dd / 2 - 4, "text": "**◀ now**", "size": "small"})
    add({"type": "text", "x": x0, "y": y0 - 40, "text": "**Where we are**", "size": "title"})
    D, C = 160, (300, 265)
    ctx = C[0] - D
    xs = [C[0] + D * i for i in range(1, 6)]
    T = 190
    ROW2 = C[1] + T * 3 ** 0.5 / 2
    U, J = (C[0] - T / 2, ROW2), (C[0] + T / 2, ROW2)
    add({"type": "text", "x": X(ctx - 30), "y": Yc(30), "text": "**Understand needs**", "size": "body", "color": "#8a5555"})
    add({"type": "text", "x": X(xs[0] - 15), "y": Yc(30), "text": "**Choose solution · tell the story · slice · build · learn**",
         "size": "body", "color": "#4f6f8f"})
    add({"type": "stroke", "x": X(ctx), "y": Yc(C[1]), "points": [0, 0, (xs[4] - ctx) * sc, 0], "color": "#d8d4cc", "width": 4})
    ids = {}
    ids["ctx"] = dot(ctx, C[1], "Get some context", "g")
    label(ctx, C[1], "Get some context")
    # the split framing dot: two touching dots
    ids["prob"] = add({"type": "shape", "kind": "ellipse", "x": X(C[0]) - 2 * Dd + 4, "y": Yc(C[1]) - Dd, "w": 2 * Dd - 4, "h": 2 * Dd,
                       "color": fill("Frame the problem", "r"), "stroke": PM["r"][2], "text": ""})
    ids["sol"] = add({"type": "shape", "kind": "ellipse", "x": X(C[0]), "y": Yc(C[1]) - Dd, "w": 2 * Dd - 4, "h": 2 * Dd,
                      "color": fill("Frame the solution", "b"), "stroke": PM["b"][2], "text": ""})
    add({"type": "text", "x": X(C[0]) - 90, "y": Yc(C[1]) + Dd + 6, "text": "**Frame your idea**\nproblem · solution",
         "size": "small", "wrap": 180, "textAlign": "center"})
    if pr["now"] in ("Frame the problem", "Frame the solution"):
        add({"type": "text", "x": X(C[0]) + 2 * Dd + 4, "y": Yc(C[1]) - Dd, "text": "**◀ now**", "size": "small"})
    # explore above, with arrows up from the problem half and back down into the solution half
    ek = "Explore possible solutions"
    ids["exp"] = dot(C[0], 120, ek, "b")
    add({"type": "text", "x": X(C[0]) - 80, "y": Yc(120) - Dd / 2 - 52, "text": "**Explore possible solutions**", "size": "small", "wrap": 160, "textAlign": "center"})
    if st[ek][1]:
        add({"type": "text", "x": X(C[0]) + Dd / 2 + 8, "y": Yc(120) - 8, "text": _plain(st[ek][1]), "size": "small", "wrap": 140})
    if pr["now"] == ek:
        add({"type": "text", "x": X(C[0]) + Dd / 2 + 8, "y": Yc(120) - Dd / 2 - 24, "text": "**◀ now**", "size": "small"})
    add({"type": "arrow", "from": ids["prob"], "to": ids["exp"], "fromSide": "top", "toSide": "left", "color": PM["b"][2]})
    add({"type": "arrow", "from": ids["exp"], "to": ids["sol"], "fromSide": "right", "toSide": "top", "color": PM["b"][2]})
    # the triangle below: users, today's journey, back up to framing
    ids["users"] = dot(U[0], U[1], "Dig deeper on users", "r")
    label(U[0], U[1], "Dig deeper on users")
    ids["journey"] = dot(J[0], J[1], "Map your users' journey today", "r")
    label(J[0], J[1], "Map your users' journey today")
    add({"type": "arrow", "from": ids["prob"], "to": ids["users"], "fromSide": "bottom", "toSide": "top", "color": PM["r"][2]})
    add({"type": "arrow", "from": ids["users"], "to": ids["journey"], "fromSide": "right", "toSide": "left", "color": PM["r"][2]})
    add({"type": "arrow", "from": ids["journey"], "to": ids["sol"], "fromSide": "top", "toSide": "bottom", "color": PM["r"][2]})
    # the line
    for x, k in zip(xs, TIMELINE[3:]):
        ids[k] = dot(x, C[1], k, "b")
        label(x, C[1], k)
    add({"type": "arrow", "from": ids[TIMELINE[7]], "to": ids[TIMELINE[5]], "fromSide": "top", "toSide": "top", "color": PM["b"][2]})
    add({"type": "text", "x": X(xs[2]), "y": Yc(120), "text": "**After each release: learn, then re-plan**", "size": "small",
         "color": "#4f6f8f", "wrap": (xs[4] - xs[2]) * sc})
    ex = xs[0] + D / 2
    ids["env"] = dot(ex, ROW2, "Envision your solution", "b")
    label(ex, ROW2, "Envision your solution")
    add({"type": "arrow", "from": ids[TIMELINE[3]], "to": ids["env"], "fromSide": "bottom", "toSide": "top", "color": PM["b"][2]})
    # any time: both sides (two small touching dots each)
    add({"type": "shape", "kind": "rect", "x": X(ex + D / 2 + 5), "y": Yc(ROW2 - 52), "w": (2 * D - 10) * sc, "h": 150 * sc,
         "color": "#f1f0ec", "stroke": "#f1f0ec", "text": ""})
    add({"type": "text", "x": X(ex + D / 2 + 15), "y": Yc(ROW2 - 46), "text": "**Any time, as often as you like**", "size": "small", "color": "#5f5a50"})
    for x, k in ((ex + D, "Identify metrics"), (ex + 2 * D, "Test confidence & find your next best test")):
        add({"type": "shape", "kind": "ellipse", "x": X(x) - 22, "y": Yc(ROW2) - 11, "w": 22, "h": 22, "color": fill(k, "r"), "stroke": PM["r"][2], "text": ""})
        add({"type": "shape", "kind": "ellipse", "x": X(x), "y": Yc(ROW2) - 11, "w": 22, "h": 22, "color": fill(k, "b"), "stroke": PM["b"][2], "text": ""})
        label(x, ROW2, k)
    # key, under the hub
    ky = Yc(ROW2) + 130
    keys = [("Not started", "#ffffff", "#8b867c"), ("Started — more to do (or satisficed)", "#e4e1da", "#8b867c"),
            ("Mostly done", "#8b867c", "#8b867c"), ("Problem side", PM["r"][0], PM["r"][2]),
            ("Solution side", PM["b"][0], PM["b"][2]), ("The start", PM["g"][0], PM["g"][2])]
    kx = x0
    for lab, bg, bd in keys:
        add({"type": "shape", "kind": "ellipse", "x": kx, "y": ky, "w": 18, "h": 18, "color": bg, "stroke": bd, "text": ""})
        add({"type": "text", "x": kx + 24, "y": ky - 2, "text": lab, "size": "small"})
        kx += 40 + 9 * len(lab)
    pdf = pdf_link(p)
    if pdf and pdf.startswith("http"):
        add({"type": "link", "href": pdf, "title": "Download the summary (PDF)", "kind": "web", "x": x0 + 420, "y": y0 - 36})
    return ky + 60


def whiteboard_envision(p, add, shape, y):
    """Envision the experience on the Whiteboard: the narrative, link cards to the comic and screens. Returns the new y."""
    add({"type": "text", "x": 0, "y": y, "text": "**Envision the experience**", "size": "title"})
    y += 100
    add({"type": "text", "x": 0, "y": y, "size": "small", "wrap": 1100,
         "text": "*Three ways to picture it, in rising fidelity: words, then people, then screens. Do it any time; after the release strategy, aim it at a release.*"})
    y += 50
    narr = p.get("narrative") or ""
    body = "**The narrative**\n" + (narr if narr else "*Not told yet. Ask Claude to tell the story.*")
    hh = fit_height(body, 900, 14)
    shape(0, y, 900, hh, body, "#fafafa", "rect", "small", False, "left")
    lx = 960
    exp = [x for x in (p.get("experience") or []) if not re.match(r"\*\*(Board|Evidence board):?\*\*", x) and "pdf" not in x.lower()]
    ly = y
    add({"type": "text", "x": lx, "y": ly, "text": "**Design comic and UI screens**", "size": "body"})
    ly += 40
    found = False
    for line in exp:
        m = re.search(r"\[([^\]]+)\]\((https?://\S+?)\)", line) or re.search(r"()(https?://\S+)", line)
        if m:
            found = True
            href = m.group(2)
            title = m.group(1) or re.sub(r"\*\*|\(.*?\)|\[|\]", "", line).strip(" -:")[:80]
            kind = "design" if "claude.ai/artifact" in href and re.search(r"comic|screen|design|storyboard", line, re.I) else "web"
            add({"type": "link", "href": href, "title": title, "kind": kind, "x": lx, "y": ly})
            if re.search(r"\[needs refresh\]", line, re.I):
                add({"type": "text", "x": lx + 330, "y": ly + 10, "text": "**Needs a refresh**", "size": "small", "color": "#8a5a00"})
            ly += 110
        else:
            add({"type": "text", "x": lx, "y": ly, "text": re.sub(r"\*\*", "", line), "size": "small", "wrap": 520})
            ly += 40
    if not exp:
        add({"type": "text", "x": lx, "y": ly, "size": "small", "wrap": 520,
             "text": "*No comic or screens yet. Ask for a design comic (it opens on a Design canvas) or UI screens. For something clickable, try prototype-a-release, or Lovable if you connect it.*"})
        ly += 80
    return max(y + hh, ly) + 120


def whiteboard_elements(doc):
    """Elements for a Claude Whiteboard evidence board, in the Whiteboard element format.
    Returns {"meta": {...}, "elements": {id: element}, "notes": [...]}. Ids are e1, e2, … in back-to-front order."""
    p, meta = doc["parsed"], doc["meta"]
    els, order, notes = {}, [], []
    DRAFT_STROKE = STATUS_COLORS["suggestion"]

    def add(el):
        eid = f"e{len(order) + 1}"
        els[eid] = el
        order.append(eid)
        return eid

    def shape(x, y, w, h, text, color, kind="rect", size="small", draft=False, align=None, overlay=None, footer=None, pic_room=0, fixed=False):
        """A block. House style: words top- and left-aligned. A Whiteboard block always centres its own words
        top-to-bottom, so for rect/rounded blocks the words go in a text element laid over an empty block,
        grouped with it so they move together. `footer` is a small gray line at the bottom (kind label, status)."""
        if overlay is None:
            overlay = kind in ("rect", "rounded") and bool(text or footer)
        if overlay and not fixed:
            # laid-over words don't make the block grow by themselves, so size it for them
            px = {"small": 14, "body": 16, "large": 28}.get(size, 14)
            h = max(h, tight_height(text, w - (pic_room or 0), px) + (22 if footer else 0))
        el = {"type": "shape", "kind": kind, "x": x, "y": y, "w": w, "h": h, "color": color, "size": size,
              "text": "" if overlay else text}
        if draft:
            el["stroke"] = DRAFT_STROKE
        if align and not overlay:
            el["textAlign"] = align
        if not overlay:
            return add(el)
        g = f"g{len(order) + 1}"
        el["groups"] = [g]
        eid = add(el)
        if text:
            add({"type": "text", "x": x + PAD, "y": y + PAD - 2, "text": text, "size": size,
                 "wrap": w - 2 * PAD - (pic_room or 0), "groups": [g]})
        if footer:
            add({"type": "text", "x": x + PAD, "y": y + h - 22, "text": footer, "size": "small", "wrap": w - 2 * PAD,
                 "color": "#6b6b6b", "groups": [g]})
        return eid

    def picture(x, y, w, h, u, group=None):
        """A user's picture inside their card: their own picture, a droid for systems and agents,
        or one of Jeff's stick figures for people (uploaded — see notes)."""
        extra = {"groups": [group]} if group else {}
        if u["kind"] in ("system", "agent"):
            side = min(w, h)
            return add({"type": "image", "x": x + (w - side) // 2, "y": y + (h - side) // 2, "w": side, "h": side, "by": "claude",
                        "style": "marker", "src": _svg_for_board(droid_svg(u.get("droid", ""), u["title"], side)), **extra})
        if not u.get("picture") and JF is not None:
            return pen_picture(x, y, w, h, u, "stick", group)
        fname = u.get("picture") or f"stick-figures/{stick_figure(u['title'])}"
        fw, fh = STICK_SIZES.get(fname.split("/")[-1], (w, h)) if not u.get("picture") else (w, h)
        sc = min(w / fw, h / fh)
        iw, ih = int(fw * sc), int(fh * sc)
        eid = add({"type": "image", "x": x + w - iw, "y": y + (h - ih) // 2, "w": iw, "h": ih, "src": "UPLOAD:" + fname, **extra})
        where = "their own picture, next to the map file" if u.get("picture") else f"shared/images/{fname} in the plugin"
        notes.append(f"Upload {where} as an asset and set element {eid}'s src to its url (picture for user '{u['title']}').")
        return eid

    def section_box(x, y, w, h, title, behind=False, size="title"):
        """A section: an untitled container (container titles shrink as you zoom out) with its heading as board text,
        bold, at its top left, so it reads like a street sign at any zoom. The heading sits in a band above the content."""
        band = SECTION_HEAD if size == "title" else 60
        cid = add({"type": "container", "x": x, "y": y - band, "w": w, "h": h + band, "text": ""})
        if behind:
            order.insert(2, order.pop())   # keep the section behind its boxes
        add({"type": "text", "x": x + 24, "y": y - band + 18, "text": f"**{title}**", "size": size})
        return cid

    def pen_picture(x, y, w, h, u, kind=None, group=None):
        """Jeff's pen-style figure placed as pen strokes (no white frame). Returns the group id, or None."""
        pen = pen_figure(u, kind)
        if pen is None:
            return None
        sc = min(w / pen.w, h / pen.h)
        ox, oy = x + (w - pen.w * sc) / 2, y + (h - pen.h * sc) / 2
        st = JF.to_strokes(pen, scale=sc, origin=(ox, oy))
        g = group or f"g{len(order) + 1}"
        for k in st["fills"] + st["strokes"]:
            col = "ink" if k["color"].lower() in ("#1a1a1a", "#111", "#111111", "#000", "#000000") else k["color"]
            add({"type": "stroke", "x": k["x"], "y": k["y"], "points": k["points"], "color": col,
                 "width": max(1.0, k["width"]), "groups": [g]})
        return g

    def pending_text(key):
        items = pending_for(key)
        later = f"\n\n{METRICS_LATER}" if key.lower().endswith("user metrics") else ""
        if not items:
            return "*A discussion we still need to have*" + later
        skipped = all("skip" in d["status"].lower() for d in items)
        head = "*A discussion we skipped — we'll have it later*" if skipped else "*A discussion we still need to have*"
        return head + "\n" + "\n".join(f"- {d['id']} {d['topic']}" for d in items) + later

    global DISCUSSIONS
    DISCUSSIONS = p["discussions"]
    add({"type": "text", "x": 0, "y": 0, "text": f"**{doc['title']} — evidence board**", "size": "huge"})
    add({"type": "text", "x": 0, "y": 120, "text": "Everything we've learned so far. Claude keeps it current as we work.", "size": "large", "wrap": 1400})

    # --- the progress map (core principles §11c): as short as we can make it, as wide as the frame
    PY = 230
    if meta.get("type") != "orientation":
        PY = whiteboard_progress(p, add, 0, PY, 1700)
    # --- what the letters mean, and where to find them all (to the right of the progress map)
    leg = tag_legend_items(p)
    if leg:
        ltxt = ("**What the letters mean**\nTags like F2 or D3 point to one item. To find them all:\n"
                + "\n".join(f"**{l}{'#' if l != '—' else ''}** {m} → {w}" for l, m, w, _a in leg))
        lh = fit_height(ltxt, 560, 14)
        shape(1800, 230, 560, lh, ltxt, "#fafafa", "rect", "small", False, "left")

    # --- the frame: epic canvas in Jeff's layout, hypothesis to its right, user models below
    X0, Y0 = 0, PY + 60 + SECTION_HEAD
    canvas = p["canvas"] or {"boxes": {}, "loose": []}
    zone_fill = {"problem": "#f5f5f5", "solution": "#f5f5f5", "value": "#f5f5f5"}   # light grey boxes
    zone_edge = {"problem": "#c0504d", "solution": "#3b6fb6", "value": "#3f8f4f"}   # outlined in the zone's colour
    geo = {"users": (0, 0, 1, 2), "problems": (1, 0, 1, 1), "today": (1, 1, 1, 1), "challenges": (0, 2, 2, 1),
           "solution": (2, 0, 1, 2), "budget": (2, 2, 1, 1), "value": (3, 0, 1, 1), "adoption": (3, 1, 1, 1),
           "metrics": (4, 0, 1, 2), "impact": (3, 2, 2, 1)}
    texts = {}
    for key, title, _k, zone in CANVAS_BOXES:
        val = canvas["boxes"].get(key, "")
        texts[key] = f"**{title}**\n" + (val if val else pending_text(f"Canvas: {title}"))
        if canvas.get("rewrites", {}).get(key):
            texts[key] += f"\n\n*Suggested rewrite:*\n{canvas['rewrites'][key]}"
    # Text fit: grow the boxes until every box's words fit (the Whiteboard's smallest text size is already in use).
    CW = 210
    longest = max(len(t) for t in texts.values())
    if longest > 700:
        CW = 260
    RH, BH = 160, 140
    for key, (c, r, cw, rh) in geo.items():
        need = fit_height(texts[key], CW * cw, 14)
        if r == 2:
            BH = max(BH, need)
        elif rh == 2:
            RH = max(RH, (need + 1) // 2)
        else:
            RH = max(RH, need)
    canvas_w, canvas_h = 5 * CW, 2 * RH + BH
    pon = problem_only(canvas)
    if pon:   # problem first: the solution side waits, as one calm placeholder
        wid = shape(X0 + 2 * CW, Y0, 3 * CW, 2 * RH + BH,
                    "**Solutions come later**\nWe'll come back to this side after we understand the people and how they cope today. "
                    "Then we'll explore possible solutions together, and only the one you go forward with gets its own canvas.",
                    "#f1f0ec", "rect", "small", False, "left")
        els[wid]["stroke"] = "#b8b2a6"
    for key, title, _k, zone in CANVAS_BOXES:
        if pon and key in SOLUTION_SIDE + ("impact",):
            continue
        c, r, cw, rh = geo[key]
        x, y = X0 + c * CW, Y0 + (r * RH if r < 2 else 2 * RH)
        h = (RH * rh) if r < 2 else BH
        isd = key in canvas.get("draft_boxes", set())
        eid = shape(x, y, CW * cw, h, texts[key], zone_fill[zone], "rect", "small", isd, "left")
        els[eid]["stroke"] = DRAFT_STROKE if isd else zone_edge[zone]

    # hypothesis: five lines, colored like the canvas, to the right of the canvas.
    # Several (one per kind of user with very different needs): side by side, each drawn the same way, named above.
    HX, HW = X0 + canvas_w + 64, 440
    hyps = [x for x in (p.get("hypotheses") or ([p["hypothesis"]] if p["hypothesis"] else [])) if x.get("text")] or [p["hypothesis"]]
    multi = len(hyps) > 1
    hyp_bottom = Y0
    for hi, h in enumerate(hyps):
        hx = HX + hi * (HW + 40)
        hd = bool(h and h.get("draft"))
        if h and h.get("parts"):
            pr = h["parts"]
            # the same tints and edge colours as the canvas's color key (Problem, Solution, Value)
            if h.get("kind") == "problem":
                lines = [("People & problem", f"{pr['user']} {h['verb']} {pr['problem']}.", ("#fde3e3", "#d64545")),
                         ("Impact", f"And if we solve it, it will result in {pr['impact']}", ("#e6f4dc", "#3c9a46"))]
            else:
                lines = [("People & needs", f"{pr['user']} {h['verb']} {clean_end(pr['problem'])}", ("#fde3e3", "#d64545")),
                         ("Solution", f"If we build {pr['solution']}", ("#dcebf8", "#2f7fc9")),
                         ("Outcome", f"They will {pr['outcome']}", ("#e6f4dc", "#3c9a46")),
                         ("Impact", f"Resulting in {pr['impact']}", ("#e6f4dc", "#3c9a46"))]
            if hi == 0:
                add({"type": "text", "x": HX, "y": Y0 - 8, "size": "large",
                     "text": "**HYPOTHESES**" if multi else ("**Problem hypothesis**" if h.get("kind") == "problem" else "**Hypothesis**")})
            if multi:
                add({"type": "text", "x": hx, "y": Y0 + 30, "text": (h.get("label") or short_users(h)).upper(), "size": "small",
                     "color": "#5c564b", "wrap": HW})
            add({"type": "text", "x": hx, "y": Y0 + 44 + (24 if multi else 0), "text": "We believe", "size": "body"})
            hy, LW = Y0 + 80 + (24 if multi else 0), 120
            for label, text, col in lines:
                lh = max(48, tight_height(text, HW - LW, 16))
                add({"type": "text", "x": hx, "y": hy + 10, "text": f"**{label}**", "size": "small", "wrap": LW - 12, "color": "#6b6b6b"})
                el = shape(hx + LW, hy, HW - LW, lh, text, col[0], "rect", "body", hd)
                if not hd:
                    els[el]["stroke"] = col[1]
                hy += lh   # no space between the parts
            if h.get("rewrite") and h["rewrite"].get("text"):
                rt = "*Suggested rewrite — keep it, change it, or throw it away:*\n" + h["rewrite"]["text"]
                rh = max(90, fit_height(rt, HW, 14))
                shape(hx, hy + 20, HW, rh, rt, "#ffffff", "rect", "small", True, "left")
                hy += 20 + rh
            hyp_bottom = max(hyp_bottom, hy)
        else:
            body = "**Hypothesis**\n" + (h["text"] if h and h.get("text") else pending_text("Hypothesis"))
            hh = max(140, fit_height(body, HW, 16))
            shape(hx, Y0, HW, hh, body, "#fafafa", "rect", "body", hd, "left")
            hyp_bottom = max(hyp_bottom, Y0 + hh)
    HW = len(hyps) * HW + (len(hyps) - 1) * 40   # the whole hypothesis column, for what sits to its right

    # --- discussions, to the right of the hypothesis
    DX = HX + HW + 80
    disc = [d for d in p["discussions"] if not d["status"].lower().startswith("done")]
    section_box(DX - 24, Y0 - 24, 460, 120 + 70 * max(1, len(disc)), "Discussions we still need to have", size="large")
    if not disc:
        add({"type": "text", "x": DX, "y": Y0, "text": "None waiting.", "size": "body", "wrap": 360})
    for i, d in enumerate(disc):
        skipped = "skip" in d["status"].lower()
        shape(DX, Y0 + i * 70, 370, 58, f"**{d['id']}** {d['topic']}" + (" *(skipped — later)*" if skipped else ""),
              "#fffbe8" if skipped else "#fafafa", "rect", "small", False, "left")
    add({"type": "text", "x": DX, "y": Y0 + 70 * max(1, len(disc)) + 10, "text": "Say “let's have D# now” any time.", "size": "small"})
    # solutions we've considered: small stacked cards below the discussions
    sols = p.get("solutions") or []
    if sols:
        SY = Y0 + 120 + 70 * max(1, len(disc)) + 40
        section_box(DX - 24, SY - 24, 460, 110 + 104 * len(sols), "Solutions we've considered", size="large")
        for i, x in enumerate(sols):
            tag = {"chosen": "**Going forward** · ", "parked": "parked · ", "board": "own board · "}.get(x["status"], "")
            who = " · Claude's" if "claude" in x["who"] else ""
            body = f"**{x['name']}**" + (f"\n{x['desc']}" if x["desc"] else "") + f"\n*{tag}{x['size'] or ''}{who}*"
            cid = shape(DX, SY + 40 + i * 104, 400, 92, body, "#dcebf8" if x["status"] == "chosen" else "#f1f7fd",
                        "rect", "small", "claude" in x["who"] and x["status"] == "candidate", "left")
            els[cid]["stroke"] = "#3b6fb6"

    frame_bottom = max(Y0 + canvas_h, hyp_bottom)
    section_box(X0 - 24, Y0 - 24, HX + HW - X0 + 48, frame_bottom - Y0 + 48, "The big story", behind=True)

    # --- user models, below the canvas: a small label says what kind of card each is
    UY = frame_bottom + 120 + SECTION_HEAD
    users = p["users"]
    TW = 300           # user type card width
    PW, PH = 600, 0    # profile / proto-persona canvas width: tall like a playing card, wide enough for the words
    cards = []
    for u in users:
        if u["card"] == "type":
            text = f"**{u['title']}**\n{u['description']}"
            cards.append((u, TW, max(150, tight_height(text, TW - 90, 14) + 10), text))
        else:
            q = [("About", u["about"]), ("Behavior", u["behavior"]), ("Motivations", u["motivations"])]
            hq = max([fit_height(f"**{t}**\n{v or '—'}", PW // 2, 14) for t, v in q] + [180])
            cards.append((u, PW, 60 + 2 * hq, hq))
    row_w = max(1400, HX + HW - X0)
    x, y, row_h, placed = X0, UY, 0, []
    for c in cards:
        if x > X0 and x + c[1] > X0 + row_w:
            x, y, row_h = X0, y + row_h + 70, 0
        placed.append((c, x, y))
        x += c[1] + 40
        row_h = max(row_h, c[2] + 30)
    users_bottom = (y + row_h) if cards else UY + 140
    section_box(X0 - 24, UY - 24, row_w + 48, users_bottom - UY + 48, "Users", behind=True)
    if not users:
        shape(X0, UY, 640, 120, pending_text("Users"), "#fafafa", "rect", "body", False, "left")
    for (u, w, hh, extra), x, y in placed:
        isd = bool(u.get("draft"))
        label = kind_name(u)
        add({"type": "text", "x": x, "y": y, "text": f"**{label}**", "size": "small"})
        cy = y + 30
        stroke = DRAFT_STROKE if isd else "ink"
        if u["card"] == "type":
            el = shape(x, cy, TW, hh, extra, USER_CARD_BG, "rect", "small", isd, pic_room=90)
            els[el]["stroke"] = stroke
            picture(x + TW - 82, cy + 10, 72, hh - 20, u, els[el]["groups"][0])
            continue
        hq = extra
        if u["card"] in ("persona", "example"):
            head = f"{(u['name'] or u['title']).upper()} — {u['type']}"
        else:
            kl = {"person": "", "system": "system", "agent": "AI agent", "organization": "organization"}[u["kind"]]
            head = u["type"].upper() + (f" — {kl}" if kl else "")
        el = shape(x, cy, PW, 56, f"**{head}**", "#fafafa", "rect", "body", False, "left")
        els[el]["stroke"] = stroke
        half = PW // 2
        # upper left: the picture
        pnote = ""
        if u["kind"] == "person" and not u.get("picture") and (JF is None or u["card"] == "persona"):
            pnote = "*The manga picture is in the HTML view.*" if JF is not None else "*Add their photo here, or see the drawn picture in the HTML view.*"
        pic = shape(x, cy + 56, half, hq, pnote, "#fafafa", "rect", "small", False, "left")
        els[pic]["stroke"] = stroke
        if u["kind"] in ("system", "agent"):
            add({"type": "image", "x": x + half // 2 - 60, "y": cy + 56 + hq // 2 - 60, "w": 120, "h": 120, "by": "claude",
                 "src": _svg_for_board(droid_svg(u.get("droid", ""), u["title"], 120))})
        elif u.get("picture"):
            notes.append(f"Upload {u['picture']} and place it at x={x + 20}, y={cy + 76}, {half - 40}×{hq - 40} for user '{u['title']}'.")
        elif u["kind"] in ("person", "organization") and JF is not None:
            top_pad = 40 if u["card"] == "persona" else 14
            pen_picture(x + 14, cy + 56 + top_pad, half - 28, hq - top_pad - 14, u, "face")
        for (t, v), (qx, qy) in zip([("About", u["about"]), ("Behavior", u["behavior"]), ("Motivations", u["motivations"])],
                                     [(x + half, cy + 56), (x, cy + 56 + hq), (x + half, cy + 56 + hq)]):
            if u["kind"] == "organization" and t != "About":
                continue
            el = shape(qx, qy, half, hq, f"**{t}**\n{v or '—'}", "#fafafa", "rect", "small", False, "left")
            els[el]["stroke"] = stroke

    y_cursor = users_bottom + 120 + SECTION_HEAD
    # --- maps
    W, Hc, G, GY = 180, 96, 8, 0   # card size; small gap across, no gap between rows

    users_all = p["users"]

    def stop_sign(x, y, d, text, draft=False):
        """End of the story: a regular red octagon (a drawing, since the Whiteboard has no octagon), words laid over it."""
        k = d * 0.2929
        pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in ((k, 0), (d - k, 0), (d, k), (d, d - k), (d - k, d), (k, d), (0, d - k), (0, k)))
        edge = f" stroke='{DRAFT_STROKE}' stroke-width='4' stroke-dasharray='8 6'" if draft else ""
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {d} {d}' fill='none' stroke='none'>"
               f"<desc>A regular red octagon, like a stop sign, where the story ends.</desc>"
               f"<polygon points='{pts}' fill='%23ef8b86'{edge}/></svg>")
        g = f"g{len(order) + 1}"
        add({"type": "image", "x": x, "y": y, "w": d, "h": d, "by": "claude", "style": "plain",
             "src": "data:image/svg+xml," + svg, "groups": [g]})
        lines = max(1, -(-len(text) // max(8, int((d - 36) / 7.5))))
        add({"type": "text", "x": x + 18, "y": y + d // 2 - lines * 11, "text": f"**{text}**", "size": "small", "wrap": d - 36,
             "textAlign": "center", "color": "#5a1310", "groups": [g]})

    def draw_map(m, title, top, releases):
        steps = [(a, s) for a in m["activities"] for s in a["steps"]]
        begin, end, _ = begin_end(m)
        LX = 240
        lane_heights = []
        rel_ids = [r["id"] for r in releases]
        groups = []
        if releases:
            for r in releases:
                groups.append((r, [[c for c in s["details"] if c["releases"] and c["releases"][0] == r["id"]] for _, s in steps]))
            groups.append((None, [[c for c in s["details"] if not c["releases"] or c["releases"][0] not in rel_ids] for _, s in steps]))
        else:
            groups.append((None, [s["details"] for _, s in steps]))
        for _, cols in groups:
            lane_heights.append(max([len(c) for c in cols] + [1]) * (Hc + GY) + (24 if releases else 0))
        UH = 2 * Hc   # user type cards above the activities are two cards tall
        total_h = 100 + UH + Hc + Hc + 24 + sum(lane_heights) + 60
        section_box(-24, top - 24, LX + len(steps) * (W + G) + 260, total_h, title)
        # the color key, along the top of the map
        cards_all = [c for _, s_ in steps for c in s_["details"]]
        have = {card_kind(c) for c in cards_all}
        korder = (["pain", "joy", "question", "context"] if not releases and any(c.get("kind") for c in cards_all)
                  else ["good", "better", "best", "recover"])
        kinds = ["activity", "step"] + [k for k in korder if k in have or (k == "good" and "detail" in have)]
        kx = LX
        add({"type": "text", "x": 0, "y": top + 6, "text": "**Color key**", "size": "small"})
        for k in kinds:
            bg, edge, lab = PALETTE[k]
            if k == "good" and "detail" in have:
                lab = "Good, or a plain detail"
            kw = 40 + 9 * len(lab)
            add({"type": "shape", "kind": "rect", "x": kx, "y": top, "w": kw, "h": 36, "color": bg, "stroke": edge, "size": "small", "text": lab})
            kx += kw + 12
        extra = []
        if any(c.get("built") for c in cards_all):
            extra += ["✓ Built", "Not yet built"]
        if any(c.get("added") for c in cards_all):
            extra.append("+ Added after build")
        if any(c.get("draft") for c in cards_all) or any(a.get("draft") for a in m["activities"]):
            extra.append("Gray outline: Claude's suggestion, not kept yet")
        if extra:
            add({"type": "text", "x": kx + 12, "y": top + 6, "text": "   ·   ".join(extra), "size": "small"})
        top += 60
        prev = None
        col = 0
        ay = top + UH   # activities sit right under the user type cards
        for a in m["activities"]:
            if not a["steps"]:
                continue
            x = LX + col * (W + G)
            if a["who"] and a["who"] != prev:
                names = split_who(a["who"]) or [a["who"]]
                span = len(a["steps"])
                cw = max(150, (span * W + (span - 1) * G - (len(names) - 1) * G) / len(names)) if len(names) > 1 else W
                for i, nm in enumerate(names):   # several users on one activity sit side by side
                    u = find_user(nm, users_all) or {"title": nm, "kind": "person", "description": "", "card": "type"}
                    ux = x + i * (cw + G)
                    el = shape(ux, top, cw, UH, f"**{nm}**", USER_CARD_BG, "rect", "small", False, pic_room=64, fixed=True)
                    els[el]["stroke"] = "#474f4f"
                    picture(ux + cw - 62, top + 10, 54, UH - 20, u, els[el]["groups"][0])
            prev = a["who"] or prev
            el = shape(x, ay, W, Hc, f"**{a['title']}**", PALETTE["activity"][0], "rect", "small", a.get("draft"), fixed=True)
            if not a.get("draft"):
                els[el]["stroke"] = PALETTE["activity"][1]
            col += len(a["steps"])
        sy = ay + Hc + GY
        if begin:
            d = 150 if len(begin) <= 45 else 180 if len(begin) <= 80 else 210   # big enough that it stays a true circle
            shape(LX - d - 24, sy + Hc - d, d, d, begin, "#eff7ef", "ellipse", "small", m.get("draft_begin"))
            els[order[-1]]["stroke"] = PALETTE["better"][1]
        for i, (_, s) in enumerate(steps):
            el = shape(LX + i * (W + G), sy, W, Hc, s["title"], PALETTE["step"][0], "rect", "small", s.get("draft"), fixed=True)
            if not s.get("draft"):
                els[el]["stroke"] = PALETTE["step"][1]
        if end:
            d = 150 if len(end) <= 45 else 180 if len(end) <= 80 else 210
            stop_sign(LX + len(steps) * (W + G) + 24, sy + Hc - d, d, end, m.get("draft_end"))
        ly = sy + Hc + (24 if releases else GY)
        for (r, cols), lh in zip(groups, lane_heights):
            if releases:
                add({"type": "stroke", "x": 0, "y": ly - 12, "points": [0, 0, LX + (len(steps) + 1) * (W + G), 0], "color": "ink", "width": 3})
                if r:
                    mets = measure_names(field(r["fields"], "Metrics"), p["measures"])
                    allc = [c for col_ in cols for c in col_]
                    nb = sum(1 for c in allc if c.get("built"))
                    prog = f"\n*{nb} of {len(allc)} built*" if nb else ""
                    add({"type": "text", "x": 0, "y": ly, "wrap": LX - 20, "size": "small",
                         "text": f"**{r['id']}** {r['name']}{prog}" + ("\n**Release metrics**\n" + "\n".join(f"- {x}" for x in mets) if mets else "")})
                else:
                    add({"type": "text", "x": 0, "y": ly, "wrap": LX - 20, "size": "small", "text": "not yet in a release"})
            building = bool(r) and any(c.get("built") for col_ in cols for c in col_)
            for i, cards in enumerate(cols):
                for j, c in enumerate(cards):
                    k = card_kind(c)
                    bg, edge, lab = PALETTE[k]
                    tags = " ".join(f"[{x}]" for x in c["tags"] if not (r and RELEASE_RE.match(x))
                                    and x.lower() not in ("good", "better", "best", "recover"))
                    stat = []
                    if c.get("built"):
                        stat.append(("✓ Built " + nice_when(c["built"])).strip())
                    elif building:
                        stat.append("Not yet built")
                    if c.get("added"):
                        stat.append("+ Added after build")
                    # the verb phrase comes first; the kind and status go small at the bottom
                    body = c["text"] + (f"\n{tags}" if tags else "")
                    foot = "  ·  ".join(["For " + ", ".join(c.get("for") or [])] * bool(c.get("for"))
                                        + ([lab.upper()] if k != "detail" else []) + stat)
                    el = shape(LX + i * (W + G), ly + j * (Hc + GY), W, Hc, body, bg, "rect", "small", c.get("draft"), footer=foot or None, fixed=True)
                    if not c.get("draft"):
                        els[el]["stroke"] = STATUS_COLORS["notyet"] if (building and not c.get("built")) else edge
            ly += lh
        return top + total_h + 60 + SECTION_HEAD

    if p["journey"] and p["journey"]["activities"]:
        y_cursor = draw_map(p["journey"], "Today's journey", y_cursor, [])
    else:
        shape(0, y_cursor, 900, 90, "**Today's journey**\n" + pending_text("Today's Journey"), "#fafafa", "rect", "body", False, "left")
        y_cursor += 150
    if p["map"] and p["map"]["activities"]:
        y_cursor = draw_map(p["map"], "Story map", y_cursor, p["releases"])
    else:
        shape(0, y_cursor, 900, 90, "**Story map**\n" + pending_text("Story Map"), "#fafafa", "rect", "body", False, "left")
        y_cursor += 150

    # --- release strategy: target users, then output → target outcome → metrics → impact
    add({"type": "text", "x": 0, "y": y_cursor, "text": "**Release strategy**", "size": "title"})
    y_cursor += 100
    if not p["releases"]:
        shape(0, y_cursor, 900, 90, pending_text("Releases"), "#fafafa", "rect", "body", False, "left")
        y_cursor += 150
    for r in p["releases"]:
        f = r["fields"]
        rk = f"Release {r['id']}"
        shape(0, y_cursor, 1180, 50, f"**{r['id']}: {r['name']}** {('— ' + r['kind']) if r['kind'] else ''}   ·   Target users: "
              + (field(f, "Target users") or "—"), "#fdf0f0", "rect", "small", r.get("draft"), "left")
        out_lines = [field(f, "Description")] if field(f, "Description") else []
        out_lines += [f"- {c}" for _, cards in release_output(r, p["map"]) for c in cards]
        mets = measure_names(field(f, "Metrics"), p["measures"])
        boxes = [("Output", "\n".join(out_lines) or pending_text(f"{rk}: Description"), "#eef4fb"),
                 ("Target outcome", field(f, "Target outcome", "Outcomes", "Outcome") or pending_text(f"{rk}: Target outcome"), "#f1f9ec"),
                 ("Metrics", "\n".join(f"- {x}" for x in mets) or pending_text(f"{rk}: Metrics"), "#f1f9ec"),
                 ("Impact", field(f, "Impact") or pending_text(f"{rk}: Impact"), "#f1f9ec")]
        bh = max([220] + [tight_height(f"**{t}**\n{b}", 250, 14) for t, b, _ in boxes])
        ids = []
        for i, (ttl, body, col) in enumerate(boxes):
            ids.append(shape(i * 300, y_cursor + 70, 250, bh, f"**{ttl}**\n{body}", col, "rect", "small", False, "left"))
        for a_, b_ in zip(ids, ids[1:]):
            add({"type": "arrow", "from": a_, "to": b_, "fromSide": "right", "toSide": "left"})
        y_cursor += 70 + bh + 50

    # --- envision the experience: narrative, design comic (link card), UI screens
    if meta.get("type") != "orientation":
        y_cursor = whiteboard_envision(p, add, shape, y_cursor)

    # --- risks & tests, measures
    if meta.get("type") != "orientation":
        y_cursor = whiteboard_risks_measures(p, add, shape, pending_text, y_cursor)

    # --- tables: development strategy, decisions, confidence log
    def table(title, header, rows, y):
        if not rows:
            return y
        add({"type": "text", "x": 0, "y": y - 30, "text": f"**{title}**", "size": "title"})
        cols = {f"c{i+1}": {"at": i + 1, "w": max(120, min(320, 10 * max(len(str(h)) for h in [header[i]] + [r[i] if i < len(r) else "" for r in rows]) + 26))}
                for i in range(len(header))}
        trows = {"r1": dict({"at": 1}, **{f"c{i+1}": header[i] for i in range(len(header))})}
        for j, row in enumerate(rows):
            trows[f"r{j+2}"] = dict({"at": j + 2}, **{f"c{i+1}": (row[i] if i < len(row) else "") for i in range(len(header))})
        add({"type": "table", "x": 0, "y": y + 60, "cols": cols, "rows": trows})
        return y + 60 + 40 * (len(rows) + 1) + 60

    if p.get("build_history"):
        add({"type": "text", "x": 0, "y": y_cursor, "text": "**What we've built**", "size": "title"})
        y_cursor += 100
        lines = []
        for x in sorted(p["build_history"], key=lambda x: x["title"], reverse=True):
            parts = re.split(r"\s+[—–]\s+", x["title"], maxsplit=1)
            lines.append(f"**{nice_when(parts[0]) or parts[0]}** — {parts[1] if len(parts) > 1 else ''}")
            lines += [f"- {l}" for l in x["lines"]]
        txt = "\n".join(lines)
        hh = fit_height(txt, 900, 14)
        shape(0, y_cursor, 900, hh, txt, "#fafafa", "rect", "small", False, "left")
        y_cursor += hh + 80
    for plan in p["dev"]:
        rows = [[c["card"], "; ".join(c["phases"]["opening"]) or "not played yet", "; ".join(c["phases"]["mid"]), "; ".join(c["phases"]["end"])]
                for c in plan["cards"]]
        ttl = plan["title"] if "development" in plan["title"].lower() else f"Development strategy — {plan['title']}"
        y_cursor = table(ttl, ["Card", "Opening game", "Mid game", "End game"], rows, y_cursor)
    fa = facts_first(p.get("assumptions"))
    if fa and fa.get("rows"):
        add({"type": "text", "x": 0, "y": y_cursor - 70, "text": FACTS_NOTE, "size": "small", "wrap": 1200})
        y_cursor = table("Facts & assumptions", fa["header"], fa["rows"], y_cursor + 30)
    if p["decisions"] and p["decisions"].get("rows"):
        y_cursor = table("Decisions made", p["decisions"]["header"], p["decisions"]["rows"], y_cursor)
    if p.get("confidence") and p["confidence"].get("rows"):
        y_cursor = table("Confidence log", p["confidence"]["header"], p["confidence"]["rows"], y_cursor)

    return {"meta": {"v": 1, "title": f"{doc['title']} — evidence board", "order": order}, "elements": els, "notes": notes}


# ---------------------------------------------------------------- risks, tests and measures (the evidence board)

FIVE_QUESTIONS = [
    ("problem", "Do we understand the users, their needs, and how they satisfy them today?"),
    ("try", "When they see this solution, will they want to try it?"),
    ("learn", "Can they easily learn to use it?"),
    ("build", "Can we build it predictably and at high quality?"),
    ("value", "Will they really keep using it and get value?"),
]
SHORT_Q = {"problem": "Understand users", "try": "Want to try it", "learn": "Easy to learn", "build": "Can build it",
           "value": "Keep using it"}
_Q_KEYS = [("problem", ("problem", "understand")), ("try", ("try", "want")), ("learn", ("learn",)),
           ("build", ("build", "predictable")), ("value", ("value", "keep", "retain"))]


def _qkey(label):
    l = label.lower()
    for k, words in _Q_KEYS:
        if any(w in l for w in words):
            return k
    return None


def parse_risk_board(body):
    """### Confidence check — <date> — <level> blocks, and ### T#: <question> — tests A# blocks."""
    checks, tests = [], []
    for title, b in split_sections(body or "", 3):
        if not title:
            continue
        if title.lower().startswith("confidence check"):
            parts = [x.strip() for x in re.split(r"\s+[—–-]\s+", title)][1:]
            scores = {}
            for item in parse_bullets(b):
                m = re.match(r"^\**(.+?)\**\s*:\**\s*([1-5])\b\s*(.*)$", item)
                if m and _qkey(m.group(1)):
                    scores[_qkey(m.group(1))] = (int(m.group(2)), m.group(3).strip(" ()"))
            checks.append({"title": title, "date": parts[0] if parts else "", "level": " — ".join(parts[1:]),
                           "scores": scores})
            continue
        m = re.match(r"^(T\d+)\s*[:.]\s*(.*?)(?:\s+[—–-]\s+tests?\s+(.*))?$", title, re.I)
        fields, loose = parse_fields(b)
        tests.append({"id": m.group(1).upper() if m else "", "question": (m.group(2) if m else title).strip(),
                      "tests": [t.strip().upper() for t in re.findall(r"[AF]\d+", (m.group(3) or "") if m else "")],
                      "fields": fields, "loose": loose, "title": title})
    return {"checks": checks, "tests": tests}


def _col(header, *names):
    for i, h in enumerate(header or []):
        if any(n in h.lower() for n in names):
            return i
    return None


def _level(v):
    v = (v or "").strip().lower()
    return "high" if v.startswith("h") else "medium" if v.startswith("m") else "low" if v.startswith("l") else None


def assumption_items(p):
    """Assumptions (not facts) from the Assumptions & Evidence table, with confidence, cost, status and tests."""
    t = p.get("assumptions") or {}
    hdr = t.get("header") or []
    ci = {k: _col(hdr, *n) for k, n in (("id", ("id",)), ("claim", ("claim",)), ("about", ("about",)),
                                         ("kind", ("fact or", "kind", "type")), ("conf", ("confidence",)),
                                         ("cost", ("cost",)), ("status", ("status",)), ("src", ("evidence", "source")))}
    get = lambda r, k: (r[ci[k]] if ci[k] is not None and ci[k] < len(r) else "").strip()
    tests = p.get("risk_board", {}).get("tests", [])
    out = []
    for r in t.get("rows") or []:
        aid, kind = get(r, "id"), get(r, "kind").lower()
        if kind.startswith("fact") or (not kind and aid.upper().startswith("F")):
            continue
        out.append({"id": aid, "claim": get(r, "claim"), "about": get(r, "about"), "conf": _level(get(r, "conf")),
                    "cost": _level(get(r, "cost")), "status": get(r, "status"), "source": get(r, "src"),
                    "tests": [x["id"] for x in tests if aid.upper() in x["tests"]],
                    "draft": aid.upper() in p.get("draft_ids", set())})
    return out


def _settled(a):
    s = a["status"].lower()
    return s.startswith("confirm") or s.startswith("disprov")


def risk_cell_class(conf, cost):
    score = {"low": 2, "medium": 1, "high": 0}[conf] + {"high": 2, "medium": 1, "low": 0}[cost]
    return "rk-hot" if score == 4 else "rk-warm" if score == 3 else "rk-mild" if score == 2 else "rk-cool"


def _test_question_key(t):
    """Which of the five questions a test answers: its Risk/Question field, else its confidence note, else its question."""
    for v in (field(t["fields"], "Risk", "Question", "Five questions"), field(t["fields"], "Confidence (1–5)", "Confidence"), t["question"]):
        k = _qkey(v or "")
        if k:
            return k
    return None


def render_test_card(t):
    """A next best test card: the name of the test, what we'll do, and how it turns out."""
    f = t["fields"]
    name = field(f, "Test", "Next best test", "Test name") or t["question"]
    do = field(f, "What we'll do", "What we will do", "Fastest way to learn", "How")
    res = field(f, "Result") or ""
    pending = not res.strip("() ") or "pending" in res.lower()
    extra = [(l, field(f, *n)) for l, n in (("Decision rule", ("Decision rule", "Decision")),
                                            ("Who and when", ("Who and when", "Owner/date", "Owner", "Who", "When")))]
    body = "".join(f'<p><span class="ogh">{E(l)}</span><br>{inline_md(v)}</p>' for l, v in extra if v)
    body += "".join(f"<p>{inline_md(x)}</p>" for x in t["loose"])
    stat = ('<span class="cstat st-notyet">Not run yet</span>' if pending
            else f'<span class="cstat st-built">✓ {inline_md(res)}</span>')
    return (f'<div class="tcard{draft_cls(t)}"><div class="ctype">{E(t["id"] or "Test")}</div>'
            f'<div class="tname">{inline_md(name)}</div>{("<p>" + inline_md(do) + "</p>") if do else ""}{body}'
            f'<div class="cfoot">{stat}</div></div>')


def render_risk_board(p):
    """Risks & next best tests: a panel laid out as a table (risk or question → what we need to learn → next best test),
    with a thumbnail of the hypothesis it all tests. The confidence checks and the bets grid fold away below."""
    rb = p.get("risk_board") or {"checks": [], "tests": []}
    latest = rb["checks"][-1] if rb["checks"] else None
    items = assumption_items(p)
    by_id = {a["id"].upper(): a for a in items}
    out = []

    # --- top: the hypothesis thumbnail beside the latest five-question check
    top = []
    h = p.get("hypothesis")
    top.append('<div class="rhyp"><div class="ogh">What we\'re testing</div>'
               + (render_hypothesis(h).replace('class="hyp', 'class="hyp mini', 1) if h and h.get("text")
                  else placeholder("Hypothesis", small=True)) + "</div>")
    if latest:
        rows = []
        for k, q in FIVE_QUESTIONS:
            sc, note = latest["scores"].get(k, (None, ""))
            dots = "".join(f'<span class="rdot{" on" if sc and i < sc else ""}{" lo" if sc and sc <= 3 else ""}"></span>' for i in range(5))
            rows.append(f'<div class="rq"><div class="rqt">{E(q)}{("<div class=small>" + inline_md(note) + "</div>") if note else ""}</div>'
                        f'<div class="rqs">{dots}<b>{sc if sc else "—"}</b></div></div>')
        head = " · ".join(x for x in (latest["date"], latest["level"]) if x)
        top.append(f'<div class="rcheck{draft_cls(latest)}"><div class="ogh">How confident are we? {E(head)}</div>{"".join(rows)}'
                   '<p class="small">1 = not at all · 5 = completely. 3 or below: what would we need to learn to be confident?</p></div>')
    else:
        top.append('<div class="rcheck">' + placeholder("Risks & Tests: Confidence check",
                   "The five questions, each rated 1–5: understand users, want to try it, easy to learn, can build it, keep using it.") + "</div>")

    # --- the table: risk or question → what we need to learn → next best test
    trs, covered = [], set()
    for t in rb["tests"]:
        qk = _test_question_key(t)
        covered.add(qk)
        sc = latest["scores"].get(qk, (None, ""))[0] if (latest and qk) else None
        risk = f'<div class="tq">{inline_md(t["question"])}</div>'
        if qk:
            risk += f'<div class="small">{E(SHORT_Q[qk])}{(" · confidence " + str(sc) + " of 5") if sc else ""}</div>'
        for aid in t["tests"]:
            a = by_id.get(aid)
            if a:
                risk += f'<div class="tasm"><b>{E(a["id"])}</b> {inline_md(a["claim"])}</div>'
        learn = field(t["fields"], "What we need to learn", "Learn")
        trs.append(f'<div class="rtr"><div class="rtd">{risk}</div>'
                   f'<div class="rtd">{inline_md(learn) if learn else placeholder("Risks & Tests", small=True)}</div>'
                   f'<div class="rtd">{render_test_card(t)}</div></div>')
    if latest:
        for k, q in FIVE_QUESTIONS:
            sc = latest["scores"].get(k, (None, ""))[0]
            if sc and sc <= 3 and k not in covered:
                trs.append(f'<div class="rtr"><div class="rtd"><div class="tq">{E(q)}</div>'
                           f'<div class="small">{E(SHORT_Q[k])} · confidence {sc} of 5</div></div>'
                           f'<div class="rtd"><div class="ph phsmall"><div class="phlabel">A discussion we still need to have</div>'
                           f'<p>What would we need to learn to be confident?</p></div></div>'
                           f'<div class="rtd"><div class="ph phsmall"><div class="phlabel">A discussion we still need to have</div>'
                           f'<p>What\'s the fastest, most cost-effective way to learn it?</p></div></div></div>')
    table = ('<div class="rtable"><div class="rtr rth"><div>Risk or question</div><div>What we need to learn</div>'
             '<div>Next best test</div></div>' + "".join(trs) + "</div>") if trs else \
        placeholder("Risks & Tests", SECTION_PROMPTS["Risks & Tests"])
    moreq = ('<div class="moreq"><b>There are more questions than these five.</b> Add or reword questions to fit where you work, for example:'
             '<ul class="blist"><li>Is this compliant with legal and regulatory constraints?</li>'
             '<li>Is this aligned with our current mission, vision, and strategy?</li></ul>Ask Claude to suggest some based on your idea.</div>')
    out.append(panel("Risks & next best tests", f'<div class="rtop">{"".join(top)}</div>{moreq}{table}', "risks"))

    # --- folded away: earlier checks and the confidence trail
    conf = p.get("confidence")
    trail = ""
    if conf and conf.get("rows"):
        hdr = conf["header"]
        si, ci, bi = _col(hdr, "step"), _col(hdr, "confidence"), _col(hdr, "bet")
        chips = []
        for r in conf["rows"]:
            g = lambda i: r[i] if i is not None and i < len(r) else ""
            chips.append(f'<span class="rlog"><b>{E(g(ci))}</b> {E(g(si))}{(" · bet " + E(g(bi))) if g(bi) else ""}</span>')
        trail = '<p class="legend">Confidence along the way: ' + ' <span class="arrow">→</span> '.join(chips) + "</p>"
    if len(rb["checks"]) > 1 or trail:
        earlier = ""
        for c in rb["checks"][:-1]:
            head = " · ".join(x for x in (c["date"], c["level"]) if x)
            earlier += (f'<p><b>{E(head)}</b>: ' + " · ".join(f'{E(SHORT_Q[k])} {c["scores"][k][0]}' for k, _ in FIVE_QUESTIONS
                                                            if k in c["scores"]) + "</p>")
        out.append(panel("How confidence has changed", trail + earlier, "confidence", twistie=True))

    # --- folded away: every bet by confidence × cost if wrong
    live = [a for a in items if not _settled(a)]
    rated = [a for a in live if a["conf"] and a["cost"]]
    unrated = [a for a in live if not (a["conf"] and a["cost"])]
    settled = [a for a in items if _settled(a)]

    def sticky(a):
        st = a["status"] or "to test"
        tl = "".join(f'<span class="b">{E(t)}</span>' for t in a["tests"])
        return (f'<div class="rsticky{draft_cls(a)}"><div class="rsh"><b>{E(a["id"])}</b>'
                f'{(" · " + E(a["about"])) if a["about"] else ""}</div><div>{inline_md(a["claim"])}</div>'
                f'<div class="badges"><span class="b rst">{E(st)}</span>{tl}</div></div>')

    if items:
        g = ['<div class="rgrid"><div></div>'] + [f'<div class="rax">Confidence: <b>{c}</b></div>' for c in ("low", "medium", "high")]
        for cost in ("high", "medium", "low"):
            g.append(f'<div class="rax ray">Cost if wrong: <b>{cost}</b></div>')
            for conf_l in ("low", "medium", "high"):
                cls = risk_cell_class(conf_l, cost)
                inside = "".join(sticky(a) for a in rated if a["conf"] == conf_l and a["cost"] == cost)
                lab = '<div class="rhot">Riskiest — test these first</div>' if cls == "rk-hot" else ""
                g.append(f'<div class="rcell {cls}">{lab}{inside}</div>')
        g.append("</div>")
        body = "".join(g)
        if unrated:
            body += '<h3 class="small">Not rated yet</h3><div class="rrow">' + "".join(sticky(a) for a in unrated) + "</div>"
        if settled:
            body += '<h3 class="small">Settled by a test</h3><div class="rrow rsettled">' + "".join(sticky(a) for a in settled) + "</div>"
        hot = sum(1 for a in rated if risk_cell_class(a["conf"], a["cost"]) == "rk-hot")
        out.append(panel("Our bets — how sure are we, and what if we're wrong?", body, "assumptions", twistie=True,
                         summary=f"{len(live)} untested{(' · ' + str(hot) + ' riskiest') if hot else ''}"))
    return "".join(out)


def measure_items(p):
    t = p.get("measures") or {}
    hdr = t.get("header") or []
    ci = {k: _col(hdr, *n) for k, n in (("id", ("id",)), ("measure", ("metric", "measure")), ("kind", ("kind",)),
                                         ("where", ("where",)), ("how", ("capture", "how")), ("target", ("target",)),
                                         ("direction", ("direction",)), ("omtm", ("one that matters", "matters")),
                                         ("proxy", ("proxy",)))}
    get = lambda r, k: (r[ci[k]] if ci[k] is not None and ci[k] < len(r) else "").strip()
    out = []
    for r in t.get("rows") or []:
        mid = get(r, "id")
        rels = [x["id"] for x in p.get("releases", []) if re.search(rf"\b{re.escape(mid)}\b", field(x["fields"], "Metrics") or "")] if mid else []
        out.append({"id": mid, "measure": get(r, "measure"), "kind": get(r, "kind").lower(), "where": get(r, "where"),
                    "how": get(r, "how"), "target": "" if get(r, "target") in ("—", "-", "–") else get(r, "target"),
                    "direction": get(r, "direction"), "omtm": bool(get(r, "omtm").strip(" —-")), "proxy": get(r, "proxy"),
                    "releases": rels,
                    "draft": mid.upper() in p.get("draft_ids", set())})
    return out


def _measure_columns(p, items):
    """Group measures under the map's activities, in map order; anything else goes under 'The whole story'."""
    amap = (p.get("map") or {}).get("activities") or []
    acts = [a["title"] for a in amap]
    cols = {a: [] for a in acts}
    whole = []
    for m in items:
        parts = [x.strip().lower() for x in re.split(r"[›>]", m["where"]) if x.strip()]
        act_part, step_part = (parts + ["", ""])[:2] if parts else ("", "")
        hit = next((a for a in acts if a.lower() == act_part), None)
        if hit is None and (step_part or act_part):
            want_step = step_part or act_part
            hit = next((a["title"] for a in amap if any(s["title"].lower() == want_step for s in a["steps"])), None)
        if hit is None and act_part:
            hit = next((a for a in acts if a.lower().startswith(act_part) or act_part in a.lower()), None)
        (cols[hit] if hit else whole).append(m)
    order = [("The whole story", whole)] if whole else []
    order += [(a, cols[a]) for a in acts]
    return order


KIND_COLORS = {"use": "#e6f7ea", "efficiency": "#e6f0fa", "effectiveness": "#fdeaea", "time to learn": "#fff6d6",
               "frequency": "#f3ebfc", "retention": "#e3f3dc", "abandonment": "#ffe9e4"}
KIND_EDGES = {"use": "#2e9e4f", "efficiency": "#2f7fc9", "effectiveness": "#c94a4a", "time to learn": "#c99a00",
              "frequency": "#7e57c2", "retention": "#4c8a2e", "abandonment": "#d9603b"}


def render_measure_board(p):
    items = measure_items(p)
    if not items:
        return placeholder("Measures", SECTION_PROMPTS["Measures"])
    cols = []
    for title, ms in _measure_columns(p, items):
        cards = []
        for m in ms:
            step = m["where"].split("›", 1)[1].strip() if "›" in m["where"] else ""
            rel = "".join(f'<span class="b rel">{E(r)}</span>' for r in m["releases"])
            cards.append(f'<div class="mcard{draft_cls(m)}" style="background:{KIND_COLORS.get(m["kind"], "#fff")};border-left:6px solid {KIND_EDGES.get(m["kind"], "#8a877f")}">'
                         f'<div class="rsh"><b>{E(m["id"])}</b> · {E(m["kind"] or "measure")}{" · ★ the one that matters" if m.get("omtm") else ""}</div>'
                         f'<div class="mm">{inline_md(m["measure"])}</div>'
                         f'{("<p><span class=ogh>Direction</span><br>" + inline_md(m["direction"]) + "</p>") if m.get("direction") else ""}'
                         f'{("<p><span class=ogh>Proxy for</span><br>" + inline_md(m["proxy"]) + "</p>") if m.get("proxy") else ""}'
                         f'{("<p><span class=ogh>At step</span><br>" + inline_md(step) + "</p>") if step else ""}'
                         f'{("<p><span class=ogh>How we capture it</span><br>" + inline_md(m["how"]) + "</p>") if m["how"] else ""}'
                         f'{("<p><span class=ogh>Target</span><br>" + inline_md(m["target"]) + "</p>") if m["target"] else ("" if m.get("direction") else "<p><span class=ogh>Target</span><br>baseline first</p>")}'
                         f'<div class="badges">{rel}</div>{DRAFT_BADGE if m.get("draft") else ""}</div>')
        body = "".join(cards) or '<div class="mnone">Nothing measured here yet</div>'
        cols.append(f'<div class="mcol"><div class="card activity">{inline_md(title)}</div>{body}</div>')
    legend = "".join(f'<span class="kchip" style="--bg:{c};--edge:{KIND_EDGES[k]}">{E(k)}</span>' for k, c in KIND_COLORS.items())
    return (f'<p class="legend">Each measure sits under the activity where it\'s captured.</p><div class="ckey"><b>Color key</b>{legend}</div>'
            f'<div class="scroll"><div class="mcols">' + "".join(cols) + "</div></div>")


RISK_CSS = """
/* risks, tests, measures */
.rchecks{display:flex;gap:1rem;flex-wrap:wrap}.rcheck{flex:1 1 420px;max-width:620px}
.rq{display:flex;justify-content:space-between;gap:1rem;align-items:center;border-bottom:1px solid var(--line);padding:.35rem 0}
.rqt{font-size:.88rem}.rqs{display:flex;align-items:center;gap:.25rem;white-space:nowrap}.rqs b{margin-left:.35rem}
.rdot{width:14px;height:14px;border-radius:50%;border:2px solid #9aa0a6;display:inline-block}
.rdot.on{background:#5aa9e6;border-color:#2f6fa3}.rdot.on.lo{background:#e8746f;border-color:#a33a35}
.rlog{background:#fff;border:1px solid var(--line);border-radius:12px;padding:.1rem .55rem}
.rgrid{display:grid;grid-template-columns:110px repeat(3,minmax(220px,1fr));gap:6px;max-width:1150px}
.rax{font-size:.75rem;color:var(--muted);text-align:center;align-self:end}.ray{align-self:center;text-align:right}
.rcell{min-height:110px;border-radius:6px;padding:.4rem;display:flex;flex-direction:column;gap:.4rem;border:1px solid var(--line)}
.rk-hot{background:#ffd3d3;border:2px solid #d83a34}.rk-warm{background:#ffe9cf}.rk-mild{background:#fff8df}.rk-cool{background:#f3f6f1}
.rhot{font-size:.72rem;font-weight:700;color:#a3221c;text-transform:uppercase;letter-spacing:.04em}
.rsticky{background:var(--det);border-radius:3px;padding:.4rem .5rem;box-shadow:0 1px 3px rgba(0,0,0,.18);font-size:.84rem;line-height:1.25}
.rsh{font-size:.72rem;color:#5c564b;margin-bottom:.15rem}.b.rst{background:#fff}
.rrow{display:flex;flex-wrap:wrap;gap:.7rem;align-items:flex-start}.rrow .rsticky{width:220px}.rsettled .rsticky{opacity:.6}
.rtest{background:#fff;border:2px solid #1f2328;border-radius:8px;padding:.6rem .8rem;width:320px;font-size:.85rem}
.rtest h4{margin:.2rem 0 .4rem;font-size:.95rem}.rtest p{margin:.3rem 0}.rth{font-size:.75rem;color:#5c564b}
.rres{margin-top:.5rem;border-radius:4px;padding:.25rem .45rem;font-size:.8rem}.rres.pend{background:#f0ede6}.rres.done{background:#d4efc7}
.rtop{display:grid;grid-template-columns:minmax(260px,380px) 1fr;gap:1.2rem;align-items:start;margin-bottom:1rem}
.rtop .rcheck{max-width:none}.hyp.mini{font-size:.8rem;line-height:1.55;padding:.5rem .7rem;max-width:380px;box-shadow:0 1px 3px rgba(0,0,0,.12)}
.rtable{display:grid;grid-template-columns:minmax(220px,1fr) minmax(200px,1fr) minmax(260px,1.2fr);border-top:1px solid var(--line)}
.rtr{display:contents}.rtr>div{padding:.6rem .7rem;border-bottom:1px solid var(--line);vertical-align:top}
.rth>div{font-size:.7rem;font-weight:800;text-transform:uppercase;letter-spacing:.07em;color:#5c564b;background:#f6f4ef}
.tq{font-weight:700}.tasm{font-size:.8rem;margin-top:.3rem;background:#fff7cf;border-left:4px solid #d1a400;padding:.2rem .4rem;border-radius:3px}
.tcard{background:#fff;border:1px solid rgba(0,0,0,.1);border-left:6px solid #1f2328;border-radius:4px;padding:.45rem .6rem;
font-size:.84rem;display:flex;flex-direction:column;box-shadow:0 1px 2px rgba(0,0,0,.12);--edge:#1f2328}
.tname{font-weight:800;font-size:.95rem}.tcard p{margin:.25rem 0}
.mcols{display:flex;gap:10px;align-items:flex-start;width:max-content}.mcol{display:flex;flex-direction:column;gap:8px;width:220px}
.mcol .card{width:220px;min-height:56px}
.mcard{border-radius:3px;padding:.45rem .55rem;box-shadow:0 1px 3px rgba(0,0,0,.18);font-size:.82rem;line-height:1.25}
.mcard p{margin:.3rem 0 0}.mm{font-weight:600}.mnone{font-size:.78rem;color:var(--muted);font-style:italic;padding:.3rem}
"""


def whiteboard_risks_measures(p, add, shape, pending_text, y_cursor):
    """Risks & tests and Measures areas for the Claude Whiteboard evidence board. Returns the new y_cursor."""
    rb = p.get("risk_board") or {"checks": [], "tests": []}
    latest = rb["checks"][-1] if rb["checks"] else None
    add({"type": "text", "x": 0, "y": y_cursor, "text": "**Risks & next best tests**", "size": "title"})
    add({"type": "shape", "kind": "rect", "x": 1250, "y": y_cursor + 100, "w": 380, "h": 190, "color": "#fff8d6", "stroke": "#e8d27a",
         "size": "small", "text": "**There are more questions than these five.** Add or reword questions to fit where you work, e.g.\n"
         "Is this compliant with legal and regulatory constraints?\nIs this aligned with our mission, vision, and strategy?\n"
         "Ask Claude to suggest some for your idea."})
    y_cursor += 100
    # a thumbnail of the hypothesis we're testing, beside the latest five-question check
    h = p.get("hypothesis")
    if h and h.get("parts") and h.get("kind") == "problem":
        pr = h["parts"]
        htxt = (f"*What we're testing*\nWe believe {pr['user']} {h['verb']} {pr['problem']}.\n"
                f"And if we solve it, it will result in {pr['impact']}")
    elif h and h.get("parts"):
        pr = h["parts"]
        htxt = (f"*What we're testing*\nWe believe {pr['user']} {h['verb']} {pr['problem']}:\nIf we build {pr['solution']}\n"
                f"They will {pr['outcome']}\nResulting in {pr['impact']}")
    else:
        htxt = "*What we're testing*\n" + ((h or {}).get("text") or pending_text("Hypothesis"))
    hh = max(200, fit_height(htxt, 420, 14))
    shape(0, y_cursor, 420, hh, htxt, "#fafafa", "rect", "small", bool(h and h.get("draft")), "left")
    if latest:
        lines = []
        for k, q in FIVE_QUESTIONS:
            sc, note = latest["scores"].get(k, (None, ""))
            lines.append(f"{('●' * sc + '○' * (5 - sc)) if sc else '○○○○○'}  {sc or '—'}  {q}" + (f" ({note})" if note else ""))
        head = " · ".join(x for x in (latest["date"], latest["level"]) if x)
        shape(450, y_cursor, 740, max(hh, 230), f"**How confident are we?{(' ' + head) if head else ''}**\n" + "\n".join(lines),
              "#fafafa", "rect", "small", latest.get("draft"), "left")
    else:
        shape(450, y_cursor, 740, hh, "**How confident are we?**\n" + pending_text("Risks & Tests: Confidence check"), "#fafafa", "rect", "small", False, "left")
    y_cursor += max(hh, 230) + 40
    # the table: risk or question → what we need to learn → next best test (one test card each)
    items_by_id = {a["id"].upper(): a for a in assumption_items(p)}
    RW = (380, 340, 400)
    for j, ttl in enumerate(("Risk or question", "What we need to learn", "Next best test")):
        add({"type": "text", "x": sum(RW[:j]) + 20 * j, "y": y_cursor, "text": f"**{ttl.upper()}**", "size": "small"})
    y_cursor += 40
    rows, covered = [], set()
    for t in rb["tests"]:
        qk = _test_question_key(t)
        covered.add(qk)
        sc = latest["scores"].get(qk, (None, ""))[0] if (latest and qk) else None
        risk = f"**{t['question']}**" + (f"\n*{SHORT_Q[qk]}{(' · confidence ' + str(sc) + ' of 5') if sc else ''}*" if qk else "")
        risk += "".join(f"\n{a} {items_by_id[a]['claim']}" for a in t["tests"] if a in items_by_id)
        f = t["fields"]
        res = field(f, "Result") or ""
        pending = not res.strip("() ") or "pending" in res.lower()
        card = (f"**{t['id']} · {field(f, 'Test', 'Next best test', 'Test name') or t['question']}**\n"
                + (field(f, "What we'll do", "What we will do", "Fastest way to learn", "How") or "")
                + (f"\n*Decision rule:* {field(f, 'Decision rule')}" if field(f, "Decision rule") else "")
                + f"\n*{'Not run yet' if pending else '✓ ' + res}*")
        rows.append((risk, field(f, "What we need to learn", "Learn") or pending_text("Risks & Tests"), card, t))
    if latest:
        for k, q in FIVE_QUESTIONS:
            sc = latest["scores"].get(k, (None, ""))[0]
            if sc and sc <= 3 and k not in covered:
                rows.append((f"**{q}**\n*{SHORT_Q[k]} · confidence {sc} of 5*",
                             "*A discussion we still need to have:* what would we need to learn to be confident?",
                             "*A discussion we still need to have:* what's the fastest, most cost-effective way to learn it?", None))
    test_ids = {}
    for risk, learn, card, t in rows:
        rh = max(120, max(fit_height(x, w, 14) for x, w in zip((risk, learn, card), RW)))
        shape(0, y_cursor, RW[0], rh, risk, "#fafafa", "rect", "small", False, "left")
        shape(RW[0] + 20, y_cursor, RW[1], rh, learn, "#fafafa", "rect", "small", False, "left")
        tid = shape(RW[0] + RW[1] + 40, y_cursor, RW[2], rh, card, "#fafafa", "rect", "small", bool(t and t.get("draft")), "left")
        if t:
            test_ids[t["id"]] = tid
        y_cursor += rh + 16
    if not rows:
        shape(0, y_cursor, 740, 90, pending_text("Risks & Tests"), "#fafafa", "rect", "body", False, "left")
        y_cursor += 110
    y_cursor += 60
    # the grid: confidence (low → high) across, cost if wrong (high → low) down
    items = assumption_items(p)
    live = [a for a in items if not _settled(a)]
    rated = [a for a in live if a["conf"] and a["cost"]]
    CW, SH, GAP, LX = 320, 100, 12, 170
    sticky_ids = {}
    add({"type": "text", "x": 0, "y": y_cursor, "text": "Our bets — how sure are we, and what if we're wrong?", "size": "medium"})
    y_cursor += 50
    for j, c in enumerate(("low", "medium", "high")):
        add({"type": "text", "x": LX + j * (CW + GAP) + 10, "y": y_cursor, "text": f"Confidence: {c}", "size": "small"})
    y_cursor += 36
    fills = {"rk-hot": "#ffd3d3", "rk-warm": "#ffe9cf", "rk-mild": "#fff8df", "rk-cool": "#f3f6f1"}
    for cost in ("high", "medium", "low"):
        row = {c: [a for a in rated if a["conf"] == c and a["cost"] == cost] for c in ("low", "medium", "high")}
        n = max([len(v) for v in row.values()] + [1])
        h = 50 + n * (SH + GAP)
        add({"type": "text", "x": 0, "y": y_cursor + h / 2 - 12, "text": f"Cost if wrong: {cost}", "size": "small"})
        for j, c in enumerate(("low", "medium", "high")):
            cls = risk_cell_class(c, cost)
            x = LX + j * (CW + GAP)
            shape(x, y_cursor, CW, h, "**Riskiest — test these first**" if cls == "rk-hot" else "", fills[cls], "rect", "small", False, "left")
            for k, a in enumerate(row[c]):
                txt = f"**{a['id']}** {a['claim']}\n*{a['status'] or 'to test'}*" + (f" · {', '.join(a['tests'])}" if a["tests"] else "")
                sticky_ids[a["id"].upper()] = shape(x + 12, y_cursor + 40 + k * (SH + GAP), CW - 24, SH, txt, "#ffe680", "rect", "small", a.get("draft"), "left")
        y_cursor += h + GAP
    others = [a for a in items if a not in rated]
    if others:
        y_cursor += 20
        add({"type": "text", "x": 0, "y": y_cursor, "text": "Not rated yet, or settled by a test", "size": "small"})
        y_cursor += 34
        for k, a in enumerate(others):
            shape((k % 5) * 250, y_cursor + (k // 5) * (SH + GAP), 230, SH, f"**{a['id']}** {a['claim']}\n*{a['status'] or 'not rated'}*",
                  "#f0ede6" if _settled(a) else "#ffe680", "rect", "small", a.get("draft"), "left")
        y_cursor += ((len(others) - 1) // 5 + 1) * (SH + GAP)
    if not items:
        shape(0, y_cursor, 740, 90, pending_text("Assumptions & Evidence"), "#fafafa", "rect", "body", False, "left")
        y_cursor += 110
    # an arrow from each bet to the test that checks it
    for t in rb["tests"]:
        for aid in t["tests"]:
            if aid in sticky_ids and t["id"] in test_ids:
                add({"type": "arrow", "from": sticky_ids[aid], "to": test_ids[t["id"]], "fromSide": "right", "toSide": "left", "dash": True})
    y_cursor += 60
    # measures, under the activity where they're captured
    add({"type": "text", "x": 0, "y": y_cursor, "text": "**Metrics**", "size": "title"})
    y_cursor += 100
    ms = measure_items(p)
    if not ms:
        shape(0, y_cursor, 740, 90, pending_text("Measures"), "#fafafa", "rect", "body", False, "left")
        return y_cursor + 150
    MW, MH = 220, 170
    tallest = 0
    for j, (title, col) in enumerate(_measure_columns(p, ms)):
        x = j * (MW + 20)
        shape(x, y_cursor, MW, 70, title, "#f6a04d", "rect", "small", False)
        for k, m in enumerate(col):
            step = m["where"].split("›", 1)[1].strip() if "›" in m["where"] else ""
            txt = (f"**{m['id']}** · {m['kind'] or 'measure'}\n{m['measure']}" + (f"\n*Step:* {step}" if step else "")
                   + (f"\n*Captured:* {m['how']}" if m["how"] else "") + (f"\n*Direction:* {m['direction']}" if m.get("direction") else "") + (f"\n*Target:* {m['target']}" if m["target"] else ("" if m.get("direction") else "\n*Target:* baseline first")) + ("\n★ *the one that matters*" if m.get("omtm") else "")
                   + (f"\n{' '.join(m['releases'])}" if m["releases"] else ""))
            shape(x, y_cursor + 90 + k * (MH + 14), MW, MH, txt, KIND_COLORS.get(m["kind"], "#ffffff"), "rect", "small", m.get("draft"), "left")
        tallest = max(tallest, len(col))
    return y_cursor + 90 + tallest * (MH + 14) + 60


PIECES = ("all", "frame", "canvas", "hypothesis", "users", "journey", "map", "releases", "dev", "built", "risks", "measures",
          "discussions", "confidence", "narrative", "progress", "envision")

# Read-aloud: picks the most natural voice the browser has (neural/premium first, novelty voices last),
# reads sentence by sentence with short pauses, highlights the sentence being read, and remembers the voice.
READ_ALOUD_JS = r"""<script>
(function(){
  var bar=document.getElementById('ra-bar'),btn=document.getElementById('ra-play'),stop=document.getElementById('ra-stop'),
      rate=document.getElementById('ra-rate'),voiceSel=document.getElementById('ra-voice'),txt=document.getElementById('ra-text');
  if(!bar||!txt)return;
  if(!('speechSynthesis' in window)){bar.innerHTML='<em>Read-aloud isn\'t supported in this browser.</em>';return;}
  var synth=window.speechSynthesis;
  /* Rank voices: neural / premium voices first, novelty and robotic voices last. */
  var NOVELTY=/Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Fred|Junior|Ralph|Kathy|Grandma|Grandpa|Rocko|Shelley|Flo|Eddy|Reed|Sandy|eSpeak|Compact/i;
  var lang=(navigator.language||'en-US').toLowerCase();
  function score(v){var n=v.name,s=0;
    if(/Natural|Neural/i.test(n))s+=100;
    if(/Premium/i.test(n))s+=90;
    if(/Enhanced/i.test(n))s+=80;
    if(/Siri/i.test(n))s+=70;
    if(/^Google/i.test(n))s+=45;
    if(/Ava|Zoe|Evan|Nathan|Samantha|Aria|Jenny|Guy|Andrew|Emma|Brian|Sonia|Libby|Ryan|Natasha|William|Serena|Daniel/i.test(n))s+=20;
    if(v.localService===false)s+=10;
    if(v.lang.toLowerCase()===lang)s+=15;else if(/^en-(us|gb)/i.test(v.lang))s+=8;
    if(NOVELTY.test(n))s-=200;
    return s;}
  var vs=[];
  function load(){
    vs=synth.getVoices().filter(function(v){return /^en/i.test(v.lang);}).sort(function(a,b){return score(b)-score(a);});
    voiceSel.innerHTML='';
    vs.forEach(function(v,i){var o=document.createElement('option');o.value=i;
      o.textContent=v.name.replace(/^Microsoft\s+/,'').replace(/\s*-\s*English.*$/,'')+(score(v)>=70?'  ★':'');voiceSel.appendChild(o);});
    var saved=null;try{saved=localStorage.getItem('ra-voice');}catch(e){}
    var i=saved?vs.findIndex(function(v){return v.name===saved;}):-1;voiceSel.value=i>=0?i:0;
    var tip=document.getElementById('ra-tip');
    if(vs.length&&score(vs[0])<70&&!tip){tip=document.createElement('p');tip.id='ra-tip';tip.className='ratip';
      tip.textContent='Tip: for a more natural voice, open this page in Microsoft Edge (its "Natural" voices), or on a Mac add an Enhanced or Premium voice in System Settings › Accessibility › Spoken Content.';
      bar.parentNode.insertBefore(tip,bar.nextSibling);}
  }
  load();synth.onvoiceschanged=load;
  voiceSel.onchange=function(){try{localStorage.setItem('ra-voice',vs[voiceSel.value].name);}catch(e){}};
  /* Split into sentences, wrapped in spans so the one being read can be highlighted. */
  var sents=[];
  Array.prototype.forEach.call(txt.querySelectorAll('p'),function(p,pi){
    var parts=p.textContent.match(/[^.!?…]+(?:[.!?…]+["'”’)]*|$)\s*/g)||[p.textContent];
    p.innerHTML='';
    parts.forEach(function(t,si){if(!t.trim())return;var s=document.createElement('span');s.className='rasent';s.textContent=t;p.appendChild(s);
      sents.push({el:s,text:t.trim(),pause:si===parts.length-1?650:220});});
  });
  function speakable(t){return t.replace(/&/g,' and ').replace(/\s[—–]\s|—/g,', ').replace(/\bR(\d)\b/g,'release $1').replace(/\s+/g,' ');}
  var idx=0,playing=false,paused=false,timer=null;
  function mark(i){sents.forEach(function(s,j){s.el.classList.toggle('on',j===i);});}
  function done(){playing=false;paused=false;idx=0;mark(-1);btn.textContent='▶ Read it to me';}
  function next(){
    if(!playing||paused)return;
    if(idx>=sents.length){done();return;}
    var s=sents[idx];mark(idx);
    var u=new SpeechSynthesisUtterance(speakable(s.text));
    u.rate=parseFloat(rate.value)*0.95;u.pitch=1;var v=vs[voiceSel.value];if(v){u.voice=v;u.lang=v.lang;}
    u.onend=function(){if(!playing||paused)return;idx++;timer=setTimeout(next,s.pause);};
    u.onerror=function(){if(!playing||paused)return;idx++;timer=setTimeout(next,s.pause);};
    synth.speak(u);
  }
  btn.onclick=function(){
    if(playing&&!paused){paused=true;clearTimeout(timer);synth.cancel();btn.textContent='▶ Resume';return;}
    if(playing&&paused){paused=false;btn.textContent='❚❚ Pause';next();return;}
    synth.cancel();playing=true;paused=false;idx=0;btn.textContent='❚❚ Pause';next();};
  stop.onclick=function(){clearTimeout(timer);playing=false;synth.cancel();done();};
  var st=document.createElement('style');
  st.textContent='.rasent{transition:background .2s;border-radius:3px}.rasent.on{background:#fff1a8;box-shadow:0 0 0 2px #fff1a8}.ratip{font-size:.8rem;color:#666;margin:.3rem 0 .5rem}';
  document.head.appendChild(st);
})();
</script>"""


def render_narrative(text):
    paras = "".join(f"<p>{inline_md(p.strip())}</p>" for p in re.split(r"\n\s*\n", text) if p.strip())
    bar = ("<div id='ra-bar' class='rabar'><button id='ra-play'>▶ Read it to me</button><button id='ra-stop'>■ Stop</button>"
           "<label>Speed <select id='ra-rate'><option value='0.85'>slower</option><option value='1' selected>normal</option>"
           "<option value='1.15'>faster</option></select></label><label>Voice <select id='ra-voice'></select></label></div>")
    return f"{bar}<div class='narr' id='ra-text'>{paras}</div>{READ_ALOUD_JS}"


def plugin_version():
    try:
        pj = Path(__file__).resolve().parents[2] / ".claude-plugin" / "plugin.json"
        return json.loads(pj.read_text()).get("version", "")
    except Exception:
        return ""


def render_discussions(ds):
    if not ds:
        return '<p class="empty">No discussions waiting.</p>'
    order = lambda d: (d["status"].lower().startswith("done"), "skip" in d["status"].lower())
    rows = []
    for d in sorted(ds, key=order):
        st = d["status"]
        cls = "done" if st.lower().startswith("done") else "skip" if "skip" in st.lower() else "open"
        label = {"done": st, "skip": "skipped — we'll have it later", "open": "still need to have"}[cls]
        rows.append(f'<tr class="d-{cls}"><td><b>{E(d["id"])}</b></td><td>{inline_md(d["topic"])}</td><td>{inline_md(d["why"])}</td>'
                    f'<td>{inline_md(d["where"])}</td><td>{inline_md(d["raised"])}</td><td>{E(label)}</td></tr>')
    return ("<table class='disc'><thead><tr><th>ID</th><th>Discussion</th><th>Why it matters</th><th>Where</th>"
            "<th>Raised in</th><th>Status</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
            "<p class='legend'>Say “let's have D# now” any time.</p>")


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", (t or "").lower()).strip("-")


def section(title, body_html, key=None, sid=None):
    sid = sid or slug(title)   # every section can be scrolled to (--focus, the tour, links)
    return f"<section id=\"{sid}\"><h2>{E(title)}</h2>{body_html}</section>"


PANEL_EDGES = {"assumptions": "#d1a400", "decisions": "#2f7fc9", "discussions": "#7e57c2", "risks": "#d64545",
               "confidence": "#e07b1f", "built": "#2e7d32", "suggestions": "#8a877f", "plain": "#8a877f"}


def panel(title, body_html, kind="plain", twistie=False, summary="", open_=False):
    """A panel: a movable card that holds a lot of information, usually a table, with a clear bold title.
    With twistie=True the body folds away under the title (open it to read the details)."""
    edge = PANEL_EDGES.get(kind, PANEL_EDGES["plain"])
    sm = f'<span class="xsum">{summary}</span>' if summary else ""
    if twistie:
        return (f'<details class="xpanel" style="--edge:{edge}"{" open" if open_ else ""}>'
                f'<summary><span class="xtitle">{E(title)}</span>{sm}</summary><div class="xbody">{body_html}</div></details>')
    return f'<div class="xpanel" style="--edge:{edge}"><div class="xtitle">{E(title)}</div>{sm}<div class="xbody">{body_html}</div></div>'


def panel_section(title, body_html, kind="plain", twistie=False, summary="", open_=False, sid=None):
    sid = sid or slug(title)
    return f"<section id=\"{sid}\">{panel(title, body_html, kind, twistie, summary, open_)}</section>"


def render_build_history(items):
    """Newest first: each entry is a release or slice that was built, with what changed."""
    def key(x):
        m = re.match(r"^\s*(\d{4}-\d{2}-\d{2})(?:[ T](\d{1,2}):(\d{2}))?", x["title"])
        return (m.group(1), int(m.group(2) or 0), int(m.group(3) or 0)) if m else ("", 0, 0)
    rows = []
    for x in sorted(items, key=key, reverse=True):
        parts = re.split(r"\s+[—–]\s+", x["title"], maxsplit=1)
        when = nice_when(parts[0]) or parts[0]
        what = parts[1] if len(parts) > 1 else ""
        rel = re.match(r"^(R\d+)\b", what)
        lis = "".join(f"<li>{inline_md(l)}</li>" for l in x["lines"])
        rows.append(f'<div class="bh{" bhrel" if rel else ""}"><div class="bhwhen">{E(when)}</div>'
                    f'<div class="bhwhat">{inline_md(what)}</div>{("<ul>" + lis + "</ul>") if lis else ""}</div>')
    return '<div class="bhist">' + "".join(rows) + "</div>"


def suggestion_summary(t):
    if not t or not t.get("rows"):
        return ""
    si = _col(t["header"], "status")
    counts = {}
    for r in t["rows"]:
        st = (r[si] if si is not None and si < len(r) else "").strip().lower() or "kept for now"
        counts[st] = counts.get(st, 0) + 1
    return " · ".join(f"{n} {E(k)}" for k, n in counts.items())


def ph_section(title, key, sid=None):
    return section(title, placeholder(key, SECTION_PROMPTS.get(key)), sid=sid)


# ---------------------------------------------------------------- facts & assumptions, and the reference-letter legend

def facts_first(t):
    """The Assumptions & Evidence table with facts first, then assumptions (assumptions are potential facts)."""
    if not t or not t.get("rows"):
        return t
    def rank(r):
        rid = (r[0] if r else "").strip().upper()
        kind = " ".join(r).lower()
        return 0 if rid.startswith("F") or (" fact " in f" {kind} " and not rid.startswith("A")) else 1 if rid.startswith("A") else 2
    return dict(t, rows=sorted(t["rows"], key=rank))


FACTS_NOTE = ("Facts first, then assumptions. An assumption is a potential fact: something we're not sure of until we test it "
              "or get more evidence. When one is confirmed, it moves up into the facts. Assumptions that must be true for the "
              "idea to succeed are risks.")


def tag_legend_items(p):
    """(letter, meaning, where to find them all, anchor) for each kind of reference actually on the board."""
    ids = [(r[0] if r else "").strip().upper() for r in ((p.get("assumptions") or {}).get("rows") or [])]
    out = []
    if any(i.startswith("F") for i in ids):
        out.append(("F", "Fact", "Facts & assumptions panel (facts first)", "facts"))
    if any(i.startswith("A") for i in ids):
        out.append(("A", "Assumption — a potential fact we haven't confirmed", "Facts & assumptions panel (after the facts)", "facts"))
    if p.get("discussions"):
        out.append(("D", "Discussion we still need to have", "Discussions we still need to have panel", "discussions"))
    if (p.get("measures") or {}).get("rows"):
        out.append(("M", "Metric (measure)", "Metrics section", "metrics"))
    if (p.get("risk_board") or {}).get("tests"):
        out.append(("T", "Next best test", "Risks & next best tests", "risks"))
    if p.get("releases"):
        out.append(("R", "Release", "Release strategy, and the lanes on the story map", "releases"))
    d = p.get("decisions") or {}
    if d.get("rows") or d.get("bullets"):
        out.append(("—", "Decisions (no letter)", "Decisions made panel", "decisions"))
    return out


def render_tag_legend(p):
    items = tag_legend_items(p)
    if not items:
        return ""
    rows = "".join(f'<li><b class="tl-l">{E(l)}{"#" if l != "—" else ""}</b> <span>{E(m)}</span> → <a href="#{a}">all of them: {E(w)}</a></li>'
                   for l, m, w, a in items)
    return (f'<section id="legend"><div class="xpanel tlegend" style="--edge:#8a877f"><div class="xtitle">What the letters mean</div>'
            f'<div class="xbody"><p class="legend">Tags like F2 or D3 point to one item. Here\'s what each letter means, and where to find them all.</p>'
            f'<ul class="tl">{rows}</ul></div></div></section>')



# ---------------------------------------------------------------- the progress map (core principles §11c)

TIMELINE = ["Get some context", "Frame the problem", "Frame the solution", "Map the solution", "Expand the map",
            "Create your release strategy", "Development strategy & build", "Release and learn"]
ANYTIME = ["Dig deeper on users", "Map your users' journey today", "Explore possible solutions", "Envision your solution",
           "Identify metrics", "Test confidence & find your next best test"]
STATUS_WORDS = {"done": "done", "mostly done": "done", "open": "open", "started": "open", "satisficed": "open",
                "good enough for now": "open", "not yet": "not yet", "not started": "not yet", "": "not yet"}
KEY_LABELS = ("Not started", "Started — more to do (or satisficed)", "Mostly done")
STEP_LABELS = {"Envision your solution": "Envision the solution"}
# The order people usually move through, for "where are we now?" when the file doesn't say.
NOW_ORDER = ["Get some context", "Frame the problem", "Dig deeper on users", "Frame the solution", "Map the solution",
             "Expand the map", "Create your release strategy", "Development strategy & build", "Release and learn"]


def _step_key(name):
    n = re.sub(r"[^a-z ]", "", (name or "").lower()).strip()
    if n.startswith("frame your idea") or n == "frame the idea":
        return "Frame your idea"          # older files: both halves of framing
    if n.startswith("envision"):
        return "Envision your solution"
    if n.startswith("explore") or "possible solutions" in n:
        return "Explore possible solutions"
    for t in TIMELINE + ANYTIME:
        tw = re.sub(r"[^a-z ]", "", t.lower())
        if n == tw or n.startswith(tw[:14]) or tw.startswith(n[:14] or "~"):
            return t
    return None


def parse_progress(body, p, raw):
    """## Progress → {step: (status, note)} plus 'now'. Missing rows are a best guess from the file."""
    got, now = {}, None
    t = parse_table(body) if body.strip() else None
    for r in (t or {}).get("rows", []):
        k = _step_key(r[0] if r else "")
        if k:
            st = STATUS_WORDS.get((r[1] if len(r) > 1 else "").strip().lower(), "open")
            note = (r[2] if len(r) > 2 else "").strip()
            if k == "Frame your idea":
                got.setdefault("Frame the problem", (st, note))
                got.setdefault("Frame the solution", (st, ""))
            else:
                got[k] = (st, note)
    m = re.search(r"^\s*Now:\s*(.+)$", body or "", re.M)
    if m:
        now = _step_key(m.group(1))
        if now == "Frame your idea":
            now = "Frame the problem"
    def guess(step):
        mp = p.get("map") or {}
        acts = mp.get("activities") or []
        has_details = any(st["details"] for a in acts for st in a["steps"])
        built = [c for a in acts for st in a["steps"] for c in st["details"] if c.get("built")]
        boxes = (p.get("canvas") or {}).get("boxes", {})
        h = p.get("hypothesis") or {}
        sols = p.get("solutions") or []
        prob_boxes = any(boxes.get(k) for k in ("users", "problems", "today", "challenges"))
        g = {
            "Get some context": "done" if (raw.get("Source Material", "").strip() or p.get("canvas")) else "not yet",
            "Frame the problem": "done" if (prob_boxes and h.get("text")) else ("open" if (prob_boxes or h.get("text")) else "not yet"),
            "Frame the solution": "done" if (boxes.get("solution") and h.get("kind") == "full") else
                                  ("open" if (boxes.get("solution") or any(x["status"] == "chosen" for x in sols)) else "not yet"),
            "Dig deeper on users": "done" if p.get("users") else "not yet",
            "Explore possible solutions": "done" if any(x["status"] == "chosen" for x in sols) else ("open" if sols else "not yet"),
            "Map the solution": "done" if acts else "not yet",
            "Expand the map": "done" if has_details else "not yet",
            "Create your release strategy": "done" if p.get("releases") else "not yet",
            "Development strategy & build": "open" if (p.get("dev") or built) else "not yet",
            "Release and learn": "open" if p.get("build_history") else "not yet",
            "Map your users' journey today": "done" if p.get("journey") and p["journey"].get("activities") else "not yet",
            "Envision your solution": "open" if (p.get("narrative") or p.get("experience")) else "not yet",
            "Identify metrics": "open" if (p.get("measures") or {}).get("rows") else "not yet",
            "Test confidence & find your next best test": "open" if (p.get("risk_board") or {}).get("tests") else "not yet",
        }[step]
        return (g, "")
    steps = {k: got.get(k) or guess(k) for k in TIMELINE + ANYTIME}
    if not now:
        now = next((k for k in NOW_ORDER if steps[k][0] != "done"), NOW_ORDER[-1])
        if now == "Frame the solution" and steps["Explore possible solutions"][0] == "open":
            now = "Explore possible solutions"
    return {"steps": steps, "now": now, "recorded": bool(got)}


def pdf_link(p):
    """A link to the PDF summary, if Experience lists one."""
    for line in p.get("experience") or []:
        if "pdf" in line.lower():
            m = re.search(r"\]\((\S+?)\)", line) or re.search(r"(https?://\S+|\S+\.pdf)", line)
            if m:
                return m.group(1)
    return None


# Progress map colours: the side of the canvas each step belongs to. Fill says how far along it is.
PM = {"g": ("#2e8b47", "#d4ecd9", "#2e8b47"),               # the start
      "r": ("#b77a7a", "#ead8d8", "#9c6464"),               # problem side
      "b": ("#688aab", "#d3dde8", "#53779b")}               # solution side


def _plain(t):
    return re.sub(r"[*_`\[\]]", "", re.sub(r"\]\([^)]*\)", "]", t or ""))


def _wrap(t, n):
    out, cur = [], ""
    for w in (t or "").split():
        if len((cur + " " + w).strip()) > n and cur:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    return out


def progress_svg(pr):
    """The progress map as one SVG: a hub where we understand needs and choose a solution (a split framing dot,
    a circle up to Explore possible solutions, an equilateral triangle down to users and today's journey), then a
    line of evenly spaced steps (Tufte: equal distance, so space doesn't suggest time that isn't there)."""
    st = pr["steps"]
    D, C, R = 160, (300, 265), 34
    ctx, Y = C[0] - D, C[1]
    xs = [C[0] + D * i for i in range(1, 6)]
    T = 190
    TH = T * 3 ** 0.5 / 2
    ROW2 = Y + TH
    U, J = (C[0] - T / 2, ROW2), (C[0] + T / 2, ROW2)
    dash = 'stroke-dasharray="6 5"'
    halo = 'paint-order="stroke" stroke="#ffffff" stroke-width="6" stroke-linejoin="round"'
    o = [f'<svg class="pm-svg" viewBox="0 0 1170 560" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Progress map">',
         '<defs>' + "".join(f'<marker id="pm{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                            f'<path d="M0 0 L10 5 L0 10 Z" fill="{c}"/></marker>' for n, c in (("r", PM["r"][2]), ("b", PM["b"][2]))) + '</defs>']
    def fill(k, pal):
        s0 = st[k][0]
        return PM[pal][0] if s0 == "done" else PM[pal][1] if s0 == "open" else "#ffffff"
    def labels(x, y, label, note, dy=38, n=16):
        out, ls = [], _wrap(label, n)
        for i, l in enumerate(ls):
            out.append(f'<text x="{x:.1f}" y="{y + dy + i * 18:.1f}" text-anchor="middle" class="pm-l">{E(l)}</text>')
        for i, l in enumerate(_wrap(_plain(note), 22)[:3]):
            out.append(f'<text x="{x:.1f}" y="{y + dy + 2 + len(ls) * 18 + i * 16:.1f}" text-anchor="middle" class="pm-n">{E(l)}</text>')
        return "".join(out)
    def nowmark(x, y, k, side=False):
        if pr["now"] != k:
            return ""
        if side:
            return f'<text x="{x + 66}" y="{y - 36}" class="pm-now">◀ now</text>'
        return f'<text x="{x}" y="{y - 24}" text-anchor="middle" class="pm-now">now ▼</text>'
    def node(x, y, k, pal, dashed=False):
        d = ' stroke-dasharray="4 3"' if dashed and st[k][0] == "not yet" else ""
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="{fill(k, pal)}" stroke="{PM[pal][2]}" stroke-width="2.5"{d}/>'
                + labels(x, y, STEP_LABELS.get(k, k), st[k][1]) + nowmark(x, y, k))
    def split(x, y, r, kl, kr, sw=2.5):
        return (f'<path d="M{x} {y - r} A{r} {r} 0 0 0 {x} {y + r} Z" fill="{fill(kl, "r")}" stroke="{PM["r"][2]}" stroke-width="{sw}"/>'
                f'<path d="M{x} {y - r} A{r} {r} 0 0 1 {x} {y + r} Z" fill="{fill(kr, "b")}" stroke="{PM["b"][2]}" stroke-width="{sw}"/>')
    o.append(f'<text x="{ctx - 30}" y="44" class="pm-h" fill="#8a5555">Understand needs</text>')
    o.append(f'<text x="{xs[0] - 15}" y="44" class="pm-h" fill="#4f6f8f">Choose solution · tell the story · slice · build · learn</text>')
    o.append(f'<line x1="{ctx}" y1="{Y}" x2="{xs[4]}" y2="{Y}" stroke="#d8d4cc" stroke-width="4"/>')
    o.append(f'<path d="M{xs[4]} {Y - 16} V150 H{xs[2]} V{Y - 26}" fill="none" stroke="{PM["b"][2]}" stroke-width="2" {dash} marker-end="url(#pmb)"/>')
    o.append(f'<text x="{(xs[2] + xs[4]) / 2}" y="142" text-anchor="middle" class="pm-loopl">After each release: learn, then re-plan</text>')
    # the bridge: a circle through Explore possible solutions
    import math
    cx, cy, r = C[0], 176, 56
    pt = lambda d: (cx + r * math.cos(math.radians(d)), cy + r * math.sin(math.radians(d)))
    for a, b in ((pt(112), pt(247)), (pt(293), pt(68))):
        o.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} A{r} {r} 0 0 1 {b[0]:.1f} {b[1]:.1f}" stroke="{PM["b"][2]}" stroke-width="2" fill="none" {dash} marker-end="url(#pmb)"/>')
    # the triangle: framing → users → today's journey → back to framing
    def toward(p0, q, d):
        dx, dy = q[0] - p0[0], q[1] - p0[1]
        l = math.hypot(dx, dy)
        return (p0[0] + dx / l * d, p0[1] + dy / l * d)
    o.append(f'<line x1="{C[0]}" y1="{C[1]}" x2="{U[0]:.1f}" y2="{U[1]:.1f}" stroke="#dcc2c2" stroke-width="4"/>')
    u1, j1 = toward(U, J, 17), toward(J, U, 19)
    o.append(f'<path d="M{u1[0]:.1f} {u1[1]:.1f} L{j1[0]:.1f} {j1[1]:.1f}" stroke="{PM["r"][2]}" stroke-width="2" fill="none" {dash} marker-end="url(#pmr)"/>')
    j2, c2 = toward(J, C, 17), toward(C, J, R + 4)
    o.append(f'<path d="M{j2[0]:.1f} {j2[1]:.1f} L{c2[0]:.1f} {c2[1]:.1f}" stroke="{PM["r"][2]}" stroke-width="2" fill="none" {dash} marker-end="url(#pmr)"/>')
    # the framing dot, split: problem half, solution half
    o.append(split(C[0], C[1], R, "Frame the problem", "Frame the solution"))
    o.append(f'<text x="{C[0]}" y="{C[1] + R + 24}" text-anchor="middle" class="pm-l pm-big" {halo}>Frame your idea</text>')
    o.append(f'<text x="{C[0] - 6}" y="{C[1] + R + 42}" text-anchor="end" class="pm-n" fill="#8a5555" {halo}>problem</text>'
             f'<text x="{C[0] + 6}" y="{C[1] + R + 42}" class="pm-n" fill="#4f6f8f" {halo}>solution</text>')
    if pr["now"] in ("Frame the problem", "Frame the solution"):
        o.append(f'<text x="{C[0] + R + 8}" y="{C[1] - R}" class="pm-now">◀ now</text>')
    # nodes
    o.append(node(ctx, Y, "Get some context", "g"))
    o.append(node(U[0], U[1], "Dig deeper on users", "r"))
    o.append(node(J[0], J[1], "Map your users' journey today", "r", dashed=True))
    ek = "Explore possible solutions"
    o.append(f'<circle cx="{C[0]}" cy="120" r="15" fill="{fill(ek, "b")}" stroke="{PM["b"][2]}" stroke-width="2.5"/>')
    o.append(f'<text x="{C[0]}" y="76" text-anchor="middle" class="pm-l">Explore possible</text>'
             f'<text x="{C[0]}" y="94" text-anchor="middle" class="pm-l">solutions</text>')
    for i, l in enumerate(_wrap(_plain(st[ek][1]), 15)[:3]):
        o.append(f'<text x="{C[0]}" y="{174 + i * 14}" text-anchor="middle" class="pm-n">{E(l)}</text>')
    o.append(nowmark(C[0], 120, ek, side=True))
    for x, k in zip(xs, TIMELINE[3:]):
        o.append(node(x, Y, k, "b"))
    ex = xs[0] + D / 2
    o.append(f'<path d="M{ex} {Y} V{ROW2 - 17:.1f}" fill="none" stroke="{PM["b"][2]}" stroke-width="2" {dash} marker-end="url(#pmb)"/>')
    o.append(node(ex, ROW2, "Envision your solution", "b"))
    # any time: both sides, so split dots
    o.append(f'<rect x="{ex + D / 2 + 5}" y="{ROW2 - 52:.1f}" width="{2 * D - 10}" height="150" rx="12" fill="#f1f0ec"/>')
    o.append(f'<text x="{ex + D}" y="{ROW2 - 30:.1f}" text-anchor="middle" class="pm-any">Any time, as often as you like</text>')
    for x, k in ((ex + D, "Identify metrics"), (ex + 2 * D, "Test confidence & find your next best test")):
        o.append(split(x, ROW2, 15, k, k) + labels(x, ROW2, k, st[k][1]) + nowmark(x, ROW2, k))
    o.append("</svg>")
    return "".join(o)


def render_progress(p, title):
    pr = p["progress"]
    pdf = pdf_link(p)
    dl = f'<a class="pdfbtn" href="{E(pdf)}" download>⬇ Download the summary (PDF)</a>' if pdf else ""
    sw = lambda bg, bd: f'<i class="pm-k" style="background:{bg};border-color:{bd}"></i>'
    key = ('<div class="pm-key2">'
           f'<span>{sw("#fff", "#8b867c")}{KEY_LABELS[0]}</span><span>{sw("#e4e1da", "#8b867c")}{E(KEY_LABELS[1])}</span>'
           f'<span>{sw("#8b867c", "#8b867c")}{KEY_LABELS[2]}</span>'
           f'<span>{sw(PM["r"][0], PM["r"][2])}Problem side</span><span>{sw(PM["b"][0], PM["b"][2])}Solution side</span>'
           f'<span>{sw(PM["g"][0], PM["g"][2])}The start</span>'
           f'<span><i class="pm-k pm-kl" style="background:{PM["r"][0]};border-color:{PM["r"][2]}"></i><i class="pm-k pm-kr" style="background:{PM["b"][0]};border-color:{PM["b"][2]}"></i>Both sides</span></div>')
    return (f'<section id="progress"><div class="pm-wrap"><div class="pm-head"><h2>Where we are</h2>'
            f'<span class="pm-sub">{E(title)} — progress so far</span>{dl}</div>'
            f'<div class="pm-box">{progress_svg(pr)}</div>{key}</div></section>')


COMIC_PANELS = []   # set by render_html from <name>.comic.html beside the map file


def load_comic_panels(base_dir, source_name):
    """Panels saved beside the map file as <name>.comic.html: one <section class="panel" data-title="…"> each,
    520×420, inline SVG/CSS only. Scripts and event handlers are dropped."""
    stem = re.sub(r"\.storymap\.md$|\.md$", "", source_name)
    f = Path(base_dir) / f"{stem}.comic.html"
    if not f.exists():
        return []
    t = re.sub(r"<!--.*?-->", "", f.read_text(encoding="utf-8"), flags=re.S)
    out = []
    for m in re.finditer(r'<section[^>]*class="[^"]*\bpanel\b[^"]*"[^>]*>(.*?)</section>', t, re.S | re.I):
        tm = re.search(r'data-title="([^"]*)"', m.group(0)[:300])
        inner = re.sub(r"<script\b.*?</script>", "", m.group(1), flags=re.S | re.I)
        inner = re.sub(r"\son[a-z]+\s*=\s*(\"[^\"]*\"|'[^']*')", "", inner, flags=re.I)
        out.append({"title": html.unescape(tm.group(1)) if tm else "", "html": inner})
    return out


COMIC_CSS = """<link href="https://fonts.googleapis.com/css2?family=Bangers&family=Comic+Neue:wght@700&display=swap" rel="stylesheet"><style>
.comic{display:flex;flex-wrap:wrap;gap:18px 16px;margin:.6rem 0 1rem}.comic .cp{margin:0;width:312px;cursor:zoom-in}
.comic .cpi{width:312px;height:252px;overflow:hidden;box-shadow:4px 4px 0 #111;transition:transform .15s}.comic .cpi>div{width:520px;height:420px;transform:scale(.6);transform-origin:0 0}
.comic .cp:hover .cpi{transform:rotate(-1deg) scale(1.02)}.comic figcaption{font:700 13px/1.3 Inter,system-ui,sans-serif;margin-top:8px;color:#333}
.comic .cp.big{width:520px;cursor:zoom-out}.comic .cp.big .cpi{width:520px;height:420px}.comic .cp.big .cpi>div{transform:none}
.comicnote{font-size:.85rem;color:#555;margin:.2rem 0 .4rem}</style>"""
COMIC_JS = ('<script>document.querySelectorAll(".comic .cp").forEach(function(c){function t(){c.classList.toggle("big")}'
            'c.addEventListener("click",t);c.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();t()}})})</script>')


def render_comic(links):
    """The design comic's panels, right on the page (not just a link). Click a panel to see it full size."""
    figs = "".join(f'<figure class="cp" tabindex="0" aria-label="{E(c["title"])}"><div class="cpi"><div>{c["html"]}</div></div>'
                   f'<figcaption>{E(c["title"])}</figcaption></figure>' for c in COMIC_PANELS)
    link = " ".join(inline_md_links(re.sub(r"\s*\[needs refresh\]", "", x, flags=re.I)) for x in links)
    stale = any(re.search(r"\[needs refresh\]", x, re.I) for x in links)
    return (COMIC_CSS + f'<p class="comicnote">{len(COMIC_PANELS)} panels, following the map left to right. Click a panel to see it full size.'
            + (f" {link}" if link else "") + (' <span class="stale">Needs a refresh</span>' if stale else "")
            + f'</p><div class="comic">{figs}</div>' + COMIC_JS)


def render_envision(p):
    """Envision the experience: narrative, design comic, UI screens (envision-the-experience)."""
    parts = []
    parts.append("<p class='envnote'>Three ways to picture it, in rising fidelity: words, then people, then screens. "
                 "Do it any time; after the release strategy, aim it at a release.</p>")
    parts.append("<div class='envh'><h3>The narrative</h3><span class='envhow'>the story in words</span></div>")
    parts.append(render_narrative(p["narrative"]) if p["narrative"] else placeholder("Narrative", SECTION_PROMPTS.get("Narrative")))
    exp = [x for x in (p.get("experience") or []) if not re.match(r"\*\*(Board|Evidence board):?\*\*", x)]
    comics = [x for x in exp if re.search(r"comic|storyboard", x, re.I)]
    screens = [x for x in exp if re.search(r"screen|prototype|lovable|wireframe", x, re.I) and x not in comics]
    other = [x for x in exp if x not in comics and x not in screens and "pdf" not in x.lower()]
    def block(title, how, items, empty):
        h = f"<div class='envh'><h3>{E(title)}</h3><span class='envhow'>{E(how)}</span></div>"
        if items:
            def li(x):
                stale = re.search(r"\[needs refresh\]", x, re.I)
                x = re.sub(r"\s*\[needs refresh\]", "", x, flags=re.I)
                return f"<li>{inline_md_links(x)}" + (' <span class="stale">Needs a refresh</span>' if stale else "") + "</li>"
            return h + "<ul class='blist'>" + "".join(li(x) for x in items) + "</ul>"
        return h + f"<p class='envnote'>{E(empty)}</p>"
    if COMIC_PANELS:
        parts.append("<div class='envh'><h3>Design comic</h3><span class='envhow'>adds people, sometimes rough screens</span></div>"
                     + render_comic(comics))
    else:
        parts.append(block("Design comic", "adds people, sometimes rough screens", comics,
                           "Not made yet. Ask for a design comic (manga house style) any time."))
    parts.append(block("UI screen designs", "tightened, realistic screens", screens,
                       "Not made yet. For something clickable, try prototype-a-release, or Lovable if you connect it."))
    if other:
        parts.append(block("Other", "", other, ""))
    return "".join(parts)


def inline_md_links(t):
    """inline_md plus [text](url) links."""
    out, last = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\((\S+?)\)", t):
        out.append(inline_md(t[last:m.start()]))
        out.append(f'<a href="{E(m.group(2))}">{inline_md(m.group(1))}</a>')
        last = m.end()
    out.append(inline_md(t[last:]))
    return "".join(out)


PROGRESS_CSS = """
/* 2026-12-03: the progress map as a hub, then a line */
.pm-box{overflow-x:auto;margin:8px 0 4px}.pm-svg{display:block;width:100%;min-width:900px;height:auto;max-width:1170px}
.pm-svg text{font-family:Inter,system-ui,-apple-system,sans-serif}.pm-svg .pm-l{font-size:14px;font-weight:700;fill:#1f1e1b}
.pm-svg .pm-big{font-size:15px;font-weight:800}.pm-svg .pm-n{font-size:12px;fill:#6b6b6b}
.pm-svg .pm-h{font-size:14.5px;font-weight:800}.pm-svg .pm-now{font-size:12.5px;font-weight:700;fill:#1f1e1b}
.pm-svg .pm-loopl{font-size:12.5px;font-weight:700;fill:#4f6f8f}.pm-svg .pm-any{font-size:12.5px;font-weight:700;fill:#5f5a50}
.pm-key2{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.82rem;color:#6b6b6b;margin:4px 0 0}
.pm-key2 span{display:inline-flex;align-items:center;gap:6px}
.pm-k{display:inline-block;width:14px;height:14px;border-radius:50%;border:2px solid;box-sizing:border-box}
.pm-kl{width:8px;border-radius:8px 0 0 8px;border-right:none}.pm-kr{width:8px;border-radius:0 8px 8px 0;border-left:none;margin-left:-6px}
/* 2026-12-03: problem first — the waiting solution side, and solutions we've considered */
.cbox.solwait{background:repeating-linear-gradient(135deg,#f1f0ec 0 10px,#e9e7e1 10px 20px);border:2px dashed #b8b2a6!important;color:#5f5a50}
.sols{margin:1.4rem 0 .4rem}.sols h3{margin:0 0 .2rem}.solcount{color:#6b6b6b;font-size:.85rem;margin:0 0 .6rem}
.solstack{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;max-width:1150px}
.solcard{position:relative;background:#f1f7fd;border-left:6px solid #3b6fb6;padding:10px 12px;font-size:.88rem;min-height:118px;display:flex;flex-direction:column;text-align:left}
.solcard h4{margin:0 0 4px;font-size:.95rem}.solcard p{margin:0 0 8px;flex:1}
.solwho{display:block;font-size:.7rem;color:#6b6b6b;margin-bottom:2px}
.solfoot{display:flex;justify-content:space-between;gap:6px;align-items:flex-end;font-size:.74rem;color:#6b6b6b}
.solsize{font-weight:800;border:1.5px solid #3b6fb6;color:#3b6fb6;border-radius:10px;padding:1px 8px;white-space:nowrap}
.solcard.claude{border:2px dashed #8fb0d6;border-left:6px solid #3b6fb6;background:#f7fafd}
.solcard.chosen{background:#dcebf8;box-shadow:0 0 0 3px #3b6fb6;margin-top:6px}
.solgo{position:absolute;top:-10px;left:10px;background:#3b6fb6;color:#fff;font-size:.68rem;font-weight:800;padding:1px 8px;border-radius:8px}
.solcard.parked{opacity:.72}
/* 2026-11-29: playing-card user cards, way-finder headings, real lists, lighter stop sign, envision, progress map */
.uprofile{width:500px}.uprofile .ugrid{grid-template-rows:minmax(190px,auto) minmax(220px,auto)}
.uprofile .upic{justify-content:flex-start;align-items:flex-start}.uprofile .upic svg{width:110px;height:auto}
.uprofile.uorg .ugrid{grid-template-rows:minmax(170px,auto)}.uprofile.uorg .ugrid .uq:nth-child(1),.uprofile.uorg .ugrid .uq:nth-child(2){border-bottom:0}
.uprofile.uorg .upic svg{width:100%;max-width:190px;height:auto}.uprofile.uorg .upic svg.orgscene{max-width:none;border-radius:4px}.uprofile.uexample .ugrid{grid-template-columns:3fr 2fr}.uprofile .uq p{font-size:.78rem}.utype{width:200px;min-height:280px}.utype .utype-body{flex-direction:column;align-items:flex-start}
svg.jfig{width:auto;max-width:100%}
.blist{margin:.2rem 0 0;padding-left:1.1rem}.blist li{margin:.1rem 0}.nlist{list-style:none;margin:0;padding:0}
section>h2{position:sticky;top:0;z-index:30;font-size:2rem;margin:1.6rem 0 .8rem;padding:.35rem 0;background:var(--paper);box-shadow:0 1px 0 var(--line);border:0}
.stop{background:#ef8b86;color:#5a1310}
.envnote{color:#6b6b6b;font-style:italic;margin:.2rem 0 .8rem}.envh{display:flex;align-items:baseline;gap:.8rem;margin:1.3rem 0 .6rem;max-width:1150px}
.envh h3{margin:0;font-size:1.25rem}.envhow{color:#6b6b6b;font-size:.85rem}
.moreq{margin-top:.7rem;background:#fff8d6;border:1px solid #e8d27a;border-radius:8px;padding:.6rem .8rem;font-size:.85rem;max-width:720px}
#progress .pm-wrap{max-width:1150px}.pm-head{display:flex;align-items:baseline;gap:16px;flex-wrap:wrap}
#progress .pm-head h2{position:static;font-size:2rem;margin:1.2rem 0 .2rem;border:0;padding:0;box-shadow:none}
.pm-sub{color:#6b6b6b;margin:0}
.pm-dot{width:34px;height:34px;border-radius:50%;border:2.5px solid #2f8a4a;background:#fff;box-sizing:border-box;flex:none;position:relative;z-index:1;display:inline-block}
.pm-dot.pm-open{background:#cfe9d4}.pm-dot.pm-done{background:#2f8a4a}
.pm-key{position:absolute;left:0;top:0;display:flex;flex-direction:column;align-items:flex-start;gap:4px;font-size:.85rem;color:#6b6b6b}
.pm-key span{display:inline-flex;align-items:center;gap:6px}.pm-key .pm-dot{width:16px;height:16px;border-width:2px}
.pm-timeline{position:relative;display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:8px;margin:34px 0 0}
.pm-timeline::before{content:"";position:absolute;left:6.25%;right:6.25%;top:31px;height:4px;background:#9cc9a7;border-radius:2px}
.pm-step{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center;padding-top:14px;min-width:110px;height:142px;box-sizing:border-box}
.pm-step b{display:block;margin-top:8px;font-size:.92rem}.pm-step small{color:#6b6b6b;font-size:.78rem;margin-top:2px}
.pm-now{position:absolute;top:22px;left:calc(50% + 22px);font-size:.72rem;font-weight:700;color:#2f8a4a}
.pm-anyline{position:relative;display:block;height:150px;margin-top:4px}
.pm-anyline::before{content:"";position:absolute;left:25%;right:6.25%;top:31px;height:4px;background:#9cc9a7;border-radius:2px}
.pm-conn{position:absolute;left:calc(25% - 1px);top:-114px;height:147px;border-left:3px dashed #2f8a4a}
.pm-anylabel{position:absolute;top:44px;left:calc(25% + 10px);max-width:11%;font-weight:700;font-size:.82rem;line-height:1.25;color:#2f8a4a}
.pm-astep{position:absolute;top:0;width:11%;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;text-align:center;padding-top:14px}
.pm-astep b{display:block;margin-top:8px;font-size:.88rem}.pm-astep small{color:#6b6b6b;font-size:.76rem;margin-top:2px}
.pm-loop{position:absolute;left:0;right:0;top:-30px;height:44px;pointer-events:none}.pm-loop svg{width:100%;height:100%;display:block}
.pm-arrowhead{position:absolute;left:calc(68.75% - 6px);top:34px;width:0;height:0;border-left:6px solid transparent;border-right:6px solid transparent;border-top:9px solid #2f8a4a}
.pm-looplabel{position:absolute;left:70%;top:-18px;font-size:.78rem;font-weight:700;color:#2f8a4a;white-space:nowrap}
.pdfbtn{margin-left:auto;align-self:center;background:#2f8a4a;color:#fff;border:0;border-radius:6px;padding:7px 12px;font-weight:600;font-size:.85rem;text-decoration:none}
"""


# ---------------------------------------------------------------- the web page: edit the map and releases, send changes to Claude (#59), idle note (#64)

EDIT_CSS = """
.tl{list-style:none;margin:.3rem 0 0;padding:0}.tl li{margin:.25rem 0}.tl-l{display:inline-block;min-width:2.2em}
.tlegend{max-width:820px}.editnote{color:#2f6f3f}
.editable .card.detail{cursor:grab}.editable .card.detail.dragging{opacity:.4}
.editable .lanecell.dropok,.editable .cell.dropok{outline:2px dashed #2f7fc9;outline-offset:-2px;background:#eef4fb}
.editable .ctext[contenteditable=true]{outline:2px solid #2f7fc9;background:#fff;cursor:text}
.addcard{display:block;width:100%;margin:4px 0 0;border:1px dashed #b9b6ad;background:transparent;color:#8a877f;border-radius:4px;font:inherit;font-size:.8rem;cursor:pointer;padding:2px}
.addcard:hover{border-color:#2f7fc9;color:#2f7fc9}
.card.changed,.ucard.changed{box-shadow:0 0 0 2px #2f7fc9}
.dropline{height:3px;background:#2f7fc9;border-radius:2px;margin:-2px 0;flex:0 0 3px}
.ureorder .uwrap{cursor:grab}.uwrap.dragging{opacity:.4}.udropline{width:4px;align-self:stretch;background:#2f7fc9;border-radius:2px}
#cbar{position:fixed;right:16px;bottom:16px;z-index:100;background:#fff;border:1px solid #d8d4c8;border-radius:10px;box-shadow:0 4px 18px rgba(0,0,0,.12);
  padding:10px 12px;font-size:.85rem;max-width:340px;display:flex;flex-direction:column;gap:6px}
#cbar button{background:#2f7fc9;color:#fff;border:0;border-radius:6px;padding:7px 10px;font-weight:600;cursor:pointer;font-size:.85rem}
#cbar[hidden]{display:none}
.rewrite{margin-top:.5rem;padding:.4rem .55rem;border:2px dashed #8a877f;border-radius:4px;background:#fff}
.rwlab{font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.03em;color:#6b6b6b;margin-bottom:.2rem}
.hrewrite .hyp{margin:0}.stale{display:inline-block;margin-left:6px;background:#fff1d6;border:1px solid #e0a43c;color:#8a5a00;border-radius:10px;padding:0 8px;font-size:.75rem;font-weight:600}#cbar .cstat{color:#6b6b6b}
#idlenote{position:fixed;left:50%;top:18px;transform:translateX(-50%);z-index:101;background:#fff8d6;border:1px solid #e8d27a;border-radius:10px;
  box-shadow:0 4px 18px rgba(0,0,0,.12);padding:12px 16px;font-size:.95rem;display:none;align-items:center;gap:12px}
#idlenote button{border:0;background:transparent;font-size:1.1rem;cursor:pointer;color:#6b6b6b}
"""

V16_CSS = """
.card.detail.learned{--kbg:#e6f6f3;background:#e6f6f3!important;border-left-color:#00897b!important}
.cstat.st-learned,.kstat.st-learned{color:#00796b;font-weight:600}
.relwwl{margin-top:8px;font-size:.78rem;line-height:1.35;color:#3d3a32;border-top:1px solid #e2ddd0;padding-top:6px}
.relwwl p{margin:3px 0}.relwwl a{font-size:.75rem}.relscore{color:#00796b;font-weight:700;margin:2px 0}
.link.z-learned{background:#eef8f6;border:2px solid #00897b;border-radius:6px;padding:10px 14px;margin-top:12px}.link.z-learned p{margin:4px 0}
.flip{position:absolute;top:0;right:0;width:24px;height:24px;border:0;padding:0;background:none;cursor:pointer;z-index:3}
.card{position:relative}
.flip::before{content:"";position:absolute;top:0;right:0;border-style:solid;border-width:0 18px 18px 0;border-color:transparent #d9d4c7 transparent transparent;transition:border-width .12s}
.flip.has::before{border-color:transparent #6b6457 transparent transparent}
.flip:hover::before,.flip:focus-visible::before{border-width:0 24px 24px 0}
.flip:focus-visible{outline:2px solid #3b6ea8;outline-offset:1px}
.flip .n{position:absolute;top:1px;right:2px;font:700 9px/1 system-ui,sans-serif;color:#fff;pointer-events:none}
.flip:not(.has) .n{display:none}
#cb-wrap{position:fixed;inset:0;background:rgba(30,28,24,.45);display:none;align-items:center;justify-content:center;z-index:9999;padding:16px}
#cb-wrap.on{display:flex}#cb{width:min(600px,100%);perspective:1600px}
#cb-inner{display:grid;transition:transform .45s;transform-style:preserve-3d}#cb-inner.back{transform:rotateY(180deg)}
#cb .face{grid-area:1/1;background:#fffdf4;border-left:8px solid #c9a227;border-radius:3px;box-shadow:0 10px 30px rgba(0,0,0,.25);backface-visibility:hidden;-webkit-backface-visibility:hidden;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:#2b2a27}
#cb .front{padding:40px 32px;display:flex;flex-direction:column;justify-content:space-between;gap:20px}#cb .front h3{font-size:26px;line-height:1.2;margin:0}
#cb .backside{transform:rotateY(180deg);overflow:auto;max-height:88vh;padding:22px 26px 18px}
.bk-head{border-bottom:1px solid #e6dfc9;padding-bottom:8px;margin-bottom:10px}.bk-head small{color:#8a836f;font-size:11px;text-transform:uppercase;letter-spacing:.06em}.bk-head b{display:block;font-size:17px}
.sec{margin:10px 0 0}.sec h4{margin:0 0 2px;font-size:12px;color:#6b6457;text-transform:uppercase;letter-spacing:.05em}
.sec div[contenteditable]{padding:3px 5px;margin-left:-5px;border-radius:3px;outline:none;white-space:pre-wrap}
.sec div[contenteditable]:hover{background:#f6f0dc}.sec div[contenteditable]:focus{background:#fff;box-shadow:0 0 0 2px #c9a227}
.sec.claude div{color:#555;font-style:italic}.sec.ro div{color:#5b5648}
.bk-foot{display:flex;gap:8px;justify-content:space-between;align-items:center;margin-top:16px;padding-top:10px;border-top:1px solid #e6dfc9;flex-wrap:wrap}
#cb button,#cb select,.mapbar button{font:14px system-ui;padding:6px 12px;border-radius:4px;border:1px solid #b9b19b;background:#fff;cursor:pointer;min-height:36px;color:#2b2a27}
.bk-empty{color:#8a836f;font-style:italic}
.mapbar{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:8px 0 12px;font:14px system-ui,sans-serif}
.mapbar .seg{display:inline-flex;border:1px solid #b9b19b;border-radius:6px;overflow:hidden}.mapbar .seg button{border:0;border-radius:0;font-weight:600}
.mapbar .seg button[aria-pressed=true]{background:#3d3a32;color:#fff}.mapbar .desc{color:#6b6457;max-width:60ch}
.mapbar .slices{display:flex;gap:6px;align-items:center;margin-left:auto}
.tw{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;margin:0 6px 0 -2px;border:1px solid #b9b19b;border-radius:4px;background:#fff;cursor:pointer;font-size:11px;vertical-align:middle;transition:transform .15s}
.lane-label.closed .tw{transform:rotate(-90deg)}.lane-label.closed .relprog,.lane-label.closed .relmet,.lane-label.closed .relwwl{display:none}
.lanecell.closed{background:#ebe6d6;border-top:3px solid #b9b19b;min-height:0;height:46px;padding:0;overflow:visible;position:relative}
.lanecell .peek{display:none}
.lanecell.closed>*{display:none}.lanecell.closed>.peek{display:block;position:absolute;left:10px;top:12px;z-index:2;font-size:.85rem;color:#3d3a32;white-space:nowrap}
#om{overflow-x:auto;padding:4px 2px 10px}.om-row{display:flex;gap:10px;align-items:flex-start;width:max-content}
.om-col{display:flex;flex-direction:column;gap:6px;width:150px}
.om-who{font-size:10.5px;color:#8a836f;line-height:1.25;height:40px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.om-act{background:#fdebd9;border-left:6px solid #e07b23;padding:8px 9px;font:700 13px/1.25 system-ui;color:#5a3108;height:58px;box-sizing:border-box;overflow:hidden;box-shadow:0 1px 2px rgba(0,0,0,.12)}
.om-step{background:#e3edfb;border-left:6px solid #3f78c4;padding:6px 9px;font:13px/1.25 system-ui;color:#1f3c66;min-height:40px;box-shadow:0 1px 2px rgba(0,0,0,.1)}
.om-hint{display:flex;flex-wrap:wrap;align-items:center;gap:3px;margin-top:5px;opacity:.55}.om-step:hover .om-hint{opacity:1}
.om-hint i{flex:none;width:7px;height:7px;border-radius:50%;display:inline-block;box-sizing:border-box}.om-hint i.b{background:#2f7a3e}.om-hint i.n{border:1px solid #8a836f}
.om-hint span{font-size:10px;color:#5b5648;margin-left:3px}
.om-begin,.om-end{width:86px;height:86px;flex:none;margin-top:46px;display:flex;align-items:center;justify-content:center;text-align:center;font:600 10.5px/1.2 system-ui;padding:8px}
.om-begin{border-radius:50%;background:#7cc68a;border:3px solid #2f7a3e;color:#123d1b}
.om-end{background:#ef8b86;color:#5a0f0b;clip-path:polygon(30% 0,70% 0,100% 30%,100% 70%,70% 100%,30% 100%,0 70%,0 30%)}
.om-foot{color:#6b6457;font-size:13px;margin:10px 0 0}
@media (prefers-reduced-motion:reduce){#cb-inner,.tw,.flip::before{transition:none}}
"""

BOARD_JS = r"""<div id="cb-wrap" role="dialog" aria-modal="true" aria-label="Card"><div id="cb"><div id="cb-inner">
<div class="face front"><h3 id="cb-ftext"></h3><div style="display:flex;justify-content:space-between;align-items:center"><span id="cb-fcount" class="bk-empty"></span><button type="button" id="cb-toback">Flip to the back ↻</button></div></div>
<div class="face backside"><div class="bk-head"><small>Back of the card</small><b id="cb-btext"></b></div><div id="cb-secs"></div>
<div class="bk-foot"><select id="cb-add" aria-label="Add to the back"><option value="">+ Add to the back…</option></select><span><button type="button" id="cb-tofront">↻ Front</button> <button type="button" id="cb-close">Close</button></span></div></div>
</div></div></div>
<script>
(function(){
  var grid=document.querySelector('.grid'); if(!grid)return;
  var ST=window.SM_STATE||{}, save=function(c){if(window.smSave)window.smSave(c);}, ev=function(e,d){if(window.smEvent)window.smEvent(e,d);};
  // ---- the back of the card
  var KINDS=[['why',"Why they'd want to"],['looks','Looks like'],['build','Build notes'],['risk','Risks & questions'],['sketch','Sketches'],['metrics','Metrics'],['learned','What we learned'],['notes','Notes'],['claude',"Claude's notes"]];
  var RO={status:1,for:1};
  var wrap=document.getElementById('cb-wrap'),inner=document.getElementById('cb-inner'),secs=document.getElementById('cb-secs'),add=document.getElementById('cb-add');
  KINDS.forEach(function(k){var o=document.createElement('option');o.value=k[0];o.textContent=k[1];add.appendChild(o);});
  var cur=null,curBtn=null,opened=0;
  function backOf(card){try{return JSON.parse(card.dataset.back||'[]');}catch(e){return [];}}
  function stepOf(card){var c=card.closest('.cell[data-step]');return c?c.dataset.step:'';}
  function paint(b,card){var n=backOf(card).length;b.classList.toggle('has',n>0);b.querySelector('.n').textContent=n||'';
    b.title=n?'Flip to the back ('+n+' thing'+(n>1?'s':'')+')':'Nothing on the back yet: flip to add';b.setAttribute('aria-label',b.title);}
  function render(){var b=backOf(cur);secs.innerHTML='';
    if(!b.length){secs.innerHTML='<p class="bk-empty">Nothing on the back yet. Add why people would want this, a sketch, build notes, risks or metrics.</p>';}
    b.forEach(function(x,i){var d=document.createElement('div');d.className='sec'+(x[0]==='claude'?' claude':'')+(RO[x[0]]?' ro':'');
      var h=document.createElement('h4');h.textContent=x[1];var t=document.createElement('div');t.textContent=x[2];
      if(!RO[x[0]]){t.contentEditable='true';t.addEventListener('focus',function(){t.dataset.before=t.textContent;});
        t.addEventListener('blur',function(){var now=t.textContent.trim(),was=(t.dataset.before||'').trim();if(now===was)return;
          var bb=backOf(cur);bb[i][2]=now;cur.dataset.back=JSON.stringify(bb);
          save({type:'back',card:cur.dataset.card,step:stepOf(cur),section:x[1],from:was,to:now});ev('card_back','section_edited:'+x[0]);});}
      d.appendChild(h);d.appendChild(t);secs.appendChild(d);});}
  function open(card,btn){cur=card;curBtn=btn;var t=card.dataset.card||'';document.getElementById('cb-ftext').textContent=t;document.getElementById('cb-btext').textContent=t;
    var n=backOf(card).length;document.getElementById('cb-fcount').textContent=n?n+' thing'+(n>1?'s':'')+' on the back':'Nothing on the back yet';
    render();inner.classList.remove('back');wrap.classList.add('on');opened=Date.now();
    requestAnimationFrame(function(){requestAnimationFrame(function(){inner.classList.add('back');});});
    document.getElementById('cb-tofront').focus();ev('card_back','opened');}
  function close(){if(!cur)return;if(Date.now()-opened>3000)backOf(cur).forEach(function(x){ev('card_back','read:'+x[0]);});
    wrap.classList.remove('on');if(curBtn){paint(curBtn,cur);curBtn.focus();}cur=null;}
  document.getElementById('cb-toback').onclick=function(){inner.classList.add('back');};
  document.getElementById('cb-tofront').onclick=function(){inner.classList.remove('back');};
  document.getElementById('cb-close').onclick=close;
  wrap.addEventListener('click',function(e){if(e.target===wrap)close();});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&wrap.classList.contains('on'))close();});
  add.onchange=function(){var k=add.value;if(!k||!cur)return;var lab=KINDS.filter(function(x){return x[0]===k;})[0][1];
    var bb=backOf(cur);bb.push([k,lab,'']);cur.dataset.back=JSON.stringify(bb);render();add.value='';ev('card_back','section_added:'+k);
    var eds=secs.querySelectorAll('[contenteditable]');if(eds.length)eds[eds.length-1].focus();};
  function decorate(card){if(card.querySelector(':scope>.flip')||card.dataset.back===undefined)return;
    var b=document.createElement('button');b.type='button';b.className='flip';b.draggable=false;b.innerHTML='<span class="n"></span>';card.appendChild(b);paint(b,card);
    ['pointerdown','mousedown','dragstart','touchstart'].forEach(function(e){b.addEventListener(e,function(x){x.stopPropagation();},true);});
    b.addEventListener('click',function(x){x.stopPropagation();x.preventDefault();open(card,b);});}
  grid.querySelectorAll('.card.detail[data-back]').forEach(decorate);
  // ---- the map bar: full map or orientation view, and folding release slices
  var labels=[].slice.call(grid.querySelectorAll('.lane-label.rel-label[data-rel]'));
  var om=document.getElementById('om'),bar=document.createElement('div');bar.className='mapbar';
  bar.innerHTML='<div class="seg" role="group" aria-label="Map view"><button type="button" data-v="full">Full map</button><button type="button" data-v="orientation">Orientation map</button></div>'
    +'<span class="desc"><b>Orientation map:</b> just the backbone, activities with their steps hanging below. No details, no releases.</span>'
    +(labels.length?'<span class="slices"><b>Release slices</b><button type="button" data-a="built">Close built releases</button><button type="button" data-a="all">Open all</button></span>':'');
  var anchor=om||grid.parentElement; anchor.parentElement.insertBefore(bar,anchor);
  function view(v,user){var o=v==='orientation'&&om;if(om)om.hidden=!o;grid.parentElement.style.display=o?'none':'';
    var sl=bar.querySelector('.slices');if(sl)sl.style.display=o?'none':'';
    bar.querySelectorAll('.seg button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===(o?'orientation':'full')));});
    if(user){save({type:'view',view:o?'orientation':'full'});ev('board_view',o?'orientation':'full');}}
  var closed=(ST.closed||[]).slice();
  function rid(l){return l.dataset.rel;}
  function cells(r){return grid.querySelectorAll('.lanecell[data-rel="'+r+'"]');}
  function apply(l){var r=rid(l),c=closed.indexOf(r)>=0;l.classList.toggle('closed',c);var b=l.querySelector('.tw');if(b){b.setAttribute('aria-expanded',String(!c));b.title=(c?'Open ':'Close ')+r;}
    [].forEach.call(cells(r),function(x){x.classList.toggle('closed',c);});}
  function setClosed(list,user,what){closed=list;labels.forEach(apply);if(user){save({type:'slices',closed:closed.slice()});ev('board_view',what);}}
  labels.forEach(function(l){var r=rid(l),name=l.querySelector('.relname');var b=document.createElement('button');b.type='button';b.className='tw';b.textContent='▼';
    b.addEventListener('click',function(e){e.stopPropagation();var c=closed.indexOf(r)>=0;setClosed(c?closed.filter(function(x){return x!==r;}):closed.concat([r]),true,c?'slice_opened':'slice_closed');});
    name.insertBefore(b,name.firstChild);
    var n=0;[].forEach.call(cells(r),function(x){n+=x.querySelectorAll('.card.detail').length;});
    var prog=(l.querySelector('.relprog')||{}).textContent||'',lc=+(l.dataset.learned||0);
    var h=[n+' card'+(n===1?'':'s')+' hidden',prog.trim(),lc?'<b>'+lc+' change'+(lc===1?'':'s')+' from learning</b>':''].filter(Boolean).join(' · ');
    var first=cells(r)[0];if(first){var p=document.createElement('div');p.className='peek';p.innerHTML=h+'  ·  click ▶ to open';first.appendChild(p);}});
  bar.addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;
    if(t.dataset.v)view(t.dataset.v,true);
    if(t.dataset.a==='all')setClosed([],true,'slice_opened');
    if(t.dataset.a==='built')setClosed(labels.filter(function(l){var m=(l.querySelector('.relprog')||{}).textContent||'';var x=m.match(/(\d+) of (\d+) built/);return x&&x[1]===x[2];}).map(rid),true,'slice_closed');});
  labels.forEach(apply);view(ST.view||'full',false);
})();
</script>"""


IDLE_JS = """<div id="idlenote" role="status"><span><b>Done for the day?</b> Tell Claude, and it'll save your place.</span>
<button type="button" aria-label="Dismiss" id="idleclose">×</button></div>
<script>
(function(){
  var LIMIT=30*60*1000, last=Date.now(), note=document.getElementById('idlenote'), dismissed=false;
  function act(){last=Date.now();dismissed=false;note.style.display='none';}
  ['mousemove','mousedown','keydown','scroll','touchstart','wheel'].forEach(function(e){window.addEventListener(e,act,{passive:true});});
  document.getElementById('idleclose').onclick=function(){dismissed=true;note.style.display='none';};
  setInterval(function(){if(!dismissed&&Date.now()-last>=LIMIT)note.style.display='flex';},30000);
})();
</script>"""

EDIT_JS = r"""<div id="cbar" hidden><div><b>Your changes</b> · <span id="ccount">0</span></div>
<div class="cstat" id="cstat"></div>
<button type="button" id="csend">Send changes to Claude</button>
<div class="cstat" id="chint">Copies your changes. Paste them into your chat with Claude.</div></div>
<script>
(function(){
  var c0=document.querySelector('.grid .cell[data-step]'), uset=document.querySelector('.users');
  if(!c0&&!uset)return;
  var root=c0?c0.closest('section'):document.createElement('div'); root.classList.add('editable');
  var KEY='storymap-changes:'+document.title.replace(' — Evidence board',' — Story Map'), changes=[], db=null;
  try{changes=JSON.parse(localStorage.getItem(KEY)||'[]');}catch(e){changes=[];}
  var bar=document.getElementById('cbar'),cnt=document.getElementById('ccount'),stat=document.getElementById('cstat');
  function relName(r){return r?r:'not yet in a release';}
  function describe(c){
    if(c.type==='move')return 'Moved "'+c.card+'" (step: '+c.step+') from '+relName(c.from)+' to '+relName(c.to)+(c.toStep&&c.toStep!==c.step?' (now under step: '+c.toStep+')':'');
    if(c.type==='edit')return 'Changed '+c.what+' "'+c.from+'" to "'+c.to+'"'+(c.step?' (step: '+c.step+')':'');
    if(c.type==='add')return 'Added card "'+c.text+'" under step: '+c.step+' in '+relName(c.rel);
    if(c.type==='order')return 'Moved "'+c.card+'" '+(c.before?'above "'+c.before+'"':'to the bottom')+' (step: '+c.step+', in '+relName(c.rel)+')';
    if(c.type==='users')return 'Reordered the users: '+c.order.join(', ');
    if(c.type==='back')return 'Changed the back of "'+c.card+'": '+c.section+(c.from?' from "'+c.from+'"':'')+' to "'+c.to+'"'+(c.step?' (step: '+c.step+')':'');
    if(c.type==='slices')return 'Release slices closed: '+(c.closed.length?c.closed.join(', '):'none')+' (keep this under Experience)';
    if(c.type==='view')return 'Switched the map to the '+c.view+' view (keep this under Experience)';
    return JSON.stringify(c);}
  function text(){return 'Changes I made on the story map web page ('+document.title+'):\n'+changes.map(function(c){return '- '+describe(c);}).join('\n');}
  function refresh(){bar.hidden=!changes.length;cnt.textContent=changes.length+(changes.length===1?' change':' changes');
    stat.textContent=db?'Saved for Claude. Next time you talk to Claude, it will pick them up.':'Not saved to Claude yet. Use the button below.';}
  function save(c){
    c.at=new Date().toISOString(); changes.push(c);
    try{localStorage.setItem(KEY,JSON.stringify(changes));}catch(e){}
    if(db){try{db.collection('board_changes').doc(c.at.replace(/[^0-9]/g,'')+Math.floor(Math.random()*1000)).set({change:c,text:describe(c),applied:false});}catch(e){}}
    refresh();}
  window.smSave=save;
  // counts only (card backs opened and read, views, folded slices): saved for Claude to relay, never shown as changes
  window.smEvent=function(ev,detail){if(db){try{db.collection('board_events').doc(Date.now()+''+Math.floor(Math.random()*1000)).set({event:ev,detail:detail,at:new Date().toISOString(),sent:false});}catch(e){}}};
  function cellOf(el){return el.closest('.cell[data-step]');}
  // where a dragged card will land: before the first card whose middle is below the pointer (null = at the bottom)
  function after(cell,y){var cs=[].slice.call(cell.querySelectorAll('.card.detail')).filter(function(c){return c!==window.__drag;});
    for(var i=0;i<cs.length;i++){var r=cs[i].getBoundingClientRect();if(y<r.top+r.height/2)return cs[i];}return null;}
  var line=document.createElement('div');line.className='dropline';
  function showLine(cell,next){cell.insertBefore(line,next||cell.querySelector('.addcard'));}
  function hideLine(){if(line.parentNode)line.parentNode.removeChild(line);}
  function wire(card){
    card.draggable=true;
    card.addEventListener('dragstart',function(e){card.classList.add('dragging');e.dataTransfer.effectAllowed='move';try{e.dataTransfer.setData('text/plain',card.dataset.card||'');}catch(_){} window.__drag=card;});
    card.addEventListener('dragend',function(){card.classList.remove('dragging');});
    var t=card.querySelector('.ctext');
    t.addEventListener('click',function(){if(t.isContentEditable)return;t.dataset.before=t.innerText.trim();t.contentEditable='true';t.focus();card.draggable=false;});
    t.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();t.blur();}if(e.key==='Escape'){t.innerText=t.dataset.before;t.blur();}});
    t.addEventListener('blur',function(){t.contentEditable='false';card.draggable=true;var now=t.innerText.trim(),was=t.dataset.before;
      if(card.dataset.isnew==='1'){card.dataset.isnew='';if(!now){card.remove();return;}var c=cellOf(card);card.dataset.card=now;save({type:'add',text:now,step:c.dataset.step,rel:c.dataset.rel});card.classList.add('changed');return;}
      if(now&&was!==undefined&&now!==was){var c2=cellOf(card);save({type:'edit',what:'card',from:was,to:now,step:c2?c2.dataset.step:''});card.dataset.card=now;card.classList.add('changed');}});
  }
  root.querySelectorAll('.cell[data-step] .card.detail').forEach(wire);
  root.querySelectorAll('.cell[data-step]').forEach(function(cell){
    cell.addEventListener('dragover',function(e){if(window.__drag){e.preventDefault();cell.classList.add('dropok');showLine(cell,after(cell,e.clientY));}});
    cell.addEventListener('dragleave',function(e){if(!cell.contains(e.relatedTarget)){cell.classList.remove('dropok');hideLine();}});
    cell.addEventListener('drop',function(e){e.preventDefault();cell.classList.remove('dropok');hideLine();var card=window.__drag;window.__drag=null;if(!card)return;
      var from=cellOf(card),next=after(cell,e.clientY);
      if(next===card||(from===cell&&next===card.nextElementSibling&&next.classList.contains('card')))return;
      if(from===cell&&!next&&card.nextElementSibling&&card.nextElementSibling.classList.contains('addcard'))return;
      cell.insertBefore(card,next||cell.querySelector('.addcard'));card.classList.add('changed');
      var before=next?next.dataset.card:'';
      if(from===cell)save({type:'order',card:card.dataset.card,step:cell.dataset.step,rel:cell.dataset.rel,before:before});
      else save({type:'move',card:card.dataset.card,step:from.dataset.step,from:from.dataset.rel,to:cell.dataset.rel,toStep:cell.dataset.step,before:before});});
    var b=document.createElement('button');b.type='button';b.className='addcard';b.textContent='+ add a card';b.title='Add a card here';
    b.onclick=function(){var card=document.createElement('div');card.className='card detail k-detail';card.dataset.isnew='1';
      card.innerHTML='<div class="ctext"></div>';cell.insertBefore(card,b);wire(card);var t=card.querySelector('.ctext');t.dataset.before='';t.contentEditable='true';t.focus();};
    cell.appendChild(b);});
  root.querySelectorAll('.card.step[data-step],.card.activity[data-act]').forEach(function(card){
    var t=card.querySelector('.ctext'),what=card.dataset.act?'activity':'step';
    t.addEventListener('click',function(){if(t.isContentEditable)return;t.dataset.before=t.innerText.trim();t.contentEditable='true';t.focus();});
    t.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();t.blur();}if(e.key==='Escape'){t.innerText=t.dataset.before;t.blur();}});
    t.addEventListener('blur',function(){t.contentEditable='false';var now=t.innerText.trim();if(now&&now!==t.dataset.before){save({type:'edit',what:what,from:t.dataset.before,to:now});card.classList.add('changed');}});});
  // users: drag any user card to reorder them; the order goes back to Claude and into the map file
  if(uset){var ud=null,uline=document.createElement('div');uline.className='udropline';
    function ubefore(x,y){var ws=[].slice.call(uset.querySelectorAll('.uwrap')).filter(function(w){return w!==ud;});
      for(var i=0;i<ws.length;i++){var r=ws[i].getBoundingClientRect();if(y<r.top)return ws[i];if(y<=r.bottom&&x<r.left+r.width/2)return ws[i];}return null;}
    uset.classList.add('ureorder');
    uset.querySelectorAll('.uwrap').forEach(function(w){w.draggable=true;
      w.addEventListener('dragstart',function(e){ud=w;w.classList.add('dragging');e.dataTransfer.effectAllowed='move';try{e.dataTransfer.setData('text/plain',w.dataset.user||'');}catch(_){}});
      w.addEventListener('dragend',function(){w.classList.remove('dragging');if(uline.parentNode)uline.parentNode.removeChild(uline);ud=null;});});
    uset.addEventListener('dragover',function(e){if(!ud)return;e.preventDefault();var b=ubefore(e.clientX,e.clientY);uset.insertBefore(uline,b);});
    uset.addEventListener('drop',function(e){if(!ud)return;e.preventDefault();var b=ubefore(e.clientX,e.clientY),w=ud;
      if(uline.parentNode)uline.parentNode.removeChild(uline);
      var was=[].slice.call(uset.querySelectorAll('.uwrap')).map(function(x){return x.dataset.user;}).join('|');
      uset.insertBefore(w,b);var order=[].slice.call(uset.querySelectorAll('.uwrap')).map(function(x){return x.dataset.user;});
      if(order.join('|')!==was){w.querySelector('.ucard').classList.add('changed');save({type:'users',order:order});}});}
  document.getElementById('csend').onclick=function(){var s=text();
    function done(){document.getElementById('chint').textContent='Copied. Paste it into your chat with Claude.';}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(s).then(done,function(){prompt('Copy this and paste it into Claude:',s);});}
    else{prompt('Copy this and paste it into Claude:',s);}};
  refresh();
  if(window.claude&&window.claude.use){window.claude.use('db').then(function(d){db=d;refresh();}).catch(function(){});}
})();
</script>"""


def render_html(doc, source_name, base_dir, piece="all"):
    global DISCUSSIONS, COMIC_PANELS
    p = doc["parsed"]
    COMIC_PANELS = load_comic_panels(base_dir, source_name)
    DISCUSSIONS = p["discussions"]
    meta = doc["meta"]
    title = doc["title"]
    rel = p["releases"]
    users = p["users"]
    is_orient = meta.get("type") == "orientation"
    want = lambda *names: piece == "all" or piece in names
    global TAGINFO
    TAGINFO = {}
    for row in (p.get("assumptions") or {}).get("rows", []):
        if row and row[0]:
            TAGINFO[row[0].strip().upper()] = row[1] if len(row) > 1 else ""
    for d in p.get("discussions") or []:
        TAGINFO[d["id"].upper()] = d.get("topic", "")
    for row in (p.get("measures") or {}).get("rows", []):
        if row and row[0]:
            TAGINFO[row[0].strip().upper()] = row[1] if len(row) > 1 else ""
    sm_state = {"closed": [], "view": "full"}
    for line in p.get("experience") or []:
        mm = re.match(r"\*\*Closed slices:?\*\*:?\s*(.*)$", line)
        if mm:
            sm_state["closed"] = [x.strip().upper() for x in re.split(r"[,\s]+", mm.group(1)) if x.strip()]
        mm = re.match(r"\*\*Map view:?\*\*:?\s*(.*)$", line)
        if mm and "orient" in mm.group(1).lower():
            sm_state["view"] = "orientation"
    if VIEW_OVERRIDE:
        sm_state["view"] = VIEW_OVERRIDE
    H = []

    if piece in ("all", "progress") and not is_orient:
        H.append(render_progress(p, title))
    if piece == "all":
        H.append(render_tag_legend(p))
        src = parse_bullets(doc["raw"].get("Source Material", ""))
        H.append(panel_section("Source material", "<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in src) + "</ul>")
                 if src else ph_section("Source material", "Source Material"))

    # --- the big story
    if want("frame", "canvas", "hypothesis"):
        big, row = [], []
        if want("frame", "canvas"):
            canvas = p["canvas"] or {"boxes": {}, "loose": []}
            if p["canvas"] or not is_orient:
                ckey = ('<div class="ckey"><b>Color key</b>'
                        '<span class="kchip" style="--bg:#fde3e3;--edge:#d64545">Problem</span>'
                        + ("" if problem_only(canvas) else
                           '<span class="kchip" style="--bg:#dcebf8;--edge:#2f7fc9">Solution</span>'
                           '<span class="kchip" style="--bg:#e6f4dc;--edge:#3c9a46">Value</span>')
                        + (f'<span class="kchip ksug">{E(STATUS_LABELS["suggestion"])}</span>' if canvas.get("draft_boxes") else "")
                        + "</div>")
                row.append("<div class='fcanvas'><h3>Opportunity/Epic Canvas</h3>" + render_canvas(canvas) + ckey + "</div>")
        if want("frame", "hypothesis"):
            hyps = [h for h in (p.get("hypotheses") or ([p["hypothesis"]] if p["hypothesis"] else [])) if h.get("text")]
            if len(hyps) > 1:
                # several kinds of user with very different needs: one hypothesis each, side by side, drawn the same way
                row.append("<div class='fhyp fhyps'><h3>HYPOTHESES</h3><div class='hypset'>" + "".join(
                    f"<div class='hypone'><div class='hypfor'>{E(h.get('label') or short_users(h))}</div>"
                    + render_hypothesis(h) + "</div>" for h in hyps) + "</div></div>")
            elif hyps:
                htitle = "Problem hypothesis" if hyps[0].get("kind") == "problem" else "Hypothesis"
                row.append(f"<div class='fhyp'><h3>{htitle}</h3>" + render_hypothesis(hyps[0]) + "</div>")
            elif not is_orient:
                row.append("<div class='fhyp'><h3>Hypothesis</h3>" + placeholder("Hypothesis", SECTION_PROMPTS["Hypothesis"]) + "</div>")
        # Frame layout: hypothesis to the right of the canvas; user models follow directly below.
        if row:
            big.append("<div class='framerow'>" + "".join(row) + "</div>")
        if want("frame") and p.get("solutions"):
            big.append(render_solutions(p["solutions"]))
        for b in p["big_other"]:
            if piece == "all":
                big.append(f"<div class='panel'>{('<h3>' + E(b['title']) + '</h3>') if b['title'] else ''}<ul>"
                           + "".join(f"<li>{inline_md(x)}</li>" for x in b["lines"]) + "</ul></div>")
        H.append(section("The big story", "".join(big)))

    if want("users"):
        H.append(section("Users", ("<p class='legend editnote'>Most important first, as Claude's best guess. "
                                   "Drag the cards to put them in your order.</p>" if piece == "all" and not is_orient else "")
                         + "<div class='users'>" + "".join(render_user_card(u, base_dir) for u in users) + "</div>")
                 if users else ph_section("Users", "Users"))
    if piece == "all":
        H.append(panel_section("Other context", "<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in p["context"]) + "</ul>")
                 if p["context"] else ph_section("Other context", "Other Context"))

    if want("journey") and not is_orient:
        if p["journey"] and p["journey"]["activities"]:
            intro = " · ".join(inline_md(i) for i in begin_end(p["journey"])[2])
            H.append(section("Today's journey", f"<p class='legend'>{intro}</p>{map_key(p['journey'], [], True)}<div class='scroll'>"
                             f"{render_map_grid(p['journey'], [], users, p['measures'], base_dir, journey=True)}</div>"))
        else:
            H.append(ph_section("Today's journey", "Today's Journey"))

    if want("map"):
        label = "Orientation map" if is_orient else "Story map"
        if p["map"] and p["map"]["activities"]:
            intro = " · ".join(inline_md(i) for i in begin_end(p["map"])[2])
            legend = (map_key(p["map"], rel) + "<p class='legend'>Tags: <span class='b rel'>R1</span> release "
                      "<span class='b asm'>F# / A#</span> fact / assumption <span class='b mes'>M#</span> measure "
                      "<span class='b hole'>D#</span> discussion we still need to have"
                      + (" <span class='utag'>" + GENERIC_FIGURE + "<span>Name</span></span> who the card is for (no label: everyone)"
                         if any(c.get("for") for a in p["map"]["activities"] for st in a["steps"] for c in st["details"]) else "")
                      + " · <a href='#legend'>where to find them all</a></p>"
                      + ("<p class='legend editnote'>You can change this map right here: drag cards between release lanes or up and down a column, "
                         "click a card to edit it, or use + to add one. Claude will pick up your changes.</p>" if not is_orient else ""))
            H.append(section(label, f"<p class='legend'>{intro}</p>{legend}{'' if is_orient else orient_view_html(p['map'])}<div class='scroll'>"
                             f"{render_map_grid(p['map'], rel, users, p['measures'], base_dir)}</div>"))
        else:
            H.append(ph_section(label, "Story Map"))

    if want("releases") and not is_orient:
        H.append(section("Release strategy", "".join(render_release(r, p["map"], p["measures"]) for r in rel), sid="releases")
                 if rel else ph_section("Release strategy", "Releases", sid="releases"))
    if piece == "all" and not is_orient:
        H.append(section("Envision the experience", render_envision(p)))
    if want("dev") and not is_orient:
        H.append(section("Development strategy", "".join(render_dev(d) for d in p["dev"]))
                 if p["dev"] else ph_section("Development strategy", "Development Strategy"))
    if want("built", "map") and not is_orient and p.get("build_history"):
        H.append(panel_section("What we've built", render_build_history(p["build_history"]), "built",
                               twistie=piece != "built", open_=True,
                               summary=f'{len(p["build_history"])} so far, newest first'))
    if want("risks") and not is_orient:
        H.append(f'<section id="risks">{render_risk_board(p)}</section>')
    if want("measures") and not is_orient:
        H.append(section("Metrics", render_measure_board(p), sid="metrics"))
    if want("envision") and not is_orient and piece != "all":
        H.append(section("Envision the experience", render_envision(p)))
    if piece in ("narrative",):
        H.append(section("Narrative", render_narrative(p["narrative"])) if p["narrative"] else ph_section("Narrative", "Narrative"))
    if piece in ("confidence",):
        H.append(panel_section("Confidence log", render_table(p["confidence"]), "confidence") if p["confidence"] and p["confidence"]["rows"]
                 else ph_section("Confidence log", "Confidence Log"))
    if want("discussions"):
        H.append(panel_section("Discussions we still need to have", render_discussions(p["discussions"]), "discussions", sid="discussions"))

    if piece == "all":
        d = p["decisions"]
        if d and (d.get("rows") or d.get("bullets")):
            body = render_table(d) if d.get("rows") else "<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in d["bullets"]) + "</ul>"
            H.append(panel_section("Decisions made", body, "decisions", sid="decisions"))
        else:
            H.append(ph_section("Decisions", "Decisions", sid="decisions"))
        H.append(panel_section("Facts & assumptions", f"<p class='legend'>{E(FACTS_NOTE)}</p>" + render_table(facts_first(p["assumptions"])),
                               "assumptions", sid="facts")
                 if p["assumptions"] and p["assumptions"]["rows"] else ph_section("Facts & assumptions", "Assumptions & Evidence", sid="facts"))
        H.append(panel_section("Confidence log", render_table(p["confidence"]), "confidence")
                 if p["confidence"] and p["confidence"]["rows"] else ph_section("Confidence log", "Confidence Log"))
        if not is_orient:
            for key, label in (("delivery", "Delivery"),):
                H.append(panel_section(label, "<ul>" + "".join(f"<li>{inline_md(x)}</li>" for x in p[key]) + "</ul>")
                         if p[key] else ph_section(label, label))
        for x in p["extra"]:
            H.append(panel_section(x["title"], render_generic(x["body"])))
        if p.get("suggestions") and p["suggestions"].get("rows"):
            H.append(panel_section("Claude's suggestions", render_table(p["suggestions"]), "suggestions", twistie=True,
                                   summary=suggestion_summary(p["suggestions"])))
        if p["changelog"]:
            H.append(panel_section("Change log", "<ul class='small'>" + "".join(f"<li>{inline_md(x)}</li>" for x in p["changelog"]) + "</ul>",
                                   "plain", twistie=True, summary=f'{len(p["changelog"])} entries'))

    ver = plugin_version()
    piece_label = "" if piece == "all" else f" · {piece}"
    head = (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{E(title)} — {'Orientation map' if is_orient else 'Evidence board'}{E(piece_label)}</title><style>{CSS}{RISK_CSS}{PROGRESS_CSS}{EDIT_CSS}{V16_CSS}</style></head><body>"
            f"<header><h1>{E(title)}</h1><p>{'Orientation map' if is_orient else 'Evidence board'}{E(piece_label)} · view generated from "
            f"<code>{E(source_name)}</code>{' · updated ' + E(meta['updated']) if meta.get('updated') else ''}. "
            f"The Markdown file is the master copy.</p></header>")
    foot = (f"<footer>Story mapping plugin by Jeff Patton{(' · v' + E(ver)) if ver else ''} · "
            f"regenerate this view after editing the Markdown file.</footer>"
            + (EDIT_JS if piece in ("all", "map") and not is_orient else "")
            + (f"<script>window.SM_STATE={json.dumps(sm_state)};</script>" + BOARD_JS if piece in ("all", "map") and not is_orient else "")
            + (IDLE_JS if piece == "all" else "") + "</body></html>")
    return head + "".join(H) + foot


# ---------------------------------------------------------------- what changed: a yellow highlight that fades (#103)
# Each render remembers what was on the board (a small .seen.json beside the HTML). Next time, anything new or edited
# gets class "jc"; the page glows it yellow, fading over about 30 seconds, once, and scrolls the first one into view.

GLOW_CLASSES = {"card", "cbox", "hyppart", "ucard", "solcard", "release", "devplan", "tcard", "link", "begin", "stop"}
FOCUS_ALIASES = {"frame": "the-big-story", "canvas": "the-big-story", "hypothesis": "the-big-story", "users": "users",
                 "map": "story-map", "details": "story-map", "backbone": "story-map", "journey": "today-s-journey",
                 "releases": "releases", "slices": "releases", "envision": "envision-the-experience", "comic": "envision-the-experience",
                 "make-it-real": "envision-the-experience", "risks": "risks", "metrics": "metrics", "measures": "metrics",
                 "risks-metrics": "risks", "dev": "development-strategy", "build": "what-we-ve-built,development-strategy,releases", "built": "what-we-ve-built",
                 "build-learn": "development-strategy", "discussions": "discussions", "decisions": "decisions", "facts": "facts",
                 "progress": "progress", "solutions": "the-big-story"}


def mark_changes(page, seen_path):
    """Add class "jc" to every glowable element whose words weren't on the board last time. Returns (page, n changed)."""
    import html.parser as HP
    from collections import Counter
    targets, stack = [], []   # targets: [start index, tag, token, text parts]
    line_starts = [0]
    for m in re.finditer("\n", page):
        line_starts.append(m.end())

    class P(HP.HTMLParser):
        skip = 0

        def handle_starttag(self, tag, attrs):
            if tag in ("script", "style"):
                self.skip += 1
            if tag in ("img", "br", "input", "meta", "link", "hr", "source"):
                return
            cls = (dict(attrs).get("class") or "").split()
            tok = next((c for c in cls if c in GLOW_CLASSES), None) or ("tr" if tag == "tr" else None)
            ln, off = self.getpos()
            parent = next((x for _, x in reversed(stack) if x), None)
            t = [line_starts[ln - 1] + off, tag, tok, [], parent] if tok else None
            if t:
                targets.append(t)
            stack.append((tag, t))

        def handle_endtag(self, tag):
            if tag in ("script", "style"):
                self.skip = max(0, self.skip - 1)
            while stack:
                tg, _ = stack.pop()
                if tg == tag:
                    break

        def handle_data(self, data):
            if self.skip:
                return
            for _, t in stack:
                if t:
                    t[3].append(data)

    P(convert_charrefs=True).feed(page)
    sig = lambda t: t[2] + "|" + re.sub(r"\s+", " ", "".join(t[3])).strip().lower()
    now = [sig(t) for t in targets]
    before = None
    try:
        before = Counter(json.loads(Path(seen_path).read_text(encoding="utf-8")).get("sigs", []))
    except Exception:
        before = None   # the first view: nothing to compare with, so nothing glows
    try:
        Path(seen_path).write_text(json.dumps({"sigs": now}, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass
    if before is None:
        return page, 0
    changed = []
    for t, sg in zip(targets, now):
        if before[sg] > 0:
            before[sg] -= 1
        elif sg.split("|", 1)[1]:
            changed.append(t)
    # innermost wins: don't glow a whole release box when a part inside it is the thing that changed
    outer = set()
    for t in changed:
        p_ = t[4]
        while p_ is not None:
            outer.add(id(p_))
            p_ = p_[4]
    changed = [t for t in changed if id(t) not in outer]
    for t in sorted(changed, key=lambda t: -t[0]):
        i = t[0]
        end = page.index(">", i)
        tag_txt = page[i:end]
        m = re.search(r'class="', tag_txt)
        if m:
            page = page[:i + m.end()] + "jc " + page[i + m.end():]
        else:
            page = page[:i + len(t[1]) + 1] + ' class="jc"' + page[i + len(t[1]) + 1:]
    return page, len(changed)


GLOW_CSS = """
.jc.glow{animation:jcglow 30s ease-in 1 both}
@keyframes jcglow{0%,12%{background-color:#fff27a;box-shadow:0 0 0 4px rgba(255,226,64,.75)}100%{box-shadow:0 0 0 0 rgba(255,226,64,0)}}
tr.jc.glow td{animation:jcglow 30s ease-in 1 both}
@media (prefers-reduced-motion: reduce){.jc.glow,tr.jc.glow td{animation:none}.jc.glowstill,tr.jc.glowstill td{background-color:#fff27a!important}}
"""


def glow_js(stamp, focus):
    """Glow what changed (once per render), and bring the right part of the board into view."""
    return ("<script>(function(){var stamp=" + json.dumps(stamp) + ",focus=" + json.dumps(focus or "") + ";"
            "var key='jc-seen:'+location.pathname+':'+document.title,seen=null;try{seen=localStorage.getItem(key);}catch(e){}"
            "var fresh=seen!==stamp;try{localStorage.setItem(key,stamp);}catch(e){}"
            "var els=fresh?[].slice.call(document.querySelectorAll('.jc')):[];"
            "var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;"
            "els.forEach(function(e){e.classList.add(still?'glowstill':'glow');});"
            "if(still&&els.length)setTimeout(function(){els.forEach(function(e){e.classList.remove('glowstill');});},30000);"
            "function go(){var t=null;focus.split(',').some(function(id){t=id?document.getElementById(id):null;return t;});"
            "if(t){t.scrollIntoView({block:'start'});if(els.length){var inside=els.filter(function(e){return t.contains(e);})[0];"
            "if(inside)inside.scrollIntoView({block:'center'});}}"
            "else if(els.length){els[0].scrollIntoView({block:'center'});}}"
            "if(document.readyState==='complete')go();else window.addEventListener('load',go);"
            "})();</script>")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("-o", "--output")
    ap.add_argument("--only", choices=PIECES, default="all", help="draw just one piece")
    ap.add_argument("--draft", help="a file of Claude's suggestions not kept yet (same format), drawn with a dashed outline")
    ap.add_argument("--whiteboard", action="store_true", help="print evidence-board elements (JSON) for a Claude Whiteboard")
    ap.add_argument("--json", action="store_true", help="print the parsed structure as JSON instead")
    ap.add_argument("--focus", help="open the page at this part of the board: a section id or frame, users, map, details, "
                                    "releases, envision, risks, metrics, build, journey, discussions, decisions, facts, progress")
    ap.add_argument("--no-glow", action="store_true", help="don't highlight what changed since the last render")
    ap.add_argument("--view", choices=["full", "orientation"], help="open the story map in this view (default: as saved under Experience)")
    a = ap.parse_args()
    global VIEW_OVERRIDE
    VIEW_OVERRIDE = a.view or ""
    src = Path(a.file)
    if not src.exists():
        sys.exit(f"File not found: {src}")
    doc = parse_file(src)
    if a.draft:
        if not Path(a.draft).exists():
            sys.exit(f"Draft not found: {a.draft}")
        doc = merge_draft(doc, parse_file(a.draft))
    if a.whiteboard:
        print(json.dumps(whiteboard_elements(doc), indent=1, ensure_ascii=False, default=list))
        return
    if a.json:
        out = dict(doc)
        out.pop("raw", None)
        print(json.dumps(out, indent=2, ensure_ascii=False, default=list))
        return
    name = src.name[:-3] if src.name.endswith(".md") else src.stem
    suffix = "" if a.only == "all" else "." + a.only
    stem = name[:-len(".storymap")] if name.endswith(".storymap") and suffix else name
    out = Path(a.output) if a.output else src.with_name(stem + suffix + ".html")
    page = render_html(doc, src.name, src.parent.resolve(), a.only)
    focus = FOCUS_ALIASES.get((a.focus or "").lower(), a.focus or "")
    n_changed = 0
    if not a.no_glow:
        page, n_changed = mark_changes(page, out.with_name(out.name + ".seen.json"))
    import datetime
    stamp = datetime.datetime.now().isoformat(timespec="seconds")
    page = page.replace("</style>", GLOW_CSS + "</style>", 1).replace("</body>", glow_js(stamp, focus) + "</body>", 1)
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out}" + (f" · {n_changed} change(s) highlighted" if n_changed else "") + (f" · opens at #{focus}" if focus else ""))


if __name__ == "__main__":
    main()
