#!/usr/bin/env python3
"""Render the Friday 27 November 2026 front page as a 1024x1024 PNG.

Everything is drawn in code with Pillow: masthead, UTC timeline, numbers
strip, region bar, three illustrated heroes each carrying a WHY IT MATTERS
line, ten illustrated panels, a pinned world map, 27 dated briefs, a DATE
CHECK box that names its exceptions, and a source footer.

Every text block is measured with font.getlength before placement, so a
block that cannot fit raises at render time instead of overlapping. No
network, no external assets, deterministic output.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

PAPER = (250, 245, 233)
INK = (20, 20, 20)
RED = (176, 32, 32)
DARKRED = (128, 26, 26)
NAVY = (22, 44, 82)
TEAL = (0, 92, 96)
GREEN = (28, 88, 44)
GOLD = (170, 126, 28)
BLUE = (28, 76, 132)
PURPLE = (108, 40, 112)
GREY = (88, 88, 88)
RULE = (118, 108, 94)
SEA = (204, 223, 231)
LAND = (214, 199, 163)
EDGE = (168, 150, 112)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def _font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


def SERIF_B(size):
    return _font("DejaVuSerif-Bold.ttf", size)


def SERIF(size):
    return _font("DejaVuSerif.ttf", size)


def SANS(size):
    return _font("DejaVuSans.ttf", size)


def SANS_B(size):
    return _font("DejaVuSans-Bold.ttf", size)


def tw(d, text, font):
    return d.textlength(text, font=font)


def fsize(font):
    """Font pixel size, with a sane fallback for the default bitmap font."""
    return getattr(font, "size", 11)


def wrap(d, text, font, max_w, max_lines):
    """Greedy wrap; raise if the text needs more than max_lines lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font) <= max_w:
            cur = trial
        else:
            if not cur:
                raise ValueError("word wider than column: %r" % word)
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError("needs %d lines, max %d: %r"
                         % (len(lines), max_lines, text))
    return lines


def block(d, x, y, lines, font, fill=INK, lead=None, center=None):
    """Draw pre-wrapped lines; return the y just below the last one."""
    if lead is None:
        lead = fsize(font) + 3
    for line in lines:
        lx = x if center is None else x + (center - tw(d, line, font)) / 2.0
        d.text((lx, y), line, font=font, fill=fill)
        y += lead
    return y


def rule(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def badge(d, x, y, label, fill):
    f = SANS_B(8)
    bw = int(tw(d, label, f)) + 9
    d.rectangle([x, y, x + bw, y + 12], fill=fill)
    d.text((x + 4, y + 2), label, font=f, fill=(255, 255, 255))
    return bw


# ------------------------------------------------------------------ scenes
# Flat vector vignettes: a handful of shapes each, one clear subject, no text.


def scene_drone(d, x, y, w, h):
    """Kuwait: drone over an air-defence site at dusk."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 62, 84))
    d.ellipse([x + w - 46, y + 6, x + w - 12, y + 38], fill=(240, 170, 70))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(40, 40, 46))
    d.rectangle([x + 14, y + h - 54, x + 24, y + h - 30], fill=(120, 120, 126))
    d.rectangle([x + 14, y + h - 58, x + 40, y + h - 50], fill=(90, 90, 96))
    for i in range(4):
        d.line([(x + 26 + i * 6, y + h - 50), (x + 22 + i * 9, y + h - 30)],
               fill=(90, 90, 96), width=2)
    d.rectangle([x + 20, y + h - 46, x + 34, y + h - 42], fill=(206, 44, 44))
    dx, dy = x + w - 80, y + 28
    d.line([(dx - 16, dy), (dx + 16, dy)], fill=(234, 234, 234), width=2)
    d.line([(dx, dy - 9), (dx, dy + 9)], fill=(234, 234, 234), width=2)
    d.ellipse([dx - 30, dy - 4, dx - 16, dy + 4], fill=(234, 234, 234))
    d.ellipse([dx + 16, dy - 4, dx + 30, dy + 4], fill=(234, 234, 234))
    d.line([(dx + 8, dy + 8), (dx + 22, dy + 24)], fill=(244, 194, 92), width=2)


def scene_friday(d, x, y, w, h):
    """Black Friday: shopfronts under awnings, sale tags."""
    d.rectangle([x, y, x + w, y + h], fill=(36, 52, 88))
    d.ellipse([x + w - 48, y + 6, x + w - 14, y + 40], fill=(250, 190, 70))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(24, 34, 58))
    cols = [(176, 32, 32), (28, 88, 44), (170, 126, 28), (0, 92, 96)]
    for i, col in enumerate(cols):
        bx = x + 6 + i * (w - 12) // 4
        bw = (w - 12) // 4 - 6
        d.rectangle([bx, y + h - 86, bx + bw, y + h - 26], fill=col)
        d.polygon([(bx - 3, y + h - 86), (bx + bw + 3, y + h - 86),
                   (bx + bw - 4, y + h - 98), (bx + 4, y + h - 98)],
                  fill=(246, 240, 226))
        d.rectangle([bx + 6, y + h - 74, bx + bw - 6, y + h - 54],
                    fill=(255, 220, 120))
        d.rectangle([bx + 6, y + h - 44, bx + bw - 6, y + h - 34],
                    fill=(30, 30, 30))
    d.ellipse([x + 14, y + h - 18, x + 34, y + h - 2], fill=(176, 32, 32))
    d.ellipse([x + 25, y + h - 16, x + 29, y + h - 6], fill=(246, 240, 226))


def scene_gaza(d, x, y, w, h):
    """Gaza: broken skyline, smoke, low sun."""
    d.rectangle([x, y, x + w, y + h], fill=(66, 54, 66))
    d.ellipse([x + w - 44, y + 8, x + w - 12, y + 40], fill=(252, 198, 110))
    for bx, bh, bw in [(6, 40, 24), (36, 62, 20), (62, 34, 30), (100, 54, 22),
                       (128, 30, 24), (158, 48, 20), (184, 26, 22)]:
        d.rectangle([x + bx, y + h - 22 - bh, x + bx + bw, y + h - 22],
                    fill=(32, 28, 36))
        for wy in range(0, bh - 10, 11):
            d.rectangle([x + bx + 5, y + h - 22 - bh + 5 + wy,
                         x + bx + 9, y + h - 22 - bh + 9 + wy],
                        fill=(250, 196, 110))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(26, 24, 30))
    for cx, cy, r in [(78, 22, 12), (90, 12, 15), (104, 22, 10)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(158, 148, 156))


HEROES = [
    dict(num=1, place="KUWAIT CITY", field="CONFLICT", region="MIDDLE EAST",
         head="Drone kills two Italians in Kuwait",
         dek="A drone hit an air-defence site where two Rheinmetall "
             "technicians worked. Iran denies any role.",
         why="First deadly spillover of the Iran war onto a Gulf ally.",
         badge="REPORTED", scene="drone"),
    dict(num=2, place="NEW YORK", field="ECONOMY", region="N AMERICA",
         head="Black Friday opens a $12.9bn online day",
         dek="Adobe forecasts record US online spending as 126m Americans "
             "shop, many from their phones.",
         why="The year's biggest shopping day tests the consumer after "
             "tariff-driven inflation.",
         badge="FORECAST", scene="friday"),
    dict(num=3, place="GAZA", field="WAR", region="MIDDLE EAST",
         head="Hamas weighs its reply as 10 die",
         dek="Strikes killed 10 people, including a Hamas deputy minister, "
             "as the group studies a response.",
         why="A fragile calm now hangs on what Hamas decides next.",
         badge="REPORTED", scene="gaza"),
]


def scene_tanker(d, x, y, w, h):
    """Ibiza: capsized tanker, swell, diesel sheen."""
    d.rectangle([x, y, x + w, y + h], fill=(68, 128, 168))
    d.ellipse([x + 12, y + 4, x + 38, y + 26], fill=(252, 208, 96))
    d.polygon([(x + 42, y + 26), (x + 146, y + 18), (x + 164, y + 40),
               (x + 60, y + 48)], fill=(176, 32, 32))
    d.polygon([(x + 42, y + 26), (x + 146, y + 18), (x + 142, y + 28),
               (x + 48, y + 34)], fill=(116, 20, 20))
    d.rectangle([x + 116, y + 24, x + 126, y + 32], fill=(246, 240, 226))
    for wx in range(0, w, 32):
        d.arc([x + wx, y + 42, x + wx + 28, y + 50], 180, 360,
              fill=(228, 238, 244), width=2)
    d.ellipse([x + 148, y + h - 12, x + 196, y + h - 2], fill=(38, 38, 56))


def scene_court(d, x, y, w, h):
    """Paris: courthouse colonnade and the scales."""
    d.rectangle([x, y, x + w, y + h], fill=(208, 196, 172))
    d.polygon([(x + 26, y + 4), (x + w - 26, y + 4), (x + w - 8, y + 18),
               (x + 8, y + 18)], fill=(118, 108, 94))
    for cx in (42, 78, 114, 150):
        d.rectangle([x + cx - 6, y + 20, x + cx + 6, y + h - 12],
                    fill=(248, 242, 228), outline=(118, 108, 94))
    d.rectangle([x + 8, y + h - 12, x + w - 8, y + h - 4], fill=(118, 108, 94))
    d.line([(x + w - 40, y + 22), (x + w - 40, y + 34)], fill=NAVY, width=2)
    d.line([(x + w - 56, y + 30), (x + w - 24, y + 30)], fill=NAVY, width=2)
    d.polygon([(x + w - 60, y + 32), (x + w - 48, y + 32), (x + w - 54, y + 44)],
              fill=GOLD)
    d.polygon([(x + w - 32, y + 32), (x + w - 20, y + 32), (x + w - 26, y + 44)],
              fill=GOLD)


def scene_plane(d, x, y, w, h):
    """London: aircraft over a falling migration line."""
    d.rectangle([x, y, x + w, y + h], fill=(172, 198, 218))
    for cx in (18, 76, 134):
        d.ellipse([x + cx, y + 4, x + cx + 40, y + 16], fill=(250, 250, 250))
    d.polygon([(x + 22, y + 32), (x + 84, y + 26), (x + 150, y + 32),
               (x + 168, y + 29), (x + 168, y + 36), (x + 84, y + 40),
               (x + 22, y + 38)], fill=(248, 242, 228))
    d.polygon([(x + 150, y + 26), (x + 172, y + 18), (x + 172, y + 32)],
              fill=(176, 32, 32))
    d.polygon([(x + 52, y + 40), (x + 68, y + 40), (x + 60, y + 48)],
              fill=(120, 120, 120))
    d.line([(x + 10, y + h - 32), (x + 58, y + h - 24),
            (x + 106, y + h - 26), (x + 154, y + h - 14),
            (x + 186, y + h - 6)], fill=(176, 32, 32), width=3)


def scene_chess(d, x, y, w, h):
    """Geneva: board, king, knight, drawn result."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 48, 60))
    sq = 11
    ox, oy = x + 10, y + 2
    for r in range(4):
        for c in range(8):
            col = (246, 240, 226) if (r + c) % 2 == 0 else (22, 44, 82)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                         oy + (r + 1) * sq], fill=col)
    d.rectangle([ox + 5 * sq + 2, oy + 1 * sq, ox + 6 * sq - 2, oy + 4 * sq],
                fill=(252, 206, 90))
    d.ellipse([ox + 5 * sq + 3, oy - 3, ox + 6 * sq - 3, oy + 1 * sq + 2],
              fill=(252, 206, 90))
    d.polygon([(ox + 2 * sq + 2, oy + 3 * sq), (ox + 3 * sq - 2, oy + 3 * sq),
               (ox + 3 * sq - 2, oy + 2 * sq + 2), (ox + 2 * sq + 1,
                                                    oy + 1 * sq + 2),
               (ox + 2 * sq + 2, oy + 2 * sq)], fill=(246, 240, 226))
    d.text((x + 104, y + 4), "1\u00bd" + " to 1\u00bd", font=SANS_B(13),
           fill=(252, 206, 90))
    d.text((x + 104, y + 20), "GAME 3", font=SANS_B(11), fill=(246, 240, 226))
    d.text((x + 104, y + 34), "DRAWN", font=SANS_B(11), fill=(246, 240, 226))


def scene_ballot(d, x, y, w, h):
    """Wellington: ballot box, ticked paper, the Beehive."""
    d.rectangle([x, y, x + w, y + h], fill=(176, 196, 214))
    d.rectangle([x + 12, y + 22, x + 74, y + h - 16], fill=(250, 245, 233),
                outline=(22, 44, 82), width=2)
    d.rectangle([x + 8, y + 14, x + 78, y + 24], fill=(22, 44, 82))
    d.rectangle([x + 34, y + 17, x + 52, y + 21], fill=(250, 245, 233))
    d.line([(x + 22, y + 52), (x + 34, y + 68), (x + 64, y + 30)],
           fill=(28, 88, 44), width=6)
    d.rectangle([x + 96, y + h - 40, x + 178, y + h - 14], fill=(118, 108, 94))
    for i in range(5):
        d.rectangle([x + 102 + i * 15, y + h - 54, x + 112 + i * 15,
                     y + h - 40], fill=(148, 138, 118))
    d.ellipse([x + 112, y + h - 68, x + 162, y + h - 48], fill=(148, 138, 118))
    d.rectangle([x + 135, y + h - 78, x + 139, y + h - 68], fill=(148, 138, 118))
    d.ellipse([x + w - 32, y + 6, x + w - 8, y + 30], fill=(250, 190, 70))


def scene_warehouse(d, x, y, w, h):
    """Berlin: warehouse, stacked cartons, picket board."""
    d.rectangle([x, y, x + w, y + h], fill=(148, 138, 118))
    d.rectangle([x + 8, y + 16, x + w - 8, y + h - 4], fill=(120, 110, 95))
    d.polygon([(x + 2, y + 18), (x + w // 2, y + 2), (x + w - 2, y + 18)],
              fill=(88, 78, 64))
    for bx, by in [(20, 40), (54, 40), (88, 40), (37, 26), (72, 26)]:
        d.rectangle([x + bx, y + by, x + bx + 28, y + by + 12],
                    fill=(196, 152, 80), outline=(120, 90, 40))
        d.line([(x + bx, y + by), (x + bx + 28, y + by + 12)],
               fill=(120, 90, 40))
    d.rectangle([x + 128, y + 20, x + 164, y + 34], fill=(250, 245, 233),
                outline=(176, 32, 32), width=2)
    d.line([(x + 146, y + 34), (x + 146, y + 46)], fill=(176, 32, 32), width=3)
    d.text((x + 132, y + 23), "PAY", font=SANS_B(9), fill=(176, 32, 32))


def scene_euro(d, x, y, w, h):
    """Frankfurt: euro sign over a bank colonnade."""
    d.rectangle([x, y, x + w, y + h], fill=(22, 44, 82))
    d.ellipse([x + w // 2 - 24, y + 2, x + w // 2 + 24, y + 44],
              fill=(252, 206, 90))
    d.text((x + w // 2 - 12, y + 4), "\u20ac", font=SANS_B(32), fill=NAVY)
    for cx in (26, 62, 98, 134, 168):
        d.rectangle([x + cx - 5, y + 46, x + cx + 5, y + h - 4],
                    fill=(246, 240, 226))
    d.rectangle([x + 8, y + h - 8, x + w - 8, y + h - 1], fill=(246, 240, 226))


def scene_refinery(d, x, y, w, h):
    """Bangkok: refinery towers, flame, smoke."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 66))
    for tx, th in [(22, 32), (56, 44), (90, 28), (124, 38), (158, 24)]:
        d.rectangle([x + tx, y + h - 8 - th, x + tx + 20, y + h - 8],
                    fill=(150, 150, 150), outline=(90, 90, 90))
        d.rectangle([x + tx - 3, y + h - 8 - th - 5, x + tx + 23,
                     y + h - 8 - th], fill=(120, 120, 120))
    d.polygon([(x + 60, y + 16), (x + 68, y + 2), (x + 76, y + 16)],
              fill=(255, 170, 40))
    d.polygon([(x + 64, y + 16), (x + 68, y + 7), (x + 72, y + 16)],
              fill=(255, 224, 96))
    for cx, cy, r in [(92, 10, 8), (104, 4, 9), (116, 10, 7)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(34, 34, 34))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(26, 26, 26))


def scene_storm(d, x, y, w, h):
    """New York: storm cloud, rain, snapped line."""
    d.rectangle([x, y, x + w, y + h], fill=(48, 56, 70))
    d.ellipse([x + 16, y + 2, x + 84, y + 26], fill=(30, 34, 44))
    d.ellipse([x + 62, y - 2, x + 140, y + 24], fill=(30, 34, 44))
    d.ellipse([x + 120, y + 4, x + 178, y + 26], fill=(30, 34, 44))
    d.polygon([(x + 88, y + 24), (x + 100, y + 24), (x + 92, y + 36),
               (x + 104, y + 36), (x + 86, y + 46), (x + 92, y + 38),
               (x + 82, y + 38)], fill=(255, 224, 96))
    for rx in range(8, w - 10, 20):
        d.line([(x + rx, y + 28), (x + rx - 4, y + 38)],
               fill=(176, 200, 220), width=2)
    d.line([(x + 6, y + h - 12), (x + w // 2, y + h - 5),
            (x + w - 6, y + h - 14)], fill=(246, 240, 226), width=2)
    d.line([(x + w // 2, y + h - 5), (x + w // 2, y + h - 1)],
           fill=(246, 240, 226), width=2)


def scene_hormuz(d, x, y, w, h):
    """Hormuz: two tankers, fireball, mine in the water."""
    d.rectangle([x, y, x + w, y + h], fill=(22, 44, 82))
    d.ellipse([x + 124, y + 2, x + 164, y + 32], fill=(255, 150, 40))
    d.ellipse([x + 134, y + 8, x + 154, y + 26], fill=(255, 224, 96))
    d.rectangle([x + 10, y + 34, x + 92, y + 46], fill=(176, 32, 32))
    d.rectangle([x + 18, y + 26, x + 30, y + 34], fill=(246, 240, 226))
    d.rectangle([x + 106, y + 36, x + 180, y + 48], fill=(116, 20, 20))
    d.rectangle([x + 114, y + 28, x + 126, y + 36], fill=(246, 240, 226))
    for wx in range(0, w, 28):
        d.arc([x + wx, y + 44, x + wx + 24, y + 52], 180, 360,
              fill=(228, 238, 244), width=2)
    d.ellipse([x + 84, y + 46, x + 96, y + 54], fill=(40, 40, 40))


def scene_missile(d, x, y, w, h):
    """Pyongyang: launcher and missile against ridgelines."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 44, 62))
    d.ellipse([x + 148, y + 4, x + 176, y + 26], fill=(252, 206, 90))
    d.polygon([(x, y + h), (x + 46, y + 32), (x + 94, y + h)],
              fill=(52, 66, 84))
    d.polygon([(x + 74, y + h), (x + 130, y + 28), (x + 186, y + h)],
              fill=(40, 54, 72))
    d.polygon([(x + 88, y + 42), (x + 96, y + 10), (x + 104, y + 42)],
              fill=(246, 240, 226))
    d.polygon([(x + 92, y + 16), (x + 96, y + 10), (x + 100, y + 16)],
              fill=(176, 32, 32))
    d.rectangle([x + 80, y + 42, x + 112, y + 48], fill=(120, 120, 120))
    d.rectangle([x + 68, y + 48, x + 124, y + 52], fill=(90, 90, 90))


SCENES = {
    "drone": scene_drone, "friday": scene_friday, "gaza": scene_gaza,
    "ballot": scene_ballot,
    "tanker": scene_tanker, "court": scene_court, "plane": scene_plane,
    "chess": scene_chess, "warehouse": scene_warehouse, "euro": scene_euro,
    "refinery": scene_refinery, "storm": scene_storm,
    "hormuz": scene_hormuz, "missile": scene_missile,
}

BADGE_FILL = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "REPORTED": TEAL,
              "CLAIM": DARKRED, "FORECAST": GOLD}

SCENE_H = 96


def paint(img, name, x, y, w, h):
    """Draw a scene at its design height, then scale it into (w, h)."""
    base = Image.new("RGB", (w, SCENE_H), PAPER)
    SCENES[name](ImageDraw.Draw(base), 0, 0, w, SCENE_H)
    if h != SCENE_H:
        base = base.resize((w, h), Image.LANCZOS)
    img.paste(base, (x, y))



PANELS = [
    dict(num=4, place="IBIZA", field="ENVIRONMENT",
         head="Diesel tanker capsizes; one dead",
         dek="7,000t of diesel aboard Med Emre; 17 crew saved, one later dies.",
         badge="CONFIRMED", scene="tanker"),
    dict(num=5, place="PARIS", field="LAW",
         head="Depardieu ordered to stand trial",
         dek="An appeals court sends him to trial over an alleged 2018 rape. He denies it.",
         badge="CONFIRMED", scene="court"),
    dict(num=6, place="LONDON", field="MIGRATION",
         head="Net migration lowest since 1997",
         dek="ONS puts the yearly figure at 77,000, the weakest outside the pandemic.",
         badge="OFFICIAL", scene="plane"),
    dict(num=7, place="GENEVA", field="CHESS",
         head="Gukesh and Sindarov stay level",
         dek="Game 3 drawn in 60 moves, 1\u00bd to 1\u00bd. Rest day today; Game 4 is tomorrow.",
         badge="REPORTED", scene="chess"),
    dict(num=8, place="BERLIN", field="LABOUR",
         head="Amazon walkouts hit 20 countries",
         dek="Make Amazon Pay strikes reach 11 German sites on the busiest retail day.",
         badge="REPORTED", scene="warehouse"),
    dict(num=9, place="WELLINGTON", field="POLITICS",
         head="NZ final count: a hung parliament",
         dek="Labour takes 29.88% and National 40 seats; neither bloc reaches the 66 needed.",
         badge="OFFICIAL", scene="ballot"),
    dict(num=10, place="BANGKOK", field="DISASTER",
         head="Refinery blast injures nine",
         dek="An explosion at the Bangchak plant shut every unit at the site.",
         badge="CONFIRMED", scene="refinery"),
    dict(num=11, place="NEW YORK", field="WEATHER",
         head="Storm cuts power to half a million",
         dek="Macy's parade shifts to Saturday, a move announced on Wed 25 Nov.",
         badge="CONFIRMED", scene="storm"),
    dict(num=12, place="HORMUZ", field="ENERGY",
         head="Two tankers burn off Hormuz",
         dek="Iran's Revolutionary Guard says mines hit them; a supertanker with 2m barrels burns.",
         badge="CLAIM", scene="hormuz"),
    dict(num=13, place="PYONGYANG", field="DEFENCE",
         head="Kim orders a larger nuclear arsenal",
         dek="State media reports wider deployment; the Swiss envoy was expelled Wed 25 Nov.",
         badge="REPORTED", scene="missile"),
]

PANEL_SCENES = {"tanker": scene_tanker, "court": scene_court,
                "plane": scene_plane, "chess": scene_chess,
                "warehouse": scene_warehouse, "euro": scene_euro,
                "refinery": scene_refinery, "storm": scene_storm,
                "hormuz": scene_hormuz, "missile": scene_missile}


# ------------------------------------------------------------- page blocks
NUMBERS = [
    ("2", "ITALIANS KILLED IN KUWAIT"),
    ("$12.9bn", "US ONLINE SALES FORECAST"),
    ("126m", "AMERICANS SHOPPING TODAY"),
    ("10", "KILLED IN GAZA"),
    ("7,000t", "DIESEL ON CAPSIZED TANKER"),
    ("500,000+", "WITHOUT POWER IN THE STORM"),
]

# (time, what) in UTC. Nothing here claims a date that the DATE CHECK box
# does not cover; the two 26 Nov items are tagged inline.
TIMELINE = [
    ("04:00", "NZ final count lands in Wellington", "27"),
    ("06:00", "Make Amazon Pay strikes open in Germany", "27"),
    ("11:00", "US stores open for Black Friday", "27"),
    ("ALL DAY", "Gukesh-Sindarov rest day; Game 4 is tomorrow", "27"),
    ("20:00", "Rudolph starts at quarterback in Denver", "27"),
    ("22:00", "Batumi match halted; 16 detained", "26"),
]

REGIONS = [
    ("N AMERICA", 6, GREEN),
    ("EUROPE", 12, NAVY),
    ("MIDDLE EAST", 5, DARKRED),
    ("E ASIA", 6, PURPLE),
    ("S ASIA", 3, TEAL),
    ("OCEANIA", 4, BLUE),
    ("AFRICA", 2, (146, 88, 38)),
    ("SE ASIA", 2, (198, 118, 18)),
]

# Pins for the 13 illustrated stories, (lat, lon).
PINS = {
    1: (29.4, 47.9), 2: (40.7, -74.0), 3: (31.5, 34.5), 4: (39.0, 1.4),
    5: (48.9, 2.4), 6: (51.5, -0.1), 7: (46.2, 6.1), 8: (52.5, 13.4),
    9: (-41.3, 174.8), 10: (13.8, 100.5), 11: (32.5, -80.0), 12: (26.5, 56.3),
    13: (39.0, 125.8),
}

# Crowded Europe cluster: offsets (dx, dy) joined to the true spot by a line.
PIN_OFFSETS = {4: (-20, 16), 5: (-8, -19), 6: (-20, -13), 7: (17, -6),
               8: (22, -13)}

NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
                 (-85, 80), (-80, 73), (-70, 62), (-65, 60), (-55, 52),
                 (-60, 47), (-70, 44), (-75, 39), (-80, 32), (-81, 26),
                 (-84, 30), (-90, 29), (-97, 26), (-97, 16), (-94, 17),
                 (-87, 13), (-83, 9), (-79, 9), (-83, 15), (-90, 14),
                 (-92, 15), (-97, 16), (-105, 20), (-110, 23), (-114, 28),
                 (-117, 33), (-124, 40), (-124, 48), (-130, 55), (-140, 60),
                 (-155, 58), (-162, 55), (-168, 66)]

SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                 (-70, -18), (-70, -23), (-65, -25), (-58, -26), (-52, -28),
                 (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6),
                 (-40, -3), (-44, -2), (-50, 0), (-52, 5), (-58, 8),
                 (-62, 9), (-68, 11), (-72, 12), (-77, 7), (-79, 9)]

AFRICA = [(-17, 15), (-17, 21), (-10, 31), (-5, 35), (10, 37), (20, 32),
          (32, 31), (34, 28), (35, 23), (37, 18), (40, 15), (43, 12),
          (48, 11), (51, 12), (46, 5), (41, -2), (40, -10), (36, -18),
          (33, -26), (28, -33), (20, -35), (17, -29), (14, -22), (12, -18),
          (13, -12), (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 12),
          (-17, 15)]

EURASIA = [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
           (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71),
           (32, 70), (40, 68), (55, 68), (68, 73), (75, 73), (85, 75),
           (95, 76), (105, 77), (115, 73), (125, 72), (135, 71), (145, 72),
           (158, 69), (170, 66), (178, 65), (170, 60), (162, 56),
           (158, 52), (150, 59), (142, 55), (140, 50), (135, 43),
           (130, 42), (127, 40), (126, 38), (122, 38), (120, 32),
           (118, 25), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12),
           (95, 16), (92, 21), (90, 22), (86, 20), (80, 15), (77, 8),
           (75, 12), (72, 20), (68, 22), (62, 25), (58, 26), (56, 27),
           (52, 28), (50, 29), (48, 30), (44, 29), (40, 31), (36, 36),
           (33, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 44),
           (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36),
           (-10, 36)]

AUSTRALIA = [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (136, -12), (132, -12),
             (130, -13), (126, -14), (122, -17), (118, -20), (114, -22)]

ISLANDS = [(-2, 54, 3), (138, 38, 4), (140, 36, 3), (167, -41, 3),
           (174, -41, 3), (114, -2, 3), (120, -3, 3), (104, 1, 2)]


def project(x, y, w, h, lon, lat):
    return (x + (lon + 180.0) / 360.0 * w, y + (90.0 - lat) / 180.0 * h)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA, outline=RULE, width=1)
    for poly in (NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, AUSTRALIA):
        d.polygon([project(x, y, w, h, lon, lat) for lon, lat in poly],
                  fill=LAND, outline=EDGE)
    for lon, lat, r in ISLANDS:
        px, py = project(x, y, w, h, lon, lat)
        d.ellipse([px - r, py - r, px + r, py + r], fill=LAND, outline=EDGE)
    nf = SANS_B(8)
    for num in sorted(PINS):
        lat, lon = PINS[num]
        px, py = project(x, y, w, h, lon, lat)
        bx, by = px, py
        if num in PIN_OFFSETS:
            dx, dy = PIN_OFFSETS[num]
            bx, by = px + dx, py + dy
            d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=RED)
            d.line([(px, py), (bx, by)], fill=RED, width=1)
        d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(num)
        d.text((bx - tw(d, label, nf) / 2.0, by - 5), label, font=nf,
               fill=(255, 255, 255))


# 27 briefs. The tag is the date the story happened or was first reported.
# Three lines sit on 25 Nov and are named as exceptions in the DATE CHECK box.
ALSO = [
    (14, "26 NOV", "EU: 24 states back 45bn Ukraine loan"),
    (15, "26 NOV", "Serbia: presidential vote set for 27 Dec"),
    (16, "26 NOV", "Zelenskyy warns of new mass grid strike"),
    (17, "26 NOV", "113 drones; 6 regions lose power"),
    (18, "26 NOV", "Bank of Korea holds rate at 3.25%"),
    (19, "26 NOV", "100,000 reservists told to be ready"),
    (20, "26 NOV", "Coalition destroys 50 Houthi targets"),
    (21, "26 NOV", "US 35% tariff notice; deal race on"),
    (22, "26 NOV", "Leaders pick de Cos to run the ECB"),
    (23, "26 NOV", "Batumi match halted; 16 detained"),
    (24, "27 NOV", "Rudolph starts at QB in Denver tonight"),
    (25, "26 NOV", "Trump sends Thanksgiving message"),
    (26, "27 NOV", "Storm snarls post-Thanksgiving travel"),
    (27, "26 NOV", "India U-19 Women beat England by 36 runs"),
    (28, "26 NOV", "Tower-fire anniversary; 168 remembered"),
    (29, "25 NOV", "Births up 14% in 9 months, record pace"),
    (30, "26 NOV", "MOFCOM rejects overcapacity finding"),
    (31, "25 NOV", "$49.9m plan to drain glacial lakes"),
    (32, "25 NOV", "Cabinet clears 11,000-cr kit scheme"),
    (33, "26 NOV", "Ebola tops 12,000 cases; 5,904 dead"),
    (34, "26 NOV", "Projectile hits Aramco refinery; 1 killed"),
    (35, "26 NOV", "China's drones reshape Asia's armies"),
    (36, "26 NOV", "Sinner out of Australian Open; knee op"),
    (37, "27 NOV", "India v NZ 2nd Test today"),
    (38, "26 NOV", "Barrett to captain the All Blacks"),
    (39, "26 NOV", "Trump calls GDP figures 'fake'; wants probe"),
    (40, "26 NOV", "Election put off to November 2028"),
]

DATE_CHECK = (
    "Every story here happened, or was first reported, on Friday 27 "
    "November 2026 or Thursday 26 November 2026, except three lines dated "
    "25 Nov and tagged as such above (Seoul births, the Kathmandu "
    "glacial-lakes plan, India's kit scheme). LEFT OUT ON PURPOSE: Mayon "
    "volcano eruption (30 Oct); Pope Leo's mail-in ballot (30 Oct); the "
    "BBC appeal in the Trump case (25 Nov); the US F-16 package worth "
    "$621.9m (25 Nov); the SpaceX 1m-satellite approval at the FCC (25 Nov)."
)

SOURCES = (
    "Sources: Reuters, AP, AFP, BBC, ONS, NZ Electoral Commission, Adobe, "
    "European Council, Korea Times, Yonhap, The Guardian, CNBC, Xinhua. "
    "Scenes and map drawn in code, no photographs, no watermarks."
)


def draw_hero(d, img, x, y, w, story):
    """One hero block: scene, kicker, headline, dek, WHY IT MATTERS, badge."""
    scene_h = 96
    paint(img, story["scene"], x, y, w, scene_h)
    ty = y + scene_h + 4
    kick = "%d  %s  %s" % (story["num"], story["place"], story["field"])
    kf = SANS_B(10)
    if tw(d, kick, kf) > w:
        raise ValueError("hero kicker too wide: %r" % kick)
    d.text((x, ty), kick, font=kf, fill=RED)
    ty += 15
    hf = SERIF_B(19)
    ty = block(d, x, ty, wrap(d, story["head"], hf, w, 2), hf,
               lead=fsize(hf) + 2)
    ty += 3
    df = SANS(10)
    ty = block(d, x, ty, wrap(d, story["dek"], df, w, 4), df, lead=13)
    ty += 7
    wf = SANS(9)
    why = "WHY IT MATTERS " + story["why"]
    ty = block(d, x, ty, wrap(d, why, wf, w, 2), wf, fill=NAVY, lead=12)
    ty += 5
    badge(d, x, ty, story["badge"], BADGE_FILL[story["badge"]])
    return ty + 14


def draw_panel(d, img, x, y, w, story):
    """One panel block: small scene, kicker, headline, short dek, badge."""
    scene_h = 52
    paint(img, story["scene"], x, y, w, scene_h)
    ty = y + scene_h + 4
    kick = "%d  %s" % (story["num"], story["place"])
    kf = SANS_B(8)
    if tw(d, kick, kf) > w:
        raise ValueError("panel kicker too wide: %r" % kick)
    d.text((x, ty), kick, font=kf, fill=RED)
    ty += 12
    hf = SERIF_B(13)
    ty = block(d, x, ty, wrap(d, story["head"], hf, w, 3), hf,
               lead=fsize(hf) + 2)
    ty += 2
    df = SANS(9)
    ty = block(d, x, ty, wrap(d, story["dek"], df, w, 4), df, lead=11)
    ty += 3
    badge(d, x, ty, story["badge"], BADGE_FILL[story["badge"]])
    return ty + 13


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, W - 3, H - 3], outline=INK, width=2)
    mx, rx = 14, W - 14
    span = rx - mx

    # top strip
    f = SANS_B(9)
    d.text((mx, 8), "THE WORLD IN ONE DAY", font=f, fill=INK)
    right = "ONE PAGE, ONE DAY, 27 NOV 2026"
    d.text((rx - tw(d, right, f), 8), right, font=f, fill=INK)
    rule(d, mx, rx, 24, width=2)

    # masthead
    mf = SERIF_B(46)
    title = "Friday 27 November 2026"
    if tw(d, title, mf) > span:
        raise ValueError("masthead too wide")
    d.text((mx, 28), title, font=mf, fill=INK)
    rule(d, mx, rx, 84, width=3)

    # standfirst
    dek = ("A drone kills two Italians in Kuwait, Black Friday opens a "
           "$12.9bn online day, and Hamas weighs its reply after 10 die in "
           "Gaza.")
    df = SERIF(13)
    if tw(d, dek, df) > span:
        raise ValueError("standfirst too wide")
    d.text((mx, 90), dek, font=df, fill=INK)
    rule(d, mx, rx, 110, width=1)

    # UTC timeline, two rows of three
    y = 114
    d.text((mx, y), "THE DAY IN UTC", font=SANS_B(9), fill=RED)
    tf, tbf = SANS(9), SANS_B(9)
    col_w = (span - 104) // 3
    for i, (t, what, day) in enumerate(TIMELINE):
        tx = mx + 104 + (i % 3) * col_w
        ty = y + (i // 3) * 13
        d.text((tx, ty), t, font=tbf, fill=RED)
        off = tw(d, t, tbf) + 7
        label = "%s (%s)" % (what, day)
        if tw(d, label, tf) > col_w - off - 4:
            raise ValueError("timeline item too wide: %r" % what)
        d.text((tx + off, ty), label, font=tf, fill=INK)
    y += 28
    rule(d, mx, rx, y, width=1)

    # numbers strip
    y += 4
    cell = span // 6
    for i, (big, label) in enumerate(NUMBERS):
        cx = mx + i * cell
        bf = SANS_B(20)
        if i == 0:
            bf = SANS_B(22)
        while tw(d, big, bf) > cell - 10 and bf.size > 12:
            bf = SANS_B(bf.size - 1)
        d.text((cx + 3, y), big, font=bf, fill=RED)
        lf = SANS(7)
        block(d, cx + 3, y + 25, wrap(d, label, lf, cell - 10, 2), lf,
              fill=GREY, lead=9)
        if i:
            d.line([(cx, y + 1), (cx, y + 34)], fill=RULE, width=1)
    y += 40
    rule(d, mx, rx, y, width=2)

    # region bar, widths proportional to story counts
    y += 4
    total = sum(c for _, c, _ in REGIONS)
    assert total == 40, "region counts must total 40, got %d" % total
    seg_x = mx
    rf = SANS_B(7)
    codes = {"N AMERICA": "N.AM", "EUROPE": "EUR", "MIDDLE EAST": "M.EA",
             "E ASIA": "E.AS", "S ASIA": "S.AS", "OCEANIA": "OCE",
             "AFRICA": "AFR", "SE ASIA": "SEA"}
    for name, count, col in REGIONS:
        seg_w = span * count / total
        d.rectangle([seg_x, y, seg_x + seg_w - 1, y + 14], fill=col)
        for lab in ("%s %d" % (name, count), codes[name]):
            if tw(d, lab, rf) <= seg_w - 4:
                d.text((seg_x + 2, y + 4), lab, font=rf, fill=(255, 255, 255))
                break
        seg_x += seg_w
    y += 18
    meta = "40 STORIES %s 13 DRAWN SCENES %s 8 REGIONS %s ALL DATED ABOVE" % (
        "\u00b7", "\u00b7", "\u00b7")
    mf2 = SANS(8)
    if tw(d, meta, mf2) > span:
        raise ValueError("meta line too wide")
    d.text((mx, y), meta, font=mf2, fill=GREY)
    y += 11
    rule(d, mx, rx, y, width=1)

    # heroes
    y += 5
    gap = 9
    hw = (span - 2 * gap) // 3
    bottoms = [draw_hero(d, img, mx + i * (hw + gap), y, hw, s)
               for i, s in enumerate(HEROES)]
    y = max(bottoms) + 3
    rule(d, mx, rx, y, width=1)

    # panels, two rows of five
    y += 4
    pw = (span - 4 * gap) // 5
    for row in range(2):
        bottoms = [draw_panel(d, img, mx + i * (pw + gap), y, pw,
                              PANELS[row * 5 + i]) for i in range(5)]
        y = max(bottoms) + 3
        rule(d, mx, rx, y, width=1)
        y += 4

    # map + ALSO
    map_w = 330
    also_x = mx + map_w + 12
    also_w = rx - also_x
    d.text((mx, y), "WHERE IT HAPPENED", font=SANS_B(9), fill=RED)
    d.text((also_x, y), "ALSO, 27 MORE STORIES, EACH DATED",
           font=SANS_B(9), fill=RED)
    y += 14
    draw_map(d, mx, y, map_w, 104)
    ly = y + 108
    for line in ("Pins = story numbers. HOW SURE:",
                 "OFFICIAL on record; CONFIRMED 2+ outlets;",
                 "REPORTED one outlet; CLAIM one side's account."):
        d.text((mx, ly), line, font=SANS(7), fill=GREY)
        ly += 9

    af, abf = SANS(9), SANS_B(8)
    col_w = also_w // 2
    row_h = 11
    for ci, chunk in enumerate((ALSO[:14], ALSO[14:])):
        cx = also_x + ci * col_w
        for j, (num, tag, brief) in enumerate(chunk):
            ry = y + j * row_h
            col = GREEN if tag == "27 NOV" else DARKRED
            d.text((cx, ry), tag, font=abf, fill=col)
            line = "%d  %s" % (num, brief)
            if tw(d, line, af) > col_w - 44:
                raise ValueError("ALSO line too wide: %r" % line)
            d.text((cx + 42, ry), line, font=af, fill=INK)
    y += 14 * row_h + 2
    rule(d, mx, rx, y, width=2)

    # date check
    y += 4
    d.text((mx, y), "DATE CHECK", font=SANS_B(10), fill=RED)
    cf = SANS(9)
    lines = wrap(d, DATE_CHECK, cf, span, 3)
    y = block(d, mx, y + 13, lines, cf, lead=11)
    rule(d, mx, rx, y + 1, width=1)

    # footer
    y += 4
    y = block(d, mx, y, wrap(d, SOURCES, SANS(7), span, 2), SANS(7),
              fill=GREY, lead=9)
    if y > H - 6:
        raise ValueError("page overflow: footer ends at y=%d" % y)

    img.save(OUT_PATH, "PNG", optimize=True)
    print("wrote %s (%dx%d)" % (OUT_PATH, W, H))


if __name__ == "__main__":
    render()
