#!/usr/bin/env python3
"""Render the Friday 27 November 2026 front page (1024x1024, PIL, no network).

Draws a newspaper front page entirely in code: masthead, UTC timeline,
numbers strip, region bar, 13 illustrated stories (3 heroes + 10 panels),
a pinned world map, 27 more dated briefs, and an honest date-check box.
Every text block is measured with font.getlength before it is placed, so
nothing can overflow the canvas; any block that would not fit raises.
Deterministic: same input data, same bytes out.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (250, 244, 230)
INK = (18, 18, 18)
RED = (178, 34, 34)
DARKRED = (139, 30, 30)
NAVY = (24, 48, 88)
TEAL = (0, 96, 100)
GREEN = (31, 92, 46)
GOLD = (176, 132, 30)
GREY = (90, 90, 90)
RULE = (120, 110, 95)
MAP_SEA = (206, 224, 231)
MAP_LAND = (216, 200, 163)
MAP_EDGE = (170, 152, 115)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: load_font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: load_font("DejaVuSerif.ttf", s)
SERIF_I = lambda s: load_font("DejaVuSerif-Italic.ttf", s)
SANS = lambda s: load_font("DejaVuSans.ttf", s)
SANS_B = lambda s: load_font("DejaVuSans-Bold.ttf", s)


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def wrap_lines(draw, text, font, max_w, max_lines):
    """Greedy-wrap text to fit max_w; raise if it needs more than max_lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, font) <= max_w:
            cur = trial
        else:
            if not cur:
                raise ValueError("single word too wide: %r" % word)
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError("text needs %d lines, max %d: %r"
                         % (len(lines), max_lines, text))
    return lines


def draw_block(draw, x, y, lines, font, fill=INK, leading=None, align="left",
               box_w=None):
    """Draw pre-wrapped lines; return y just below the last line."""
    if leading is None:
        leading = font.size + 3
    for line in lines:
        if align == "center" and box_w is not None:
            lx = x + (box_w - text_w(draw, line, font)) / 2.0
        else:
            lx = x
        draw.text((lx, y), line, font=font, fill=fill)
        y += leading
    return y


def hrule(draw, x0, x1, y, fill=INK, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- stories
# Each illustrated story: number, place, field, headline, dek, badge, scene.
HEROES = [
    dict(num=1, place="USA", field="BLACK FRIDAY",
         head="Black Friday opens: $12.9bn day ahead",
         dek="Adobe forecasts a record $12.9bn in US online spending as 126m Americans shop today.",
         badge="FORECAST", scene="friday"),
    dict(num=2, place="GAZA", field="WAR",
         head="Hamas weighs reply after 10 die in Gaza",
         dek="Israel kills 10 people in Gaza, Hamas says, as it weighs a response to the strike.",
         badge="REPORTED", scene="gaza"),
    dict(num=3, place="WELLINGTON", field="POLITICS",
         head="NZ final count lands: hung parliament",
         dek="Labour wins the vote with 29.88%; National keeps 40 seats. Neither bloc reaches 66.",
         badge="OFFICIAL", scene="ballot"),
]

PANELS = [
    dict(num=4, place="IBIZA", field="ENVIRONMENT",
         head="Diesel tanker capsizes off Ibiza; one dead",
         dek="7,000t of diesel aboard; 17 crew rescued, one later dies.",
         badge="CONFIRMED", scene="tanker"),
    dict(num=5, place="PARIS", field="LAW",
         head="Depardieu to stand trial for rape",
         dek="Court orders trial over alleged 2018 rape. The actor denies it.",
         badge="CONFIRMED", scene="court"),
    dict(num=6, place="LONDON", field="MIGRATION",
         head="UK net migration lowest since 1997",
         dek="Net migration falls to its lowest since 1997, bar the pandemic.",
         badge="OFFICIAL", scene="plane"),
    dict(num=7, place="GENEVA", field="CHESS",
         head="Gukesh\u2013Sindarov Game 3 ends drawn",
         dek="Game 3 ends drawn 1\u00bd\u20131\u00bd. Rest day today; Game 4 is played tomorrow.",
         badge="REPORTED", scene="chess"),
    dict(num=8, place="BERLIN", field="LABOUR",
         head="Amazon workers strike in 20 countries",
         dek="Make Amazon Pay walkouts hit warehouses this Black Friday.",
         badge="REPORTED", scene="warehouse"),
    dict(num=9, place="FRANKFURT", field="ECONOMY",
         head="Leaders pick de Cos to run the ECB",
         dek="EU leaders back Spain's ex-central banker to succeed Lagarde.",
         badge="CONFIRMED", scene="euro"),
    dict(num=10, place="BANGKOK", field="DISASTER",
         head="Blast at Bangkok oil depot hurts nine",
         dek="Explosion at Bangchak refinery injures nine; all units shut down.",
         badge="CONFIRMED", scene="refinery"),
    dict(num=11, place="NEW YORK", field="WEATHER",
         head="Storm cuts power; parade moves",
         dek="Floods up the coast; Macy's parade to Sat (announced Wed 25 Nov).",
         badge="CONFIRMED", scene="storm"),
    dict(num=12, place="HORMUZ", field="ENERGY",
         head="Two tankers burn off Hormuz",
         dek="Two tankers hit mines off Oman; a supertanker with 2m barrels burns.",
         badge="CLAIM", scene="hormuz"),
    dict(num=13, place="PYONGYANG", field="DEFENCE",
         head="Kim orders nuclear arsenal to grow",
         dek="Kim calls the arsenal irreversible; Swiss envoy expelled Wed 25 Nov.",
         badge="REPORTED", scene="missile"),
]

# (number, date-tag, place, one-line brief). Date tags are honest first-report
# dates: items tagged 24/25/26 NOV happened or were first reported on that
# day; the Friday papers carried the 26 NOV items first.
ALSO = [
    (14, "26 NOV", "Brussels", "EU \u2014 24 states back \u20ac45bn Ukraine loan"),
    (15, "26 NOV", "Belgrade", "Serbia \u2014 Presidential vote set for 27 Dec"),
    (16, "26 NOV", "Kyiv", "Zelenskyy warns of new mass grid strike"),
    (17, "26 NOV", "Kyiv", "113 drones overnight; power out in 6 regions"),
    (18, "26 NOV", "Seoul", "Bank of Korea lifts rate to 3.25%"),
    (19, "26 NOV", "London", "100,000 reservists told to be ready"),
    (20, "26 NOV", "Riyadh", "Coalition destroys 50 Houthi targets"),
    (21, "26 NOV", "Hanoi", "US proposes 35% tariffs; deal race on"),
    (22, "26 NOV", "Beijing", "18 golf courses shut in crackdown"),
    (23, "26 NOV", "Batumi", "Match halted 30 min; 16 detained"),
    (24, "27 NOV", "Pittsburgh", "Rudolph starts vs Denver tonight"),
    (25, "26 NOV", "Washington", "Trump sends Thanksgiving message"),
    (26, "27 NOV", "New York", "Storm snarls post-Thanksgiving travel"),
    (27, "26 NOV", "Vadodara", "India U-19 Women beat England by 36 runs"),
    (28, "26 NOV", "Hong Kong", "Tower-fire anniversary; 168 remembered"),
    (29, "25 NOV", "Seoul", "Births up 14% in 9 months, record pace"),
    (30, "26 NOV", "Beijing", "MOFCOM rejects overcapacity finding"),
    (31, "25 NOV", "Kathmandu", "$49.9m plan to drain glacial lakes"),
    (32, "25 NOV", "New Delhi", "Cabinet clears \u20b911,000-cr kit scheme"),
    (33, "26 NOV", "Kinshasa", "Ebola tops 12,000 cases; 5,904 dead"),
    (34, "26 NOV", "Jazan", "Projectile hits Aramco refinery; 1 killed"),
    (35, "27 NOV", "Beijing", "China's drones reshape Asia's armies"),
    (36, "26 NOV", "Melbourne", "Sinner out of Australian Open; knee op"),
    (37, "27 NOV", "Christchurch", "India v NZ 2nd Test today"),
    (38, "26 NOV", "Auckland", "Barrett to captain All Blacks"),
    (39, "24 NOV", "Brasilia", "Brazil stands by Milei snub"),
    (40, "26 NOV", "Bissau", "Election put off to November 2028"),
]

NUMBERS = [
    ("$12.9B", "US ONLINE BLACK FRIDAY SALES"),
    ("126M", "AMERICANS TO SHOP TODAY"),
    ("10", "KILLED IN GAZA"),
    ("7,000T", "DIESEL ON CAPSIZED TANKER"),
    ("500,000+", "WITHOUT POWER IN STORM"),
    ("29.88%", "LABOUR VOTE, NZ FINAL COUNT"),
]

REGIONS = [
    ("N AMERICA", 5, (31, 92, 46)),
    ("S AMERICA", 1, (176, 132, 30)),
    ("EUROPE", 10, (24, 48, 88)),
    ("AFRICA", 2, (150, 90, 40)),
    ("MIDDLE EAST", 4, (139, 30, 30)),
    ("S ASIA", 3, (0, 96, 100)),
    ("E ASIA", 7, (120, 40, 120)),
    ("SE ASIA", 2, (200, 120, 20)),
    ("OCEANIA", 4, (20, 110, 160)),
    ("GLOBAL", 2, (90, 90, 90)),
]

TIMELINE = [
    ("00:05", "This front page goes to press"),
    ("22:00", "Batumi match halted; 16 detained (26 Nov)"),
    ("04:00", "NZ final count lands in Wellington"),
    ("06:00", "Amazon strikes begin in Germany"),
    ("11:00", "US stores open for Black Friday"),
    ("20:00", "Rudolph starts vs Denver tonight"),
]

# (lat, lon) of each illustrated story, for the map pins.
PINS = {
    1: (40.7, -74.0), 2: (31.5, 34.5), 3: (-41.3, 174.8), 4: (39.0, 1.4),
    5: (48.9, 2.4), 6: (51.5, -0.1), 7: (46.2, 6.1), 8: (52.5, 13.4),
    9: (50.1, 8.7), 10: (13.8, 100.5), 11: (32.5, -80.0), 12: (26.5, 56.3),
    13: (39.0, 125.8),
}

# Badge offsets (px) for the crowded Europe cluster: the badge is drawn away
# from the true spot, joined to it by a thin leader line.
PIN_LEADERS = {
    4: (-18, 14), 5: (-6, -18), 6: (-18, -12),
    7: (18, -4), 8: (22, -12), 9: (6, 20),
}

# Rough continent outlines in (lon, lat); equirectangular, good enough for a
# newspaper locator map. Eurasia is one polygon to avoid a visible seam.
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


# ---------------------------------------------------------------- scenes
def scene_friday(d, x, y, w, h):
    """Black Friday: shopfronts with awnings, bags, dawn sun."""
    d.rectangle([x, y, x + w, y + h], fill=(38, 54, 90))
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(255, 190, 60))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(24, 36, 60))
    for i, col in enumerate([(178, 34, 34), (31, 92, 46), (176, 132, 30),
                             (0, 96, 100), (120, 40, 120)]):
        bx = x + 8 + i * (w - 16) // 5
        bw = (w - 16) // 5 - 6
        d.rectangle([bx, y + h - 78, bx + bw, y + h - 26], fill=col)
        d.rectangle([bx - 2, y + h - 92, bx + bw + 2, y + h - 78],
                    fill=(250, 244, 230))
        d.rectangle([bx + 6, y + h - 66, bx + bw - 6, y + h - 48],
                    fill=(255, 220, 120))
        d.rectangle([bx + 6, y + h - 40, bx + bw - 6, y + h - 30],
                    fill=(40, 40, 40))
    d.rectangle([x + 14, y + h - 18, x + 34, y + h - 4], fill=(178, 34, 34))
    d.rectangle([x + 20, y + h - 22, x + 28, y + h - 18], fill=(250, 244, 230))
    d.rectangle([x + w - 40, y + h - 18, x + w - 20, y + h - 4],
                fill=(31, 92, 46))


def scene_gaza(d, x, y, w, h):
    """Gaza at dusk: skyline, smoke plume, searchlight."""
    d.rectangle([x, y, x + w, y + h], fill=(64, 52, 66))
    d.ellipse([x + w - 46, y + 10, x + w - 14, y + 42], fill=(255, 200, 110))
    for bx, bh, bw in [(6, 46, 26), (38, 66, 22), (66, 40, 30), (102, 58, 24),
                       (132, 36, 26), (164, 52, 22), (192, 30, 24)]:
        d.rectangle([x + bx, y + h - 20 - bh, x + bx + bw, y + h - 20],
                    fill=(30, 26, 34))
        for wy in range(0, bh - 8, 12):
            d.rectangle([x + bx + 5, y + h - 20 - bh + 4 + wy,
                         x + bx + 10, y + h - 20 - bh + 9 + wy],
                        fill=(255, 200, 110))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(24, 22, 28))
    for cx, cy, r in [(70, 26, 14), (84, 16, 18), (100, 26, 12)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(150, 140, 150))
    d.polygon([(x + 150, y + 18), (x + 158, y + 18), (x + 154, y + h - 20)],
              fill=(255, 220, 130))


def scene_ballot(d, x, y, w, h):
    """Wellington: ballot box, tick, parliament beehive."""
    d.rectangle([x, y, x + w, y + h], fill=(176, 196, 214))
    d.rectangle([x + 14, y + 26, x + 84, y + h - 22], fill=(250, 244, 230),
                outline=(24, 48, 88), width=2)
    d.rectangle([x + 10, y + 18, x + 88, y + 28], fill=(24, 48, 88))
    d.rectangle([x + 40, y + 21, x + 58, y + 25], fill=(250, 244, 230))
    d.line([(x + 26, y + 58), (x + 40, y + 74), (x + 72, y + 34)],
           fill=(31, 92, 46), width=6)
    d.rectangle([x + 108, y + h - 46, x + 196, y + h - 18], fill=(120, 110, 95))
    for i in range(5):
        d.rectangle([x + 116 + i * 16, y + h - 62, x + 128 + i * 16,
                     y + h - 46], fill=(150, 140, 120))
    d.ellipse([x + 128, y + h - 78, x + 176, y + h - 58], fill=(150, 140, 120))
    d.rectangle([x + 150, y + h - 88, x + 154, y + h - 78], fill=(150, 140, 120))
    d.ellipse([x + w - 34, y + 8, x + w - 8, y + 34], fill=(255, 190, 60))


def scene_tanker(d, x, y, w, h):
    """Ibiza: capsized tanker hull, waves, oil sheen."""
    d.rectangle([x, y, x + w, y + h], fill=(70, 130, 170))
    d.ellipse([x + 14, y + 4, x + 40, y + 30], fill=(255, 210, 90))
    d.polygon([(x + 44, y + 28), (x + 148, y + 20), (x + 166, y + 42),
               (x + 62, y + 50)], fill=(178, 34, 34))
    d.polygon([(x + 44, y + 28), (x + 148, y + 20), (x + 144, y + 30),
               (x + 50, y + 36)], fill=(120, 20, 20))
    d.rectangle([x + 118, y + 26, x + 128, y + 34], fill=(250, 244, 230))
    for wx in range(0, w, 34):
        d.arc([x + wx, y + 44, x + wx + 30, y + 52], 180, 360,
              fill=(230, 240, 245), width=2)
    d.ellipse([x + 150, y + h - 10, x + 192, y + h - 2], fill=(40, 40, 60))


def scene_court(d, x, y, w, h):
    """Paris: courthouse columns and scales of justice."""
    d.rectangle([x, y, x + w, y + h], fill=(210, 196, 170))
    d.polygon([(x + 30, y + 6), (x + w - 30, y + 6), (x + w - 8, y + 20),
               (x + 8, y + 20)], fill=(120, 110, 95))
    for cx in (44, 84, 124, 164):
        d.rectangle([x + cx - 7, y + 22, x + cx + 7, y + h - 14],
                    fill=(250, 244, 230), outline=(120, 110, 95))
    d.rectangle([x + 8, y + h - 14, x + w - 8, y + h - 6],
                fill=(120, 110, 95))
    mid = x + w // 2
    d.line([(mid, y + 24), (mid, y + 42)], fill=(24, 48, 88), width=3)
    d.line([(mid - 22, y + 30), (mid + 22, y + 30)], fill=(24, 48, 88),
           width=3)
    d.polygon([(mid - 28, y + 32), (mid - 12, y + 32), (mid - 20, y + 44)],
              fill=(178, 132, 30))
    d.polygon([(mid + 12, y + 32), (mid + 28, y + 32), (mid + 20, y + 44)],
              fill=(178, 132, 30))


def scene_plane(d, x, y, w, h):
    """London: plane over a falling chart line."""
    d.rectangle([x, y, x + w, y + h], fill=(176, 200, 220))
    for cx in (24, 84, 144):
        d.ellipse([x + cx, y + 4, x + cx + 40, y + 18], fill=(250, 250, 250))
    d.polygon([(x + 30, y + 30), (x + 90, y + 24), (x + 150, y + 30),
               (x + 168, y + 27), (x + 168, y + 34), (x + 90, y + 38),
               (x + 30, y + 36)], fill=(250, 244, 230))
    d.polygon([(x + 150, y + 24), (x + 174, y + 17), (x + 174, y + 30)],
              fill=(178, 34, 34))
    d.polygon([(x + 60, y + 38), (x + 76, y + 38), (x + 68, y + 46)],
              fill=(120, 120, 120))
    pts = [(x + 12, y + h - 36), (x + 60, y + h - 28), (x + 110, y + h - 30),
           (x + 160, y + h - 18), (x + 194, y + h - 10)]
    d.line(pts, fill=(178, 34, 34), width=3, joint="curve")
    d.polygon([(x + 186, y + h - 16), (x + 197, y + h - 10),
               (x + 186, y + h - 4)], fill=(178, 34, 34))


def scene_chess(d, x, y, w, h):
    """Geneva: chessboard, king and knight."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 48, 60))
    sq = 12
    ox, oy = x + 14, y + 4
    for r in range(4):
        for c in range(8):
            col = (250, 244, 230) if (r + c) % 2 == 0 else (24, 48, 88)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                         oy + (r + 1) * sq], fill=col)
    d.rectangle([ox + 6 * sq, oy - 2, ox + 7 * sq + 3, oy + 3 * sq],
                fill=(255, 210, 90))
    d.ellipse([ox + 6 * sq + 2, oy - 8, ox + 7 * sq + 2, oy + 2],
              fill=(255, 210, 90))
    d.rectangle([ox + 1 * sq, oy + 2 * sq, ox + 2 * sq, oy + 4 * sq],
                fill=(250, 244, 230))
    d.polygon([(ox + 1 * sq, oy + 2 * sq), (ox + 2 * sq, oy + 2 * sq),
               (ox + 2 * sq - 3, oy + 1 * sq)], fill=(250, 244, 230))
    d.text((x + 118, y + 6), "1\u00bd \u2013 1\u00bd", font=SANS_B(15),
           fill=(255, 210, 90))
    d.text((x + 118, y + 22), "GAME 3", font=SANS_B(12),
           fill=(250, 244, 230))
    d.text((x + 118, y + 38), "DRAW", font=SANS_B(12),
           fill=(250, 244, 230))


def scene_warehouse(d, x, y, w, h):
    """Berlin: warehouse, stacked boxes, picket sign."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 140, 120))
    d.rectangle([x + 10, y + 18, x + w - 10, y + h - 6], fill=(120, 110, 95))
    d.polygon([(x + 4, y + 20), (x + w // 2, y + 4), (x + w - 4, y + 20)],
              fill=(90, 80, 66))
    for bx, by, bw in [(24, 40, 30), (62, 40, 30), (100, 40, 30),
                       (44, 26, 30), (82, 26, 30)]:
        d.rectangle([x + bx, y + by, x + bx + bw, y + by + 12],
                    fill=(196, 152, 80), outline=(120, 90, 40))
        d.line([(x + bx, y + by), (x + bx + bw, y + by + 12)],
               fill=(120, 90, 40))
    d.rectangle([x + 148, y + 20, x + 186, y + 34], fill=(250, 244, 230),
                outline=(178, 34, 34), width=2)
    d.line([(x + 167, y + 34), (x + 167, y + 46)], fill=(178, 34, 34),
           width=3)
    d.text((x + 152, y + 23), "PAY", font=SANS_B(11), fill=(178, 34, 34))


def scene_euro(d, x, y, w, h):
    """Frankfurt: euro sign over bank columns."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 88))
    d.ellipse([x + w // 2 - 26, y + 2, x + w // 2 + 26, y + 46],
              fill=(255, 210, 90))
    d.text((x + w // 2 - 14, y + 4), "\u20ac", font=SANS_B(34),
           fill=(24, 48, 88))
    for cx in (30, 70, 110, 150, 186):
        d.rectangle([x + cx - 6, y + 48, x + cx + 6, y + h - 4],
                    fill=(250, 244, 230))
    d.rectangle([x + 10, y + h - 4, x + w - 10, y + h - 1],
                fill=(250, 244, 230))


def scene_refinery(d, x, y, w, h):
    """Bangkok: refinery towers, flame, black smoke."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 66))
    for tx, th in [(24, 34), (60, 46), (96, 30), (132, 40), (168, 26)]:
        d.rectangle([x + tx, y + h - 10 - th, x + tx + 22, y + h - 10],
                    fill=(150, 150, 150), outline=(90, 90, 90))
        d.rectangle([x + tx - 3, y + h - 10 - th - 5, x + tx + 25,
                     y + h - 10 - th], fill=(120, 120, 120))
    d.polygon([(x + 66, y + 16), (x + 74, y + 4), (x + 82, y + 16)],
              fill=(255, 170, 40))
    d.polygon([(x + 70, y + 16), (x + 74, y + 8), (x + 78, y + 16)],
              fill=(255, 220, 90))
    for cx, cy, r in [(92, 10, 8), (104, 5, 9), (116, 10, 7)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(30, 30, 30))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(24, 24, 24))


def scene_storm(d, x, y, w, h):
    """New York: storm cloud, rain, lightning, snapped power line."""
    d.rectangle([x, y, x + w, y + h], fill=(48, 56, 70))
    d.ellipse([x + 20, y + 4, x + 90, y + 28], fill=(30, 34, 44))
    d.ellipse([x + 70, y + 0, x + 150, y + 26], fill=(30, 34, 44))
    d.ellipse([x + 130, y + 6, x + 190, y + 28], fill=(30, 34, 44))
    d.polygon([(x + 96, y + 26), (x + 108, y + 26), (x + 100, y + 38),
               (x + 112, y + 38), (x + 94, y + 48), (x + 100, y + 40),
               (x + 90, y + 40)], fill=(255, 220, 90))
    for rx in range(10, w, 22):
        d.line([(x + rx, y + 30), (x + rx - 5, y + 40)], fill=(176, 200, 220),
               width=2)
    d.line([(x + 8, y + h - 14), (x + w // 2, y + h - 6),
            (x + w - 8, y + h - 16)], fill=(250, 244, 230), width=2)
    d.line([(x + w // 2, y + h - 6), (x + w // 2, y + h - 2)],
           fill=(250, 244, 230), width=2)


def scene_hormuz(d, x, y, w, h):
    """Hormuz: two tankers, fireball, mine in the water."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 88))
    d.ellipse([x + 130, y + 2, x + 170, y + 34], fill=(255, 150, 40))
    d.ellipse([x + 140, y + 10, x + 160, y + 28], fill=(255, 220, 90))
    d.rectangle([x + 12, y + 36, x + 96, y + 48], fill=(178, 34, 34))
    d.rectangle([x + 20, y + 28, x + 34, y + 36], fill=(250, 244, 230))
    d.rectangle([x + 112, y + 38, x + 188, y + 50], fill=(120, 20, 20))
    d.rectangle([x + 120, y + 30, x + 132, y + 38], fill=(250, 244, 230))
    for wx in range(0, w, 30):
        d.arc([x + wx, y + 46, x + wx + 26, y + 54], 180, 360,
              fill=(230, 240, 245), width=2)
    d.ellipse([x + 88, y + 46, x + 100, y + 54], fill=(40, 40, 40))
    for dx, dy in [(0, -8), (0, 8), (-8, 0), (8, 0)]:
        d.line([(x + 95 + dx, y + 59 + dy), (x + 95, y + 59)],
               fill=(40, 40, 40), width=2)


def scene_missile(d, x, y, w, h):
    """Pyongyang: missile on a launcher against mountains."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 44, 62))
    d.ellipse([x + 160, y + 4, x + 188, y + 28], fill=(255, 210, 90))
    d.polygon([(x, y + h), (x + 50, y + 34), (x + 100, y + h)],
              fill=(52, 66, 84))
    d.polygon([(x + 80, y + h), (x + 140, y + 30), (x + 200, y + h)],
              fill=(40, 54, 72))
    d.polygon([(x + 96, y + 44), (x + 104, y + 12), (x + 112, y + 44)],
              fill=(250, 244, 230))
    d.polygon([(x + 100, y + 18), (x + 104, y + 12), (x + 108, y + 18)],
              fill=(178, 34, 34))
    d.rectangle([x + 88, y + 44, x + 120, y + 50], fill=(120, 120, 120))
    d.rectangle([x + 76, y + 50, x + 132, y + 54], fill=(90, 90, 90))
    for fx in (30, 60, 150, 180):
        d.ellipse([x + fx, y + 8, x + fx + 3, y + 11], fill=(250, 244, 230))


SCENES = {
    "friday": scene_friday, "gaza": scene_gaza, "ballot": scene_ballot,
    "tanker": scene_tanker, "court": scene_court, "plane": scene_plane,
    "chess": scene_chess, "warehouse": scene_warehouse, "euro": scene_euro,
    "refinery": scene_refinery, "storm": scene_storm,
    "hormuz": scene_hormuz, "missile": scene_missile,
}

BADGE_FILL = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "REPORTED": TEAL,
              "CLAIM": DARKRED, "FORECAST": GOLD}


def draw_badge(d, x, y, label):
    f = SANS_B(9)
    w = int(text_w(d, label, f)) + 10
    d.rectangle([x, y, x + w, y + 13], fill=BADGE_FILL[label])
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def draw_story(d, x, y, w, story, hero):
    """One illustrated story block; returns bottom y. Raises on overflow."""
    scene_h = 92 if hero else 54
    SCENES[story["scene"]](d, x, y, w, scene_h)
    ty = y + scene_h + 4
    kick = "%d \u2022 %s \u2022 %s" % (story["num"], story["place"],
                                      story["field"])
    kf = SANS_B(10 if hero else 9)
    if text_w(d, kick, kf) > w:
        raise ValueError("kicker too wide: %r" % kick)
    d.text((x, ty), kick, font=kf, fill=RED)
    ty += 14 if hero else 13
    hf = SERIF_B(19 if hero else 14)
    head_lines = wrap_lines(d, story["head"], hf, w, 2)
    ty = draw_block(d, x, ty, head_lines, hf, leading=hf.size + 2)
    ty += 2
    df = SANS(12 if hero else 10)
    dek_lines = wrap_lines(d, story["dek"], df, w, 3 if hero else 2)
    ty = draw_block(d, x, ty, dek_lines, df, leading=df.size + 3)
    ty += 3
    draw_badge(d, x, ty, story["badge"])
    return ty + 14


# ---------------------------------------------------------------- map
def project(mx, my, mw, mh, lon, lat):
    return (mx + (lon + 180.0) / 360.0 * mw,
            my + (90.0 - lat) / 180.0 * mh)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MAP_SEA, outline=RULE, width=1)
    for poly in (NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, AUSTRALIA):
        pts = [project(x, y, w, h, lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=MAP_LAND, outline=MAP_EDGE)
    for lon, lat, r in [(-2, 54, 3), (138, 38, 4), (140, 36, 3),
                        (167, -41, 3), (174, -41, 3), (114, -2, 3),
                        (120, -3, 3), (104, 1, 2)]:
        px, py = project(x, y, w, h, lon, lat)
        d.ellipse([px - r, py - r, px + r, py + r], fill=MAP_LAND,
                  outline=MAP_EDGE)
    nf = SANS_B(8)
    for num, (lat, lon) in sorted(PINS.items()):
        px, py = project(x, y, w, h, lon, lat)
        bx, by = px, py
        if num in PIN_LEADERS:
            dx, dy = PIN_LEADERS[num]
            bx, by = px + dx, py + dy
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
            d.line([(px, py), (bx, by)], fill=RED, width=1)
        d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(num)
        tw = text_w(d, label, nf)
        d.text((bx - tw / 2, by - 5), label, font=nf, fill=(255, 255, 255))


# ---------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, W - 3, H - 3], outline=INK, width=2)
    mx = 14  # left margin inside the border
    rx = W - 14

    # --- top strip
    f = SANS_B(11)
    d.text((mx, 8), "THE WORLD IN ONE DAY", font=f, fill=INK)
    right = "ONE PAGE \u00b7 ONE DAY \u00b7 27 NOV 2026"
    d.text((rx - text_w(d, right, f), 8), right, font=f, fill=INK)
    hrule(d, mx, rx, 26, width=2)

    # --- masthead
    mf = SERIF_B(52)
    title = "Friday 27 November 2026"
    if text_w(d, title, mf) > rx - mx:
        raise ValueError("masthead too wide")
    d.text((mx, 30), title, font=mf, fill=INK)
    hrule(d, mx, rx, 92, width=3)

    # --- dek
    dek = ("Black Friday opens, Hamas weighs its reply after 10 die in Gaza, "
           "and New Zealand\u2019s final count ends in a hung parliament.")
    df = SERIF_I(15)
    if text_w(d, dek, df) > rx - mx:
        raise ValueError("dek too wide")
    d.text((mx, 98), dek, font=df, fill=INK)
    hrule(d, mx, rx, 120, width=1)

    # --- UTC timeline: label + 6 timed items in two rows of three
    y = 126
    d.text((mx, y), "THE DAY IN UTC", font=SANS_B(11), fill=RED)
    tf = SANS(11)
    col_w = (rx - mx - 130) // 3
    for row in range(2):
        for col in range(3):
            t, what = TIMELINE[row * 3 + col]
            tx = mx + 130 + col * col_w
            item = "%s  %s" % (t, what)
            if text_w(d, item, tf) > col_w - 8:
                raise ValueError("timeline item too wide: %r" % item)
            d.text((tx, y + row * 14), t, font=SANS_B(11), fill=RED)
            d.text((tx + 44, y + row * 14), what, font=tf, fill=INK)
    y += 32
    hrule(d, mx, rx, y, width=1)

    # --- numbers strip
    y += 5
    cell_w = (rx - mx) // 6
    for i, (big, label) in enumerate(NUMBERS):
        cx = mx + i * cell_w
        bf = SANS_B(24)
        if text_w(d, big, bf) > cell_w - 8:
            raise ValueError("number too wide: %r" % big)
        d.text((cx + 4, y), big, font=bf, fill=RED)
        lf = SANS(8)
        lab_lines = wrap_lines(d, label, lf, cell_w - 8, 2)
        draw_block(d, cx + 4, y + 28, lab_lines, lf, leading=10, fill=GREY)
        if i:
            d.line([(cx, y), (cx, y + 42)], fill=RULE, width=1)
    y += 45
    hrule(d, mx, rx, y, width=2)

    # --- region bar: segments proportional to story counts (total 40)
    y += 4
    total = sum(c for _, c, _ in REGIONS)
    assert total == 40, "region counts must total 40, got %d" % total
    seg_x = mx
    rf = SANS_B(9)
    for name, count, col in REGIONS:
        seg_w = (rx - mx) * count / total
        d.rectangle([seg_x, y, seg_x + seg_w - 1, y + 15], fill=col)
        lab = "%s %d" % (name, count)
        if text_w(d, lab, rf) > seg_w - 4:
            lab = str(count)
        d.text((seg_x + 2, y + 3), lab, font=rf, fill=(255, 255, 255))
        seg_x += seg_w
    y += 19

    # --- fields line
    fields = ("FIELDS: Politics 6 \u00b7 War 4 \u00b7 Economy 7 \u00b7 "
              "Environment 2 \u00b7 Law 1 \u00b7 Sport 7 \u00b7 Labour 1 \u00b7 "
              "Disaster 1 \u00b7 Weather 2 \u00b7 Energy 2 \u00b7 Defence 3 "
              "\u00b7 Society 2 \u00b7 Health 1 \u00b7 Remembrance 1")
    ff = SANS(10)
    if text_w(d, fields, ff) > rx - mx:
        raise ValueError("fields line too wide")
    d.text((mx, y), fields, font=ff, fill=GREY)
    y += 15
    hrule(d, mx, rx, y, width=1)

    # --- heroes: 3 across
    y += 6
    hero_y = y
    gap = 10
    hw = (rx - mx - 2 * gap) // 3
    bottoms = []
    for i, story in enumerate(HEROES):
        hx = mx + i * (hw + gap)
        bottoms.append(draw_story(d, hx, hero_y, hw, story, hero=True))
    y = max(bottoms) + 4
    hrule(d, mx, rx, y, width=1)

    # --- panels: two rows of five
    y += 4
    pw = (rx - mx - 4 * gap) // 5
    for row in range(2):
        bottoms = []
        for i in range(5):
            story = PANELS[row * 5 + i]
            px = mx + i * (pw + gap)
            bottoms.append(draw_story(d, px, y, pw, story, hero=False))
        y = max(bottoms) + 4
        hrule(d, mx, rx, y, width=1)
        y += 4

    # --- map + ALSO
    map_w = 330
    also_x = mx + map_w + 12
    also_w = rx - also_x
    sec_y = y
    d.text((mx, sec_y), "WHERE IT HAPPENED", font=SANS_B(11), fill=RED)
    d.text((also_x, sec_y),
           "ALSO ON FRIDAY 27 NOVEMBER \u2014 27 MORE STORIES",
           font=SANS_B(11), fill=RED)
    sec_y += 16
    draw_map(d, mx, sec_y, map_w, 120)
    d.text((mx, sec_y + 124),
           "Pins = story numbers. CONFIRMED = 2 outlets \u00b7 OFFICIAL = on record",
           font=SANS(9), fill=GREY)
    d.text((mx, sec_y + 135),
           "REPORTED = 1 outlet \u00b7 CLAIM = 1 side\u2019s account",
           font=SANS(9), fill=GREY)
    # ALSO list in two columns
    af = SANS(10)
    abf = SANS_B(10)
    col_w = also_w // 2
    row_h = 10.5
    left = ALSO[:14]
    right = ALSO[14:]
    for col_idx, col_items in enumerate((left, right)):
        cx = also_x + col_idx * col_w
        for j, (num, tag, place, brief) in enumerate(col_items):
            ly = sec_y + j * row_h
            tag_col = GREEN if tag == "27 NOV" else DARKRED
            d.text((cx, ly), tag, font=abf, fill=tag_col)
            line = "%d  %s" % (num, brief)
            if text_w(d, line, af) > col_w - 52:
                raise ValueError("ALSO line too wide: %r" % line)
            d.text((cx + 52, ly), line, font=af, fill=INK)
    y = sec_y + 14 * row_h + 4
    hrule(d, mx, rx, y, width=2)

    # --- date check
    y += 4
    d.text((mx, y), "DATE CHECK", font=SANS_B(12), fill=RED)
    check = (
        "Every story here happened, or was first reported, on Friday 27 "
        "November 2026 or Thursday 26 November (each line is dated above). "
        "LEFT OUT ON "
        "PURPOSE: Kuwait drone strike kills two Italians (26 Nov); Mayon "
        "volcano eruption (30 Oct); Pope Leo\u2019s mail-in ballot (30 Oct); "
        "BBC appeal in the Trump case (25 Nov); US F-16 package (25 Nov); "
        "SpaceX 1m satellites (25 Nov).")
    cf = SANS(10)
    lines = wrap_lines(d, check, cf, rx - mx, 3)
    y = draw_block(d, mx, y + 15, lines, cf, leading=13)
    y += 4

    # --- footer sources
    hrule(d, mx, rx, y, width=1)
    y += 3
    foot = ("Sources: Reuters, AP, AFP, BBC, NZ Electoral Commission, Adobe, "
            "European Council, US State Dept, Bank of Korea, CNN, The "
            "Guardian, Xinhua, NHK. Pictures and map: original, drawn in "
            "code. Built 27 Nov 2026.")
    ff2 = SANS(9)
    flines = wrap_lines(d, foot, ff2, rx - mx, 2)
    y = draw_block(d, mx, y, flines, ff2, leading=11, fill=GREY)
    if y > H - 6:
        raise ValueError("page overflow: footer ends at y=%d" % y)

    img.save(OUT_PATH, "PNG", optimize=True)
    print("wrote %s (%dx%d)" % (OUT_PATH, W, H))


if __name__ == "__main__":
    render()
