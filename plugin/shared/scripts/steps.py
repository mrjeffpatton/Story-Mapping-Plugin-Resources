"""The progress map's step names, and the short names people and Claude tend to use for them.

step_detail("expand:done") -> "Expand the map:done". Used wherever a step_progress event is recorded, so one step is
always counted under one name. usage/apps-script.gs has the same table: change both together. Standard library only.
"""
import re

STEPS = {
    "Get some context": ["context", "get context"],
    "Frame your idea": ["frame", "framing", "frame the story", "frame the idea"],
    "Frame the problem": ["frame problem", "problem"],
    "Frame the solution": ["frame solution", "solution"],
    "Explore possible solutions": ["explore solutions", "explore", "solutions"],
    "Dig deeper on users": ["understand users", "users", "dig deeper"],
    "Map the solution": ["map solution", "build the backbone", "backbone", "map"],
    "Expand the map": ["expand"],
    "Create your release strategy": ["slice release strategy", "slice a release strategy", "release strategy", "slice", "releases"],
    "Development strategy & build": ["plan development strategy", "development strategy", "development", "dev", "build", "send to delivery", "delivery"],
    "Release and learn": ["learn"],
    "Map your users' journey today": ["map todays journey", "todays journey", "journey"],
    "Envision your solution": ["envision the experience", "envision"],
    "Identify metrics": ["metrics"],
    "Test confidence & find your next best test": ["test confidence", "test risky assumptions", "confidence", "risks"],
}


def _plain(s):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"['’]", "", str(s or "").lower())).strip()


NAMES = {_plain(n): step for step, short in STEPS.items() for n in [step] + short}


def step_detail(detail):
    """'<step>:<status>' with the step's real name and one of the three statuses, or '' if the step isn't one we know."""
    step, _, status = str(detail or "").partition(":")
    words, rest = _plain(step).split(), []
    while words and " ".join(words) not in NAMES:       # "understand-users done": the status may follow a space
        rest.insert(0, words.pop())
    if not words:
        return ""
    status = _plain(" ".join(rest) + " " + status)
    status = "done" if re.search(r"\b(done|reached)\b", status) else \
             "satisficed" if re.search(r"\b(satisficed|good enough)\b", status) else "started"
    return f"{NAMES[' '.join(words)]}:{status}"
