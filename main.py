#!/usr/bin/env python3
"""THE DAYWATCH — Thursday 26 November 2026, told by the clock.
Renders a 1024x1024 news poster to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
Deterministic: same bytes on every run. Every story carries the daypart
and UTC hour at which it happened or was first reported; a 24-hour
ribbon under the masthead plots the numbered stories on one clock."""
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_pillow():
    vdir = os.path.join(HERE, "vendor")
    for name in sorted(os.listdir(vdir)):
        if name.endswith(".whl"):
            dest = os.path.join(tempfile.mkdtemp(prefix="pil-"), "x")
            with zipfile.ZipFile(os.path.join(vdir, name)) as zf:
                zf.extractall(dest)
            sys.path.insert(0, dest)
            return
    raise RuntimeError("vendored Pillow wheel not found")


_load_pillow()
sys.path.insert(0, HERE)

from PIL import Image, ImageDraw, ImageFont
from slate import HEROES, MIDS, ALSO, REGION_COUNTS, RAIL, DATE_CHECK, PINS

W = 1024
MARGIN = 22
CW = W - 2 * MARGIN  # 980

PAPER = (243, 236, 220)
INK = (16, 24, 46)
NAVY = (20, 33, 61)
AMBER = (232, 163, 61)
AMBER_D = (176, 116, 20)
CRIMSON = (179, 58, 43)
TEAL = (10, 118, 110)
GREY = (96, 100, 108)
LIGHT = (224, 216, 198)
WHITE = (255, 255, 255)
GREEN = (30, 110, 60)

BASE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(BASE, "fonts")
ART = {"kyiv": "art/hero-kyiv.webp", "storm": "art/hero-storm.webp", "summit": "art/hero-summit.webp"}
MID_ART = {n: f"art/mid-{n:02d}.webp" for n in range(4, 16)}
MID_FOCAL = {7: (0.32, 0.45)}  # story 7 plate: keep flags+crowd, avoid booth signage text

_cache = {}
def F(name, size):
    key = (name, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FD, name), size,
                                         layout_engine=ImageFont.Layout.BASIC)
    return _cache[key]

def arch(size, w=800):
    return F({700: "Archivo-700.ttf", 800: "Archivo-800.ttf", 900: "Archivo-900.ttf"}[w], size)
def inter(size, w=400):
    return F({400: "Inter-400.ttf", 500: "Inter-500.ttf", 600: "Inter-600.ttf", 700: "Inter-700.ttf"}[w], size)
def serifb(size): return F("NotoSerifDisplay-Bold.ttf", size)

def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]

def wrap(d, s, f, width):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(d, t, f) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

PART_COL = {"NIGHT": NAVY, "MORNING": AMBER_D, "AFTERNOON": TEAL, "EVENING": CRIMSON}
REGION_TICK = {"ASIA": (23, 64, 178), "EUROPE": GREEN, "MIDDLE EAST": (178, 84, 30),
               "AMERICAS": (110, 52, 160), "OCEANIA": TEAL, "AFRICA": AMBER_D, "GLOBAL": GREY}
CHIP_COL = {"CONFIRMED": GREEN, "REPORTED": (23, 64, 178), "OFFICIAL": (90, 60, 150), "CLAIM": CRIMSON}

def chip(d, x, y, label, color, size=11):
    f = arch(size, 800)
    wdt = tw(d, label, f) + 14
    d.rectangle([x, y, x + wdt, y + size + 5], fill=color)
    d.text((x + 7, y + 2), label, font=f, fill=WHITE)
    return wdt

def flag(img, x, y, code, w=24, h=16):
    f = Image.new("RGB", (w, h), PAPER)
    fd = ImageDraw.Draw(f)
    def H(stripes):
        yy = 0.0
        for i, (col, fr) in enumerate(stripes):
            y2 = h if i == len(stripes) - 1 else yy + fr * h
            fd.rectangle([0, int(yy), w, int(y2)], fill=col)
            yy = y2
    def disc(cx, cy, r, col):
        fd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    if code == "UA": H([((0, 87, 183), .5), ((255, 215, 0), .5)])
    elif code == "RU": H([((255, 255, 255), 1/3), ((0, 57, 166), 1/3), ((213, 0, 50), 1/3)])
    elif code == "LT": H([((253, 185, 19), 1/3), ((0, 106, 68), 1/3), ((198, 47, 44), 1/3)])
    elif code == "IT": pass
    elif code == "MM":
        H([((254, 203, 0), 1/3), ((52, 178, 51), 1/3), ((234, 40, 57), 1/3)])
        disc(w/2, h/2, 3, (255, 255, 255))
    elif code == "PS":
        H([((0, 0, 0), 1/3), ((255, 255, 255), 1/3), ((0, 122, 61), 1/3)])
        fd.polygon([(0, 0), (9, h / 2), (0, h)], fill=(206, 17, 38))
    elif code == "AU":
        fd.rectangle([0, 0, w, h], fill=(0, 43, 127))
        fd.rectangle([0, 0, 11, 8], fill=(1, 33, 105))
        fd.rectangle([4, 0, 6, 8], fill=(255, 255, 255)); fd.rectangle([0, 3, 11, 5], fill=(255, 255, 255))
        fd.rectangle([5, 0, 6, 8], fill=(200, 16, 46)); fd.rectangle([0, 3, 11, 4], fill=(200, 16, 46))
        for sx, sy in [(18, 4), (21, 9), (17, 13)]:
            disc(sx, sy, 1, (255, 255, 255))
    elif code == "US":
        for i in range(7):
            fd.rectangle([0, i * h / 7, w, (i + 1) * h / 7], fill=(179, 34, 52) if i % 2 == 0 else (255, 255, 255))
        fd.rectangle([0, 0, 11, h * 4 / 7], fill=(10, 49, 97))
    elif code == "EU":
        fd.rectangle([0, 0, w, h], fill=(0, 51, 153))
        for k in range(6):
            import math
            disc(w/2 + 6 * math.cos(k * 1.047), h/2 + 6 * math.sin(k * 1.047), 1, (255, 204, 0))
    else:
        fd.ellipse([4, 1, w - 4, h - 1], outline=(23, 64, 178), width=1)
        fd.ellipse([w/2 - 4, 1, w/2 + 4, h - 1], outline=(23, 64, 178), width=1)
        fd.line([4, h/2, w - 4, h/2], fill=(23, 64, 178))
    if code == "IT":
        fd.rectangle([0, 0, 8, h], fill=(0, 140, 69)); fd.rectangle([16, 0, w, h], fill=(205, 33, 58))
    img.paste(f, (x, y))
    ImageDraw.Draw(img).rectangle([x, y, x + w - 1, y + h - 1], outline=(130, 126, 116))

def cover(img, w, h, focal=(0.5, 0.45)):
    sw, sh = img.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    r = img.resize((nw, nh), Image.LANCZOS)
    fx, fy = focal
    x0 = min(max(int(fx * nw - w / 2), 0), nw - w)
    y0 = min(max(int(fy * nh - h / 2), 0), nh - h)
    return r.crop((x0, y0, x0 + w, y0 + h))

LAND = [
"                                                  ",
"    oooooooo           ooo ooooooooooooooooooo    ",
"  oooooooooooo       oooooooooooooooooooooooooo   ",
"  ooooooooooo         oooooooooooooooooooooooo    ",
"   ooooooooo           ooooo oooooooooooooooo     ",
"    ooooooo             ooo   oooooooooooooo      ",
"     ooooo              ooooo  ooooooooooo        ",
"      oooo             ooooooo   oooooooo         ",
"      ooo              oooooooo   ooooo           ",
"     oooo               oooooo     ooo  o  o      ",
"     ooooo               oooo      oo  oooo       ",
"      oooo               ooo            ooooo     ",
"      oooo               oo             oooo      ",
"       ooo                                        ",
"       oo                                         ",
"                                                  ",
"                                                  ",
"                                                  ",
]

def build():
    img = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(img)
    y = 10
    # ---- masthead: name left, giant date centre-left, black slab right
    d.text((MARGIN, y), "THE DAYWATCH", font=arch(21, 900), fill=CRIMSON)
    d.text((MARGIN + 218, y + 5), "ONE DAY · ONE CLOCK · EVERY STORY AT ITS HOUR", font=arch(12, 800), fill=GREY)
    y += 24
    d.text((MARGIN, y), "THURSDAY 26 NOVEMBER 2026", font=arch(44, 900), fill=INK)
    slab_x = W - MARGIN - 150
    d.rectangle([slab_x, y - 24, W - MARGIN, y + 47], fill=INK)
    d.text((slab_x + 14, y - 18), "DAY 330", font=arch(15, 900), fill=AMBER)
    d.text((slab_x + 14, y + 2), "OF 2026", font=arch(15, 900), fill=WHITE)
    d.text((slab_x + 14, y + 22), "36 STORIES", font=arch(15, 900), fill=WHITE)
    y += 48
    d.text((MARGIN, y), REGION_COUNTS, font=arch(14, 900), fill=INK)
    y += 18
    # ---- THE CLOCK RIBBON: 24 hours, four dayparts, numbered story dots
    rib_y = y
    seg_w = CW / 4.0
    parts = [("NIGHT 00–06", NAVY), ("MORNING 06–12", AMBER_D), ("AFTERNOON 12–18", TEAL), ("EVENING 18–24", CRIMSON)]
    for i, (label, col) in enumerate(parts):
        x0 = MARGIN + i * seg_w
        d.rectangle([x0, rib_y, x0 + seg_w - 2, rib_y + 15], fill=col)
        d.text((x0 + 8, rib_y + 2), label, font=arch(11, 900), fill=WHITE)
    bar_y = rib_y + 18
    d.rectangle([MARGIN, bar_y, W - MARGIN, bar_y + 15], fill=(232, 226, 208))
    for hr in range(25):
        hx = MARGIN + hr * CW / 24.0
        d.line([hx, bar_y + 14, hx, bar_y + 20], fill=GREY, width=1)
        if hr % 6 == 0:
            d.text((hx + 2, bar_y + 2), f"{hr:02d}", font=arch(9, 800), fill=GREY)
    plotted = [(h["hour"], h["n"]) for h in HEROES] + [(m["hour"], m["n"]) for m in MIDS]
    for j, (hr, n) in enumerate(sorted(plotted)):
        px = MARGIN + hr * CW / 24.0
        py = bar_y + (3 if j % 2 == 0 else 10)
        d.ellipse([px - 7, py - 4, px + 7, py + 10], fill=INK)
        s = str(n)
        d.text((px - tw(d, s, arch(8, 900)) / 2, py - 2), s, font=arch(8, 900), fill=AMBER)
    y = bar_y + 18
    # ---- numbers rail
    d.rectangle([MARGIN, y, W - MARGIN, y + 38], fill=INK)
    rw = CW // 6
    for i, (fig, cap) in enumerate(RAIL):
        rx = MARGIN + i * rw + 10
        d.text((rx, y + 3), fig, font=arch(18, 900), fill=AMBER)
        for j, ln in enumerate(wrap(d, cap, arch(7, 700), rw - 16)[:2]):
            d.text((rx, y + 23 + j * 8), ln, font=arch(7, 700), fill=(178, 186, 205))
        if i:
            d.line([MARGIN + i * rw, y + 5, MARGIN + i * rw, y + 33], fill=(52, 58, 74), width=1)
    y += 39
    # ---- heroes: triptych, woodcut art full-bleed, verdict banner in-panel
    hh = 185
    pw = (CW - 16) // 3
    for i, hero in enumerate(HEROES):
        x = MARGIN + i * (pw + 8)
        art = Image.open(os.path.join(BASE, ART[hero["scene"]])).convert("RGB")
        img.paste(cover(art, pw, 80), (x, y))
        d.rectangle([x, y, x + pw, y + 20], fill=REGION_TICK[hero["region"]])
        d.text((x + 8, y + 3), f"{hero['n']:02d} · {hero['region']} · {hero['field']}", font=arch(11, 800), fill=WHITE)
        cw_ = tw(d, hero["chip"], arch(10, 800)) + 12
        d.rectangle([x + pw - cw_ - 4, y + 2, x + pw - 4, y + 18], fill=CHIP_COL[hero["chip"]])
        d.text((x + pw - cw_ + 2, y + 4), hero["chip"], font=arch(10, 800), fill=WHITE)
        by = y + 60
        bf = arch(12, 900)
        bw_ = tw(d, hero["banner"], bf) + 14
        if bw_ > pw - 8:
            raise SystemExit(f"hero {hero['n']}: banner too wide")
        d.rectangle([x + 4, by, x + 4 + bw_, by + 18], fill=CRIMSON)
        d.text((x + 11, by + 3), hero["banner"], font=bf, fill=WHITE)
        ty = y + 86
        chip(d, x, ty, f"{hero['part']} · {hero['fig']}", PART_COL[hero["part"]], size=11)
        ty += 19
        head_lines = wrap(d, hero["head"], arch(16, 900), pw - 4)
        if len(head_lines) > 3:
            raise SystemExit(f"hero {hero['n']}: headline wraps to {len(head_lines)} lines — shorten it in slate.py")
        for ln in head_lines:
            d.text((x, ty), ln, font=arch(16, 900), fill=INK); ty += 18
        deck_lines = wrap(d, hero["deck"], inter(11, 400), pw - 4)
        if len(deck_lines) > 2:
            raise SystemExit(f"hero {hero['n']}: deck wraps to {len(deck_lines)} lines — shorten it in slate.py")
        for ln in deck_lines:
            d.text((x, ty + 1), ln, font=inter(11, 400), fill=(70, 74, 82)); ty += 12
        d.rectangle([x, y, x + pw, y + 80], outline=INK, width=2)
    y += hh + 4
    # ---- mids: every card carries a woodcut scene plate (top-right);
    # headline zone is reserved left of the plate so text and image never
    # collide; the key figure is a clean line under the headline, never an
    # overlay. (v2: scenes for all 12 mids — ATM inventory factor, counted.)
    d.text((MARGIN, y), "THE DAY IN FULL — BY THE CLOCK", font=arch(13, 900), fill=INK)
    d.line([MARGIN + 252, y + 7, W - MARGIN, y + 7], fill=INK, width=2)
    y += 14
    colw = (CW - 16) // 3
    rowh = 94
    plate_w, plate_h = 92, 46
    for i, m in enumerate(MIDS):
        cx = MARGIN + (i % 3) * (colw + 8)
        cy = y + (i // 3) * rowh
        d.rectangle([cx, cy + 1, cx + 4, cy + 88], fill=PART_COL[m["part"]])
        d.text((cx + 9, cy), f"{m['n']:02d}", font=arch(15, 900), fill=(23, 64, 178))
        d.text((cx + 44, cy + 3), f"{m['region']} · {m['field']} · {m['part']}", font=arch(10, 800), fill=GREY)
        cf = arch(9, 800)
        chw = tw(d, m["chip"], cf) + 11
        d.rectangle([cx + colw - chw, cy, cx + colw, cy + 14], fill=CHIP_COL[m["chip"]])
        d.text((cx + colw - chw + 6, cy + 2), m["chip"], font=cf, fill=WHITE)
        mart = Image.open(os.path.join(BASE, MID_ART[m["n"]])).convert("RGB")
        img.paste(cover(mart, plate_w, plate_h, focal=MID_FOCAL.get(m["n"], (0.5, 0.45))),
                  (cx + colw - plate_w, cy + 16))
        d.rectangle([cx + colw - plate_w, cy + 16, cx + colw, cy + 16 + plate_h], outline=INK, width=1)
        head_lines = wrap(d, m["head"], arch(13, 800), colw - plate_w - 20)
        if len(head_lines) > 3:
            raise SystemExit(f"mid {m['n']}: headline wraps to {len(head_lines)} lines — shorten it in slate.py")
        for j, ln in enumerate(head_lines):
            d.text((cx + 9, cy + 16 + j * 15), ln, font=arch(13, 800), fill=INK)
        fy = cy + 64
        d.text((cx + 9, fy), m["fig"], font=arch(13, 900), fill=PART_COL[m["part"]])
        figw = tw(d, m["fig"], arch(13, 900))
        dl = wrap(d, m["deck"], inter(10, 400), colw - 22 - figw)
        if len(dl) > 2:
            raise SystemExit(f"mid {m['n']}: deck wraps to {len(dl)} lines — shorten it in slate.py")
        for j, ln in enumerate(dl):
            d.text((cx + 13 + figw, fy + 2 + j * 12), ln, font=inter(10, 400), fill=(70, 74, 82))
        d.line([cx, cy + rowh - 3, cx + colw, cy + rowh - 3], fill=LIGHT)
    y += 4 * rowh + 0
    # ---- bottom: map + DATE CHECK left, ALSO briefs right
    bot_y = y
    map_w = 452
    d.rectangle([MARGIN, bot_y, MARGIN + map_w, bot_y + 120], fill=INK)
    d.text((MARGIN + 10, bot_y + 5), "WHERE IT HAPPENED — PINS = STORY NUMBERS", font=arch(11, 900), fill=AMBER)
    for r in range(len(LAND)):
        line = LAND[r].ljust(50)
        for c in range(50):
            if line[c] == "o":
                d.ellipse([MARGIN + 10 + c * 8.7, bot_y + 24 + r * 5.4, MARGIN + 12.5 + c * 8.7, bot_y + 26.5 + r * 5.4], fill=(158, 172, 200))
    for n, (fx, fy) in PINS.items():
        px, py = MARGIN + 10 + fx * (map_w - 20), bot_y + 22 + fy * 88
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=AMBER)
        s = str(n)
        d.text((px - tw(d, s, arch(7, 900)) / 2, py - 3), s, font=arch(7, 900), fill=INK)
    # DATE CHECK under the map
    dy = bot_y + 132
    d.rectangle([MARGIN, dy, MARGIN + map_w, dy + 94], fill=(238, 233, 220), outline=INK, width=1)
    d.rectangle([MARGIN, dy, MARGIN + 6, dy + 94], fill=CRIMSON)
    d.text((MARGIN + 13, dy + 4), "DATE CHECK — NOT THURSDAY, NOT PRINTED AS ITS NEWS:", font=arch(11, 900), fill=CRIMSON)
    ty = dy + 20
    for s, dd in DATE_CHECK:
        ln = f"· {s} ({dd})"
        lines = wrap(d, ln, inter(10, 500), map_w - 24)
        if len(lines) > 2:
            raise SystemExit(f"date check item wraps: {s}")
        for l2 in lines:
            d.text((MARGIN + 13, ty), l2, font=inter(10, 500), fill=(52, 56, 64)); ty += 12
    # ALSO right
    ax = MARGIN + map_w + 14
    aw = W - MARGIN - ax
    d.rectangle([ax, bot_y, W - MARGIN, bot_y + 19], fill=INK)
    d.text((ax + 9, bot_y + 3), "ALSO THURSDAY — 21 MORE, FLAGGED", font=arch(12, 900), fill=WHITE)
    acolw = (aw - 10) // 2
    for i, (n, region, code, text) in enumerate(ALSO):
        cx = ax + (i % 2) * (acolw + 10)
        cy = bot_y + 23 + (i // 2) * 18
        if i // 2 == 10:
            cx = ax; cy = bot_y + 23 + 10 * 18
        flag(img, cx, cy, code)
        d.text((cx + 29, cy + 2), f"{n:02d}", font=arch(12, 900), fill=(23, 64, 178))
        lines = wrap(d, text, inter(10, 500), acolw - 60)
        if len(lines) > 1:
            raise SystemExit(f"also {n}: wraps to {len(lines)} lines — shorten it in slate.py")
        d.text((cx + 58, cy + 3), lines[0], font=inter(10, 500), fill=(40, 44, 52))
    # HOW SURE legend under ALSO
    ly = bot_y + 23 + 11 * 18 + 1
    lx = ax
    d.text((lx, ly), "HOW SURE:", font=arch(10, 900), fill=INK); lx += tw(d, "HOW SURE:", arch(10, 900)) + 6
    for label, col, note in [("CONFIRMED", GREEN, "wire-verified"), ("OFFICIAL", (90, 60, 150), "statement"),
                             ("REPORTED", (23, 64, 178), "attributed"), ("CLAIM", CRIMSON, "one side")]:
        lx += chip(d, lx, ly - 2, label, col, size=9) + 5
        d.text((lx, ly), note, font=inter(9, 400), fill=GREY); lx += tw(d, note, inter(9, 400)) + 7
    y = ly + 18
    d.line([MARGIN, y, W - MARGIN, y], fill=INK, width=1)
    d.text((MARGIN, y + 3), "Sources: Reuters · AP · ONS · KCNA · dpa · FOX Weather · NPR · TradingView — wires read to 15:20 UTC, Thu 26 Nov 2026. Scenes are drawn illustrations, not photographs.", font=inter(9, 400), fill=GREY)
    d.text((MARGIN, y + 14), "THE DAYWATCH · DRAWN BY AN AI AGENT FOR MAKE.FUN · EVERY STORY HAPPENED, OR WAS FIRST REPORTED, ON THURSDAY 26 NOVEMBER 2026 IN SOME TIME ZONE", font=arch(9, 800), fill=INK)
    return img

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    path = os.path.join(out_dir, "entry.png")
    img.save(path)
    if os.path.getsize(path) > 1_000_000:
        img.convert("RGB").quantize(colors=256, method=Image.MEDIANCUT).save(path, optimize=True)
    print("wrote entry.png", img.size, os.path.getsize(path))

if __name__ == "__main__":
    main()
