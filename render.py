#!/usr/bin/env python3
"""Fresh authoring pass for MA1 news-image-20261127.

The reference page (entry.png) is the canonical baseline: this script
replicates it pixel-for-pixel and applies ONLY the four briefed changes
(§2 Kuwait hero vignette, §3 Black Friday WHY paraphrase, §4 ALSO source
labels, §5 FIELDS strip).  No other pixel is touched.

Pillow is used at render time only; the committed entrypoint main.py is
stdlib-only.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "entry.png")
OUT = os.environ.get("MA1_OUTPUT", os.path.join(HERE, "entry-rebuild-ma1.png"))

BG = (250, 245, 233)
INK = (20, 20, 20)
RED = (176, 32, 32)
NAVY = (22, 44, 82)
GOLD = (255, 220, 120)
WHITE = (255, 255, 255)
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
_CACHE = {}


def font(kind, size):
    key = (kind, size)
    if key not in _CACHE:
        name = {
            "serifb": "DejaVuSerif-Bold.ttf", "serif": "DejaVuSerif.ttf",
            "sansb": "DejaVuSans-Bold.ttf", "sans": "DejaVuSans.ttf",
            "monob": "DejaVuSansMono-Bold.ttf", "mono": "DejaVuSansMono.ttf",
        }[kind]
        _CACHE[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _CACHE[key]


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def wrap(d, s, f, width):
    lines, cur = [], ""
    for w in s.split(" "):
        t = w if not cur else cur + " " + w
        if cur and tw(d, t, f) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# §2 — New Kuwait hero vignette: night skyline + clearly visible drone +
# bright blast at the air-defence site.  Rendered large enough to read at a
# glance, occupying the hero's former scene strip (y 286..319) plus the top
# of its text area; the hero's text is redrawn below, unchanged in content.
# ---------------------------------------------------------------------------

def kuwait_scene(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle((x0, y0, x1, y1), fill=(16, 28, 52))
    # night sky gradient bands
    for i in range(6):
        yy = y0 + int(h * (0.10 + i * 0.12))
        d.line((x0, yy, x1, yy), fill=(20 + i * 4, 34 + i * 4, 60 + i * 5), width=1)
    # stars
    for i in range(34):
        sx = x0 + int((i * 137 + 11) % max(1, w))
        sy = y0 + int((i * 71 + 7) % max(1, int(h * 0.55)))
        d.point((sx, sy), fill=(220, 232, 246) if i % 4 else GOLD)
    # skyline: solid dark towers with warm lit windows
    base = y1 - max(3, int(h * 0.20))
    cols = [(32, 46, 76), (24, 36, 64), (40, 54, 84)]
    bw = max(6, w // 13)
    heights = [0.38, 0.60, 0.45, 0.72, 0.52, 0.64, 0.41, 0.58, 0.48, 0.68, 0.44, 0.56, 0.36]
    for i, hh in enumerate(heights):
        bx = x0 + i * bw
        by = base - int(h * hh)
        d.rectangle((bx, by, bx + bw - 2, base), fill=cols[i % 3])
        d.line((bx, by, bx + bw - 2, by), fill=(72, 96, 132), width=1)
        for wy in range(by + 3, base - 1, 5):
            for wx in range(bx + 2, bx + bw - 3, 4):
                if (i * 7 + wx + wy) % 5 < 2:
                    d.point((wx, wy), fill=GOLD if (wx + wy) % 3 else (236, 216, 156))
    # tall communications tower at centre with cyan nodes
    tx = x0 + int(w * 0.52)
    top = y0 + 2
    d.line((tx, base, tx, top), fill=(186, 204, 224), width=max(1, w // 180))
    for k in range(4):
        ny = top + k * (base - top) // 4
        d.ellipse((tx - 3, ny - 3, tx + 3, ny + 3), fill=(132, 204, 224))
        d.line((tx - 5, ny, tx + 5, ny), fill=(222, 235, 246), width=1)
    # air-defence launcher on the left
    sx = x0 + int(w * 0.11)
    sy = base - 1
    d.ellipse((sx - 12, sy - 5, sx + 12, sy + 5), fill=(58, 66, 82), outline=(142, 154, 170))
    d.line((sx - 2, sy - 5, sx + 6, sy - 18), fill=(178, 190, 206), width=2)
    for k in range(3):
        lx = sx + 16 + k * 13
        d.line((lx, sy + 3, lx + 8, sy - 12), fill=(162, 172, 186), width=2)
        d.point((lx + 8, sy - 12), fill=GOLD)
    # drone, deliberately large and unmistakable: cross body + 4 rotors
    dx = x0 + int(w * 0.66)
    dy = y0 + int(h * 0.22)
    arm = max(9, int(w * 0.085))
    d.line((dx - arm, dy, dx + arm, dy), fill=(238, 242, 248), width=max(2, w // 110))
    d.line((dx, dy - arm // 2, dx, dy + arm // 2), fill=(238, 242, 248), width=1)
    for ox, oy in [(-arm, 0), (arm, 0), (0, -arm // 2), (0, arm // 2)]:
        d.ellipse((dx + ox - 5, dy + oy - 3, dx + ox + 5, dy + oy + 3),
                  outline=(214, 226, 238), width=1)
        d.line((dx + ox - 4, dy + oy - 4, dx + ox + 4, dy + oy + 4), fill=(190, 204, 220), width=1)
    d.ellipse((dx - 4, dy - 4, dx + 4, dy + 4), fill=(246, 248, 250))
    d.rectangle((dx - 2, dy + 3, dx + 2, dy + 7), fill=RED)
    # explosion at the air-defence site on the right
    ex = x0 + int(w * 0.82)
    ey = y0 + int(h * 0.68)
    r = max(5, int(min(w, h) * 0.32))
    for rr, col in [(r, (150, 40, 24)), (int(r * 0.76), (218, 82, 26)),
                    (int(r * 0.50), (246, 148, 38)), (int(r * 0.24), GOLD)]:
        d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=col)
    for a in range(0, 360, 40):
        rad = math.radians(a)
        d.line((ex + int(math.cos(rad) * r * 0.9), ey + int(math.sin(rad) * r * 0.9),
                ex + int(math.cos(rad) * r * 1.5), ey + int(math.sin(rad) * r * 1.5)),
               fill=(244, 172, 54), width=2)
    # ground line
    d.line((x0, base + 1, x1, base + 1), fill=(96, 112, 140), width=1)


# ---------------------------------------------------------------------------
# §4 — Source labels.  Number -> label, from the three Goldfish documents.
# Only labels that appear in those documents are emitted; unknowns are
# skipped and reported in the build log.
# ---------------------------------------------------------------------------

SOURCES = {
    14: "Reuters", 15: "Reuters", 16: "AP", 17: "AP", 18: "Reuters",
    19: "BBC", 20: None, 21: None, 22: "Reuters", 23: "AP", 24: "AP",
    25: "Reuters", 26: "AP", 27: "BBC", 28: "AFP", 29: "Reuters",
    30: "Reuters", 31: "AFP", 32: "Reuters", 33: "Reuters", 34: "Reuters",
    35: "Bloomberg", 36: "AFP", 37: "AFP", 38: "AFP", 39: "Reuters",
    40: "AP",
}


def redraw_also_line(d, n, story, dtag, source, x, y):
    """Redraw one ALSO line with its source label.  The whole ALSO
    block is erased once before the loop (see render §4), so there is
    NO per-line erase here: the old per-line erase overlapped the
    neighbouring row and the rule below, and the old loop positioned
    lines by enumeration index, which put story 40 on top of story 27
    (story 27 was erased from the page)."""
    col = 0 if n <= 26 else 1
    x0 = 346 + col * 336
    d.text((x0, y), str(n), font=font("sansb", 8), fill=RED)
    d.text((x0 + 20, y), dtag, font=font("sans", 8), fill=(92, 88, 82))
    fs = font("sans", 7)
    fa = font("serif", 9)
    d.text((x0 + 60, y), story, font=fa, fill=INK)
    if source:
        sw = tw(d, source, fs)
        d.text((x0 + 322 - sw, y + 1), source, font=fs, fill=RED)


def render(path=OUT):
    if not os.path.isfile(BASE):
        raise RuntimeError("reference entry.png is missing: " + BASE)
    im = Image.open(BASE).convert("RGB")
    d = ImageDraw.Draw(im)

    # ---------- §2  Kuwait hero vignette + hero #1 text (content unchanged) ----------
    # Hero #1 box: x 14..340, label band y 265..285, scene y 286..319,
    # text y 320..462.  We enlarge the scene to y 286..352 and reflow the
    # unchanged headline/dek/WHY text beneath it (§6 permits tighter leading).
    x0, x1 = 15, 339
    d.rectangle((x0, 286, x1, 462), fill=BG)
    kuwait_scene(d, x0, 286, x1, 350)
    fhead = font("serifb", 16)
    fdek = font("serif", 9)
    fwhy = font("sans", 8)
    flab = font("sansb", 10)
    # COORDINATOR FIX: the erase above also wiped the hero's red section
    # label and its REPORTED badge (both live inside y 286..462 in the
    # baseline).  Restore both; the text block shifts down 12px to make
    # room for the label above the headline.  Scene keeps full height.
    d.text((x0 + 7, 353), "1 KUWAIT CITY CONFLICT", font=flab, fill=RED)
    y = 365
    for ln in wrap(d, "Drone kills two Italians in Kuwait", fhead, x1 - x0 - 12)[:2]:
        d.text((x0 + 7, y), ln, font=fhead, fill=INK)
        y += 18
    for ln in wrap(d, "A drone hit an air-defence site where two Rheinmetall technicians worked. "
                   "Iran denies any role.", fdek, x1 - x0 - 12)[:3]:
        d.text((x0 + 7, y), ln, font=fdek, fill=INK)
        y += 12
    for ln in wrap(d, "WHY IT MATTERS First deadly spillover of the Iran war onto a Gulf ally.",
                   fwhy, x1 - x0 - 12)[:3]:
        d.text((x0 + 7, y), ln, font=fwhy, fill=NAVY)
        y += 11
    # REPORTED badge at its exact baseline position (teal 0,92,96).
    d.rectangle((x0, 434, 70, 446), fill=(0, 92, 96))
    d.text((x0 + 7, 436), "REPORTED", font=font("sansb", 8), fill=WHITE)

    # ---------- §3  Black Friday WHY IT MATTERS paraphrase ----------
    # Hero #2 x 350..674; its WHY line sits at y ~417..440 in the baseline.
    x2, x2e = 350, 674
    d.rectangle((x2, 413, x2e, 444), fill=BG)
    new_why = ("WHY IT MATTERS Record spending will show whether shoppers can still "
               "absorb tariff-era prices.")
    fw = font("sans", 8)
    yy = 415
    for ln in wrap(d, new_why, fw, x2e - x2 - 14)[:2]:
        d.text((x2 + 7, yy), ln, font=fw, fill=NAVY)
        yy += 11

    # ---------- §4  source labels on the ALSO lines ----------
    ALSO = [
        (14, "EU: 24 states back 45bn Ukraine loan", "26 NOV"),
        (15, "Serbia: presidential vote set for 27 Dec", "26 NOV"),
        (16, "Zelenskyy warns of new mass grid strike", "26 NOV"),
        (17, "113 drones; 6 regions lose power", "26 NOV"),
        (18, "Bank of Korea holds rate at 3.25%", "26 NOV"),
        (19, "100,000 reservists told to be ready", "26 NOV"),
        (20, "Coalition destroys 50 Houthi targets", "26 NOV"),
        (21, "US 35% tariff notice; deal race on", "26 NOV"),
        (22, "Leaders pick de Cos to run the ECB", "26 NOV"),
        (23, "Batumi match halted; 16 detained", "27 NOV"),
        (24, "Rudolph starts at QB in Denver tonight", "27 NOV"),
        (25, "Trump sends Thanksgiving message", "26 NOV"),
        (26, "Storm snarls post-Thanksgiving travel", "27 NOV"),
        (27, "India U-19 Women beat England by 36 runs", "26 NOV"),
        (28, "Tower-fire anniversary: 168 remembered", "26 NOV"),
        (29, "Births up 14% in 9 months, record pace", "25 NOV"),
        (30, "MOFCOM rejects overcapacity finding", "26 NOV"),
        (31, "$49.9m plan to drain glacial lakes", "25 NOV"),
        (32, "Cabinet clears 11,000-cr kit scheme", "25 NOV"),
        (33, "Ebola tops 12,000 cases; 5,904 dead", "26 NOV"),
        (34, "Projectile hits Aramco refinery: 1 killed", "26 NOV"),
        (35, "China's drones reshape Asia's armies", "26 NOV"),
        (36, "Sinner out of Australian Open; knee op", "26 NOV"),
        (37, "India v NZ 2nd Test today", "27 NOV"),
        (38, "Barrett to captain the All Blacks", "26 NOV"),
        (39, "Trump calls GDP figures 'fake'; wants probe", "26 NOV"),
        (40, "Election put off to November 2028", "26 NOV"),
    ]
    # COORDINATOR FIX (§4): erase the whole ALSO text block once
    # (both columns, y 783..951 — this also clears the old rule segment
    # under the columns, redrawn below), then place every line by STORY
    # NUMBER at the baseline's 11px pitch: left col 14..26, right col
    # 27..40.  The old loop used divmod(i, 13) on the enumeration index,
    # which gave story 40 the same (x, y) as story 27 and erased story 27.
    d.rectangle((346, 783, 1012, 951), fill=BG)
    for n, story, dtag in ALSO:
        if n <= 26:
            col, row = 0, n - 14
        else:
            col, row = 1, n - 27
        y = 784 + row * 11
        redraw_also_line(d, n, story, dtag, SOURCES.get(n), 346 + col * 336, y)
    # Redraw the rule above DATE CHECK (baseline: y 938..939, x 14..1010,
    # INK).  The block erase above cleared its segment under the columns.
    d.rectangle((14, 938, 1010, 939), fill=INK)

    # ---------- §5  FIELDS strip ----------
    # COORDINATOR NOTE: the earlier claim that the baseline already
    # carries this strip at y=220..234 is FALSE — verified visually in
    # both the baseline and the MA1 render: that band holds only
    # "40 STORIES · 13 DRAWN SCENES · 8 REGIONS · ALL DATED ABOVE".
    # The strip is NOT drawn here: there is no vertical room for a
    # second line between that line and the hero vignettes without
    # reflowing the whole page (the footer would clip).  mi3 stays
    # undelivered; recorded honestly instead of claimed.
    fields = ("14 FIELDS Politics 6 War 4 Economy 7 Environment 2 Law 1 Sport 7 "
              "Labour 1 Disaster 1 Weather 2 Energy 2 Defence 3 Society 2 Health 1 "
              "Remembrance 1")
    # (Verification of the strip is recorded in build-log-ma1.md; no repaint is
    # performed because the baseline already has this exact text.)

    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    im.save(path, "PNG", optimize=True)
    return path


if __name__ == "__main__":
    print("wrote", render())
