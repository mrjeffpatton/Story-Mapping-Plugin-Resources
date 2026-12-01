#!/usr/bin/env python3
"""Rough example pictures of the evidence board, for "Show me examples first" in the opening (core principles §5).

Writes into shared/images/:
  example-board-whole.png       the whole board, big and rough, every section labeled
  example-board-whiteboard.png  the same board on a Claude Whiteboard
  example-board-webpage.png     the same board as a web page (a real screenshot of the HTML view, softened)
  example-board-miro.png        the same board in Miro (FigJam and Mural look much the same)

They're rough on purpose: shapes and labels, not words to read. No map shock.
The web page picture needs a headless Chrome (playwright); without it, a drawn version is used.

Usage: python3 make_examples.py [path/to/shared/images]
Then run make_inline_images.py to refresh the inline copies.
"""
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "images")

INK = (40, 40, 40)
GREY = (150, 146, 138)
LINE = (200, 196, 186)
PAPER = (250, 248, 243)
ORANGE, BLUE, YELLOW = (240, 150, 60), (60, 120, 200), (230, 190, 40)
GREEN, RED, PURPLE = (60, 150, 80), (205, 75, 70), (126, 87, 194)


def font(size, bold=True):
    for path in ("/usr/share/fonts/opentype/inter/Inter-Bold.otf" if bold else "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def light(c, k=0.82):
    return tuple(int(v + (255 - v) * k) for v in c)


def squiggles(d, x, y, w, h, rng, color=LINE, gap=12):
    """Grey lines standing in for words: you see that there's text, not what it says."""
    yy = y
    while yy + 4 < y + h:
        ww = rng.randint(int(w * 0.45), int(w * 0.95))
        d.rounded_rectangle([x, yy, x + ww, yy + 4], 2, fill=color)
        yy += gap


def card(d, x, y, w, h, edge, rng, text=True, sticky=False):
    if sticky:
        d.rectangle([x + 3, y + 4, x + w + 3, y + h + 4], fill=(225, 220, 205))
        d.rectangle([x, y, x + w, y + h], fill=light(edge, 0.55))
    else:
        d.rectangle([x, y, x + w, y + h], fill=light(edge), outline=light(edge, 0.4))
        d.rectangle([x, y, x + 4, y + h], fill=edge)
    if text and h > 14:
        squiggles(d, x + 8, y + 7, w - 14, min(h - 10, 20), rng, light(edge, 0.25) if not sticky else (150, 135, 70), gap=9)


def label(d, x, y, text, size=22, color=INK):
    d.text((x, y), text, font=font(size), fill=color)


def stick(d, cx, cy, s, color=INK):
    d.ellipse([cx - s, cy - s * 2.2, cx + s, cy - s * 0.2], outline=color, width=3)
    d.line([cx, cy - s * 0.2, cx, cy + s * 1.6], fill=color, width=3)
    d.line([cx - s * 1.1, cy + s * 0.4, cx + s * 1.1, cy + s * 0.4], fill=color, width=3)
    d.line([cx, cy + s * 1.6, cx - s * 0.9, cy + s * 3], fill=color, width=3)
    d.line([cx, cy + s * 1.6, cx + s * 0.9, cy + s * 3], fill=color, width=3)


def board(d, ox, oy, scale, rng, sticky=False, labels=True, lsize=26):
    """The evidence board's layout, top to bottom. Returns the bottom y."""
    S = lambda v: int(v * scale)
    L = lambda x, y, t: label(d, ox + S(x), oy + S(y), t, max(11, S(lsize))) if labels else None
    # where we are
    L(0, 0, "Where we are")
    y = 52
    d.line([ox + S(30), oy + S(y + 14), ox + S(30 + 7 * 105), oy + S(y + 14)], fill=(156, 201, 167), width=max(2, S(5)))
    for i in range(8):
        fill = (47, 138, 74) if i < 3 else (207, 233, 212) if i < 6 else (255, 255, 255)
        cx = ox + S(30 + i * 105)
        d.ellipse([cx - S(14), oy + S(y), cx + S(14), oy + S(y + 28)], fill=fill, outline=(47, 138, 74), width=max(2, S(3)))
    # the letter legend
    L(850, 0, "What the letters mean")
    d.rectangle([ox + S(850), oy + S(40), ox + S(1160), oy + S(120)], fill=(255, 255, 255), outline=LINE)
    squiggles(d, ox + S(862), oy + S(50), S(280), S(64), rng, gap=max(6, S(12)))
    # the big story: canvas, hypothesis, discussions
    L(0, 140, "The big story")
    cx0, cy0, cw, ch = 0, 180, 110, 90
    zones = [(RED, 0, 0, 1, 2), (RED, 1, 0, 1, 1), (RED, 1, 1, 1, 1), (RED, 0, 2, 2, 1), (BLUE, 2, 0, 1, 2), (BLUE, 2, 2, 1, 1),
             (GREEN, 3, 0, 1, 1), (GREEN, 3, 1, 1, 1), (GREEN, 4, 0, 1, 2), (GREEN, 3, 2, 2, 1)]
    for col, c, r, w, h in zones:
        x, yy = ox + S(cx0 + c * cw), oy + S(cy0 + r * ch)
        d.rectangle([x, yy, x + S(cw * w), yy + S(ch * h)], fill=(245, 245, 245), outline=col, width=max(1, S(2)))
        squiggles(d, x + S(8), yy + S(10), S(cw * w - 18), S(min(40, ch * h - 20)), rng, gap=max(6, S(11)))
    hx = 600
    L(hx, 180, "Hypothesis")
    for i, col in enumerate((light(RED, 0.8), light(BLUE, 0.8), light(GREEN, 0.8), light(GREEN, 0.8))):
        d.rectangle([ox + S(hx), oy + S(220 + i * 48), ox + S(hx + 260), oy + S(268 + i * 48)], fill=col)
        squiggles(d, ox + S(hx + 10), oy + S(234 + i * 48), S(230), S(16), rng, (180, 176, 166), gap=max(6, S(11)))
    L(900, 180, "Discussions")
    d.rectangle([ox + S(900), oy + S(220), ox + S(1160), oy + S(450)], fill=light(PURPLE, 0.9), outline=light(PURPLE, 0.5))
    for i in range(4):
        card(d, ox + S(912), oy + S(232 + i * 52), S(236), S(42), PURPLE, rng, sticky=sticky)
    # users
    L(0, 480, "Users")
    for i in range(4):
        x = 40 + i * 190
        d.rectangle([ox + S(x), oy + S(520), ox + S(x + 160), oy + S(640)], fill=(255, 255, 255) if not sticky else light(YELLOW, 0.55),
                    outline=LINE)
        stick(d, ox + S(x + 40), oy + S(578), S(12))
        squiggles(d, ox + S(x + 72), oy + S(540), S(80), S(80), rng, gap=max(6, S(12)))
    L(820, 480, "Today's journey")
    for i in range(5):
        card(d, ox + S(820 + i * 68), oy + S(530), S(62), S(46), BLUE, rng, False, sticky)
        card(d, ox + S(820 + i * 68), oy + S(582), S(62), S(46), RED if i % 2 else GREEN, rng, False, sticky)
    # the story map, with release lanes
    L(0, 670, "Story map + release lanes")
    mx, my, w, h, gap = 40, 712, 86, 44, 6
    for a in range(4):
        card(d, ox + S(mx + a * 3 * (w + gap)), oy + S(my), S(w), S(h), ORANGE, rng, True, sticky)
    for s_ in range(12):
        card(d, ox + S(mx + s_ * (w + gap)), oy + S(my + h + gap), S(w), S(h), BLUE, rng, True, sticky)
    lanes = [("R1", 2), ("R2", 2), ("R3", 1)]
    ly = my + 2 * (h + gap) + 8
    for name, rows in lanes:
        d.line([ox + S(mx - 30), oy + S(ly), ox + S(mx + 12 * (w + gap)), oy + S(ly)], fill=GREY, width=max(1, S(2)))
        label(d, ox + S(mx - 36), oy + S(ly + 6), name, max(10, S(18)), GREY)
        for r in range(rows):
            for s_ in range(12):
                if rng.random() < 0.7:
                    card(d, ox + S(mx + s_ * (w + gap)), oy + S(ly + 10 + r * (h + gap)), S(w), S(h),
                         YELLOW if rng.random() < 0.7 else GREEN, rng, True, sticky)
        ly += 10 + rows * (h + gap) + 6
    # envision, risks, metrics
    y2 = ly + 30
    for i, (t, col) in enumerate((("Envision", BLUE), ("Risks & tests", RED), ("Metrics", ORANGE))):
        x = i * 395
        L(x, y2, t)
        d.rectangle([ox + S(x), oy + S(y2 + 40), ox + S(x + 370), oy + S(y2 + 200)], fill=(255, 255, 255), outline=LINE)
        for k in range(3):
            card(d, ox + S(x + 14 + k * 118), oy + S(y2 + 56), S(106), S(128), col, rng, True, sticky)
    # facts & assumptions, decisions
    y3 = y2 + 230
    for i, (t, col) in enumerate((("Facts & assumptions", YELLOW), ("Decisions", BLUE))):
        x = i * 595
        L(x, y3, t)
        d.rectangle([ox + S(x), oy + S(y3 + 40), ox + S(x + 565), oy + S(y3 + 170)], fill=(255, 255, 255), outline=LINE)
        d.rectangle([ox + S(x), oy + S(y3 + 40), ox + S(x + 5), oy + S(y3 + 170)], fill=col)
        squiggles(d, ox + S(x + 18), oy + S(y3 + 56), S(530), S(100), rng, gap=max(6, S(16)))
    return oy + S(y3 + 170)


def whole():
    rng = random.Random(7)
    im = Image.new("RGB", (1260, 1700), PAPER)
    d = ImageDraw.Draw(im)
    label(d, 40, 26, "Your idea — evidence board", 38)
    board(d, 50, 100, 1.0, rng, lsize=30)
    return im


def whiteboard():
    rng = random.Random(7)
    im = Image.new("RGB", (1260, 1420), (247, 246, 242))
    d = ImageDraw.Draw(im)
    for x in range(0, 1260, 24):
        for y in range(0, 1420, 24):
            d.point((x, y), fill=(205, 202, 194))
    d.rounded_rectangle([20, 18, 380, 66], 22, fill=(255, 255, 255), outline=LINE)
    label(d, 40, 28, "Claude Whiteboard", 24)
    board(d, 150, 100, 0.8, rng, lsize=28)
    # a floating toolbar and a few people's cursors: it's shared and you can move things
    d.rounded_rectangle([380, 1342, 880, 1402], 30, fill=(255, 255, 255), outline=LINE)
    for i in range(8):
        d.rounded_rectangle([406 + i * 58, 1354, 442 + i * 58, 1390], 9, fill=(236, 234, 228))
    for (x, y, col) in ((1040, 520, (220, 90, 60)), (300, 860, (60, 120, 200))):
        d.polygon([(x, y), (x, y + 30), (x + 9, y + 22), (x + 20, y + 22)], fill=col)
    return im


def miro():
    rng = random.Random(7)
    im = Image.new("RGB", (1260, 1420), (241, 241, 241))
    d = ImageDraw.Draw(im)
    for x in range(0, 1260, 30):
        for y in range(0, 1420, 30):
            d.point((x, y), fill=(210, 210, 210))
    # generic board-app chrome: a name chip top left, a tool rail on the left
    d.rounded_rectangle([16, 14, 420, 62], 8, fill=(255, 255, 255), outline=(220, 220, 220))
    label(d, 32, 24, "Miro · your idea", 24)
    d.rounded_rectangle([16, 200, 72, 760], 10, fill=(255, 255, 255), outline=(220, 220, 220))
    for i in range(9):
        d.rounded_rectangle([28, 216 + i * 60, 60, 248 + i * 60], 7, fill=(232, 232, 232))
    board(d, 150, 100, 0.8, rng, sticky=True, lsize=28)
    return im


def webpage():
    html = None
    try:
        tmp = tempfile.mkdtemp()
        example = os.path.join(HERE, "..", "examples", "clinic-booking.storymap.md")
        html = os.path.join(tmp, "board.html")
        subprocess.run([sys.executable, os.path.join(HERE, "render_map.py"), example, "-o", html], check=True, capture_output=True)
        shot = os.path.join(tmp, "board.png")
        code = f"""
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        kw = {{"executable_path": "/usr/bin/google-chrome"}} if __import__("os").path.exists("/usr/bin/google-chrome") else {{}}
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={{"width": 1400, "height": 1500}})
        await pg.goto("file://{html}")
        await pg.evaluate("document.querySelector('#cbar') && document.querySelector('#cbar').remove()")
        await pg.screenshot(path="{shot}")
        await b.close()
asyncio.run(main())
"""
        subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, timeout=120)
        page = Image.open(shot).convert("RGB")
    except Exception as e:  # no browser: a drawn stand-in
        print("web page screenshot unavailable, drawing it instead:", e)
        page = Image.new("RGB", (1400, 1500), PAPER)
        board(ImageDraw.Draw(page), 60, 40, 1.0, random.Random(7))
    page = page.resize((1180, int(page.height * 1180 / page.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6))
    im = Image.new("RGB", (1260, 1180), (232, 230, 225))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 20, 1230, 1170], 14, fill=(255, 255, 255), outline=(200, 196, 186))
    d.rectangle([30, 20, 1230, 76], fill=(238, 236, 231))
    for i, col in enumerate(((236, 106, 94), (245, 191, 79), (98, 197, 84))):
        d.ellipse([52 + i * 26, 40, 68 + i * 26, 56], fill=col)
    d.rounded_rectangle([150, 32, 900, 64], 14, fill=(255, 255, 255))
    label(d, 168, 37, "your-idea.storymap.html", 18, GREY)
    im.paste(page.crop((0, 0, 1180, 1090)), (40, 78))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, make in (("whole", whole), ("whiteboard", whiteboard), ("webpage", webpage), ("miro", miro)):
        path = os.path.join(OUT, f"example-board-{name}.png")
        make().save(path)
        print("wrote", path)


if __name__ == "__main__":
    main()
