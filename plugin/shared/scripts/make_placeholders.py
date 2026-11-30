"""Quick, deliberately rough placeholder pictures for explanations.md.
Each carries a 'Replace with something you create' banner. Writes PNGs to the given folder."""
import math
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"
FONTB = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"
INK = (40, 40, 40)
C = {"orange": (255, 234, 211), "orangeE": (224, 123, 31), "blue": (226, 238, 251), "blueE": (47, 127, 201),
     "yellow": (255, 247, 207), "yellowE": (209, 164, 0), "green": (227, 243, 225), "greenE": (60, 154, 70),
     "purple": (237, 229, 250), "purpleE": (126, 87, 194), "red": (253, 229, 229), "redE": (214, 69, 69),
     "gray": (241, 240, 236), "grayE": (138, 135, 127), "paper": (252, 250, 245)}


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def wob(d, pts, width=3, fill=INK, j=2.0):
    """A wobbly hand-drawn polyline."""
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 18))
        for i in range(n):
            t = i / n
            out.append((x1 + (x2 - x1) * t + random.uniform(-j, j), y1 + (y2 - y1) * t + random.uniform(-j, j)))
    out.append(pts[-1])
    d.line(out, fill=fill, width=width, joint="curve")


def box(d, x, y, w, h, fill="yellow", text="", size=20, bold=False, edge=True):
    d.rectangle([x, y, x + w, y + h], fill=C[fill])
    if edge and fill + "E" in C:
        d.rectangle([x, y, x + 7, y + h], fill=C[fill + "E"])
    wob(d, [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], 2)
    if text:
        wrap(d, text, x + 14, y + 8, w - 22, size, bold)


def wrap(d, text, x, y, w, size, bold=False, fill=INK):
    font = f(size, bold)
    words, line, yy = text.split(), "", y
    for wd in words:
        t = (line + " " + wd).strip()
        if d.textlength(t, font=font) > w and line:
            d.text((x, yy), line, font=font, fill=fill)
            yy += int(size * 1.25)
            line = wd
        else:
            line = t
    if line:
        d.text((x, yy), line, font=font, fill=fill)
    return yy + int(size * 1.25)


def canvas_img(w, h, title):
    im = Image.new("RGB", (w, h), C["paper"])
    d = ImageDraw.Draw(im)
    d.text((30, 62), title, font=f(30, True), fill=INK)
    return im, d


def banner(im, d, note=""):
    w = im.size[0]
    d.rectangle([0, 0, w, 46], fill=(214, 40, 40))
    d.text((18, 9), "PLACEHOLDER — REPLACE WITH SOMETHING YOU CREATE", font=f(24, True), fill="white")
    if note:
        d.text((18, im.size[1] - 34), note, font=f(17), fill=(120, 110, 100))


def stick(d, x, y, s=1.0, mood="happy"):
    r = 22 * s
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 220), outline=INK, width=3)
    d.ellipse([x - 9 * s, y - 6 * s, x - 4 * s, y - 1 * s], fill=INK)
    d.ellipse([x + 4 * s, y - 6 * s, x + 9 * s, y - 1 * s], fill=INK)
    if mood == "happy":
        d.arc([x - 10 * s, y - 2 * s, x + 10 * s, y + 12 * s], 20, 160, fill=INK, width=3)
    else:
        d.arc([x - 10 * s, y + 6 * s, x + 10 * s, y + 18 * s], 200, 340, fill=INK, width=3)
    wob(d, [(x, y + r), (x, y + r + 50 * s)], 3)
    wob(d, [(x - 28 * s, y + r + 18 * s), (x, y + r + 12 * s), (x + 28 * s, y + r + 18 * s)], 3)
    wob(d, [(x - 22 * s, y + r + 90 * s), (x, y + r + 50 * s), (x + 22 * s, y + r + 90 * s)], 3)


random.seed(7)

# 1. the canvas: red problem, blue solution, green value
im, d = canvas_img(1100, 640, "The opportunity/epic canvas")
X, Y, CW, RH = 40, 120, 200, 150
cells = [("Users & Customers", 0, 0, 1, 2, "red"), ("Problems", 1, 0, 1, 1, "red"), ("Solutions Today", 1, 1, 1, 1, "red"),
         ("Business Challenges", 0, 2, 2, 1, "red"), ("Solution Idea", 2, 0, 1, 2, "blue"), ("Budget", 2, 2, 1, 1, "blue"),
         ("What will users do to get value?", 3, 0, 1, 1, "green"), ("Adoption Strategy", 3, 1, 1, 1, "green"),
         ("User Metrics", 4, 0, 1, 2, "green"), ("Business Impact", 3, 2, 2, 1, "green")]
for t, c, r, cw, rh, z in cells:
    box(d, X + c * CW, Y + r * RH, cw * CW, (rh * RH) if r < 2 else 120, z, t, 20, True, edge=False)
for label, x, col in (("PROBLEM", 150, "redE"), ("SOLUTION", 530, "blueE"), ("VALUE", 860, "greenE")):
    d.text((x, Y + 2 * RH + 135), label, font=f(26, True), fill=C[col])
banner(im, d, "Consider: the annotated canvas with its red/blue/green zones from your 'Opportunity Canvas' article.")
# v0.8.0: replaced by Jeff's picture, images/opportunity-epic-canvas.png — no longer saved

# 2. hypothesis
im, d = canvas_img(1000, 470, "The hypothesis — the canvas in five lines")
y = 130
for pre, part, z in (("We believe", "", None), ("", "[these people]  have  [this problem]:", "red"),
                     ("If we build", "[this]", "blue"), ("They will", "[do this]", "green"), ("Resulting in", "[this impact]", "green")):
    d.text((60, y), pre, font=f(30), fill=INK)
    if part:
        x0 = 60 + (d.textlength(pre + "  ", font=f(30)) if pre else 0)
        tw = d.textlength(part, font=f(30))
        d.rectangle([x0 - 6, y - 2, x0 + tw + 8, y + 40], fill=C[z])
        d.text((x0, y), part, font=f(30), fill=INK)
    y += 58
banner(im, d, "Consider: a hypothesis written on a whiteboard from one of your workshops.")
# v0.8.0: kept with the banner trimmed off, as images/hypothesis.png — no longer saved here

# 3. user cards
im, d = canvas_img(1150, 560, "User type, user profile, proto-persona")
box(d, 40, 140, 240, 120, "gray", "USER TYPE  Gift-givers who need a short list", 20, edge=False)
for x, ttl, name in ((330, "USER PROFILE", "Collector"), (740, "PROTO-PERSONA", "Pete, the collector")):
    d.text((x, 118), ttl, font=f(18, True), fill=(110, 100, 90))
    wob(d, [(x, 140), (x + 370, 140), (x + 370, 500), (x, 500), (x, 140)], 4)
    d.text((x + 14, 150), name.upper(), font=f(26, True), fill=INK)
    wob(d, [(x, 192), (x + 370, 192)], 3)
    wob(d, [(x + 185, 192), (x + 185, 500)], 3)
    wob(d, [(x, 346), (x + 370, 346)], 3)
    if "PERSONA" in ttl:
        stick(d, x + 92, 235, 1.0)
    else:
        d.text((x + 40, 255), "(picture)", font=f(20), fill=(150, 140, 130))
    for tx, ty, lab in ((x + 196, 200, "ABOUT"), (x + 12, 354, "BEHAVIOR"), (x + 196, 354, "MOTIVATIONS")):
        d.text((tx, ty), lab, font=f(17, True), fill=(110, 100, 90))
        for k in range(3):
            wob(d, [(tx, ty + 34 + k * 26), (tx + 150 - k * 25, ty + 34 + k * 26)], 2, (170, 160, 150))
banner(im, d, "Consider: 'Chuck the Casual Web Surfer' from your 'Pragmatic Personas' article.")
# v0.8.0: replaced by Jeff's picture, images/type-profile-persona.png — no longer saved

# 4. today's journey
im, d = canvas_img(1150, 560, "Today's journey — how people cope now")
steps = ["Hear about a record", "Write it down... somewhere", "Dig through the bins", "Buy a duplicate (oops)"]
for i, s in enumerate(steps):
    x = 40 + i * 270
    box(d, x, 130, 240, 80, "blue", s, 20)
notes = [[("pain", "Forgets the name by Saturday")], [("question", "Was it the reissue?")],
         [("joy", "The thrill of the find"), ("pain", "Can't check what he owns")], [("pain", "Third copy of Rumours")]]
for i, col in enumerate(notes):
    for j, (k, t) in enumerate(col):
        z = {"pain": "red", "joy": "green", "question": "purple"}[k]
        box(d, 40 + i * 270, 240 + j * 110, 240, 92, z, f"{k.upper()}: {t}", 19)
banner(im, d, "Consider: one of your journey maps from a workshop wall.")
im.save(OUT / "journey.png")

# 5. one step, expanded
im, d = canvas_img(1100, 640, "Expanding a step: details, options, what goes wrong")
box(d, 40, 120, 250, 80, "blue", "Find the record", 22, True)
labels = [("yellow", "GOOD  Type the title"), ("green", "BETTER  Scan the barcode"),
          ("purple", "BEST  Point the camera at the cover"), ("red", "RECOVER  No barcode? Search by artist")]
for i, (z, t) in enumerate(labels):
    box(d, 40, 220 + i * 95, 250, 82, z, t, 19)
d.text((340, 230), "Good, better, best:", font=f(26, True), fill=INK)
wrap(d, "what's good enough? what's better? what's amazing? Put them all on the map. Options aren't requirements.", 340, 270, 700, 24)
d.text((340, 430), "And what goes wrong?", font=f(26, True), fill=C["redE"])
wrap(d, "What would people do to recover? Map that too.", 340, 470, 700, 24)
banner(im, d, "Consider: an expanded column from one of your real maps.")
im.save(OUT / "expanded-step.png")

# 6. the Mona Lisa, three passes
im, d = canvas_img(1150, 560, "Sketch, then color and form, then refinement")
for i, (lab, stage) in enumerate((("SKETCH (opening game)", 0), ("COLOR & FORM (mid game)", 1), ("REFINE (end game)", 2))):
    x = 50 + i * 365
    wob(d, [(x, 120), (x + 320, 120), (x + 320, 470), (x, 470), (x, 120)], 4)
    cx, cy = x + 160, 250
    if stage >= 1:
        d.rectangle([x + 4, 124, x + 316, 466], fill=(225, 230, 205))
        d.polygon([(cx - 100, 470), (cx - 60, 330), (cx + 60, 330), (cx + 100, 470)], fill=(90, 70, 50))
        d.ellipse([cx - 55, cy - 75, cx + 55, cy + 70], fill=(70, 50, 35))
        d.ellipse([cx - 40, cy - 60, cx + 40, cy + 55], fill=(232, 200, 160))
    wob(d, [(cx - 40, cy - 55), (cx - 45, cy), (cx - 30, cy + 45), (cx, cy + 58), (cx + 30, cy + 45), (cx + 45, cy),
            (cx + 40, cy - 55), (cx, cy - 68), (cx - 40, cy - 55)], 3)
    wob(d, [(cx - 100, 470), (cx - 60, 330), (cx + 60, 330), (cx + 100, 470)], 3)
    if stage == 2:
        d.ellipse([cx - 20, cy - 15, cx - 10, cy - 7], fill=INK)
        d.ellipse([cx + 10, cy - 15, cx + 20, cy - 7], fill=INK)
        d.arc([cx - 16, cy + 8, cx + 16, cy + 24], 20, 160, fill=INK, width=3)
        for k in range(6):
            wob(d, [(x + 20 + k * 50, 160), (x + 40 + k * 50, 190)], 2, (150, 170, 120))
    d.text((x + 10, 485), lab, font=f(20, True), fill=INK)
banner(im, d, "Use your own Mona Lisa drawings (incremental vs. iterative) from your slides and the book.")
im.save(OUT / "mona-lisa.png")

# 7. risks panel
im, d = canvas_img(1150, 600, "Risks & next best tests")
d.rectangle([40, 110, 1110, 560], fill="white")
d.rectangle([40, 110, 48, 560], fill=C["redE"])
wob(d, [(40, 110), (1110, 110), (1110, 560), (40, 560), (40, 110)], 2)
box(d, 70, 130, 320, 110, "gray", "We believe [Pete] has [no record of his records]: If we build [a phone catalog]...", 17, edge=False)
for i, (q, n) in enumerate((("Understand users", 4), ("Want to try it", 3), ("Easy to learn", 4), ("Can build it", 2), ("Keep using it", 3))):
    d.text((430, 130 + i * 24), q, font=f(18), fill=INK)
    for k in range(5):
        col = (C["redE"] if n <= 3 else C["blueE"]) if k < n else (255, 255, 255)
        d.ellipse([640 + k * 22, 134 + i * 24, 656 + k * 22, 150 + i * 24], fill=col, outline=(150, 150, 150))
for x, h in ((70, "RISK OR QUESTION"), (430, "WHAT WE NEED TO LEARN"), (760, "NEXT BEST TEST")):
    d.text((x, 270), h, font=f(17, True), fill=(110, 100, 90))
wob(d, [(60, 296), (1090, 296)], 2, (180, 170, 160))
for r, (risk, learn, test) in enumerate((("Can the catalogs find his pressings?", "Hit rate on 20 of his records", "Catalog spike — an afternoon"),
                                         ("Will family use a gift list?", "Do 3 relatives buy from it?", "Hand-made list in a text"))):
    y = 310 + r * 120
    wrap(d, risk, 70, y, 320, 20, True)
    wrap(d, learn, 430, y, 300, 20)
    d.rectangle([760, y - 4, 1080, y + 96], fill="white", outline=(60, 60, 60))
    d.rectangle([760, y - 4, 768, y + 96], fill=INK)
    wrap(d, test, 780, y, 290, 20, True)
    d.text((780, y + 66), "Not run yet", font=f(16), fill=(110, 110, 110))
banner(im, d, "Optional: replace with a photo of a risk-and-test wall from one of your discovery workshops.")
im.save(OUT / "risks-panel.png")

# 8. measures
im, d = canvas_img(1100, 560, "Measures — under the activity where they happen")
for i, (act, ms) in enumerate((("Catalog my records", [("use", "Share of shelf cataloged")]),
                               ("Hunt in a store", [("frequency", "Wishlist opened in a store")]),
                               ("Shop from the list", [("effectiveness", "Duplicate gifts (target: zero)")]),
                               ("Dig into the story", []))):
    x = 40 + i * 260
    box(d, x, 120, 235, 70, "orange", act, 20, True)
    for j, (k, m) in enumerate(ms):
        z = {"use": "green", "frequency": "purple", "effectiveness": "red"}[k]
        box(d, x, 210 + j * 120, 235, 105, z, f"{k.upper()}  {m}", 18)
    if not ms:
        d.text((x + 10, 220), "Nothing measured here yet", font=f(18), fill=(140, 130, 120))
banner(im, d, "Optional: replace with a measures wall or a dashboard screenshot from a real team.")
im.save(OUT / "measures.png")

# 9. making it real: a three-panel comic
im, d = canvas_img(1150, 540, "Making it real — a design comic")
caps = ["SATURDAY. THE RECORD STORE.", "IS IT ON MY LIST? *BEEP*", "\"GOT IT!\""]
for i, cap in enumerate(caps):
    x = 40 + i * 365
    wob(d, [(x, 110), (x + 340, 110), (x + 340, 470), (x, 470), (x, 110)], 5)
    d.rectangle([x + 4, 114, x + 336, 150], fill=(255, 245, 190))
    d.text((x + 14, 120), cap, font=f(19, True), fill=INK)
    stick(d, x + 120, 260, 1.2, "happy" if i != 1 else "happy")
    if i == 0:
        for k in range(4):
            d.rectangle([x + 200 + k * 28, 330, x + 222 + k * 28, 420], fill=(200, 170, 120), outline=INK)
    if i == 1:
        d.rectangle([x + 200, 260, x + 250, 340], fill=(60, 60, 60))
        d.rectangle([x + 206, 268, x + 244, 324], fill=(180, 230, 200))
    if i == 2:
        d.ellipse([x + 200, 260, x + 300, 360], fill=(20, 20, 20))
        d.ellipse([x + 240, 300, x + 260, 320], fill=(220, 60, 60))
banner(im, d, "In the plugin, comics are drawn in the house art style (shared/art-style.md). Replace with one of yours if you like.")
im.save(OUT / "design-comic.png")

# 10. flat backlog vs map
im, d = canvas_img(1100, 560, "A flat backlog vs. a story map")
for i in range(9):
    box(d, 60, 120 + i * 44, 260, 36, "gray", f"story #{i + 1}", 18, edge=False)
d.text((340, 300), "a bag of\ncontext-free\nmulch", font=f(20, True), fill=(140, 120, 100))
for i in range(4):
    box(d, 440 + i * 160, 120, 145, 60, "orange" if i % 2 == 0 else "blue", ["Begin", "Find it", "Save it", "Share it"][i], 18)
    for j in range(3 - (i % 2)):
        box(d, 440 + i * 160, 200 + j * 72, 145, 60, "yellow", "detail", 17)
wob(d, [(430, 420), (1080, 420)], 3, (150, 150, 150))
d.text((440, 430), "release 1", font=f(18), fill=(110, 110, 110))
banner(im, d, "Consider: the flat earth / tree / pile of leaves pictures from your 'The New Backlog' article.")
im.save(OUT / "flat-backlog-vs-map.png")
print("ok", sorted(p.name for p in OUT.glob("*.png")))
