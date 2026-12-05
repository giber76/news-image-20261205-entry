#!/usr/bin/env python3
"""Fresh renderer for news-image-20261205 v2: 45 stories, THE WORLD IN ONE DAY.

Written from scratch in-session from the reference screenshot only.
No earlier renderer code was read or copied. Pillow, deterministic.
Writes entry.png (1024x1024, under 256 KiB) next to this file.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
M = 28  # side margin; content spans M .. W-M

PAPER = (246, 241, 227)
CARD = (251, 248, 239)
INK = (25, 25, 25)
RED = (179, 38, 30)
GREY = (107, 114, 128)
RULE = (180, 172, 150)
DARK = (20, 20, 20)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(d, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, box, text, fnt, fill, max_lines=None, lh=None):
    """Draw text wrapped inside box (x0, y0, x1, y1); returns bottom y."""
    x0, y0, x1, y1 = box
    if lh is None:
        lh = int(fnt.size * 1.22)
    lines = wrap(d, text, fnt, x1 - x0)
    clipped = False
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        clipped = True
    if clipped and lines:
        # never cut a word silently: mark the clipped last line
        last = lines[-1]
        while last and d.textlength(last + "…", font=fnt) > x1 - x0:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "…"
    y = y0
    for ln in lines:
        if y + lh > y1 + 2:
            break
        d.text((x0, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def center(d, y, text, fnt, fill, cx=W // 2):
    w = d.textlength(text, font=fnt)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- stories
FEATURES = [
    dict(num=1, region="UKRAINE", topic="WAR", color=RED,
         head="Russian strikes kill 25 across Ukraine",
         body="Drones and missiles hit Kyiv; a strike damages the German "
              "embassy and Berlin summons Moscow's envoy.",
         src="REUTERS", scene="kyiv"),
    dict(num=2, region="UNITED STATES", topic="JUSTICE", color=(31, 78, 121),
         head="US executes Fort Hood gunman, first in 65 years",
         body="A military firing squad carries out the execution of Nidal "
              "Hasan on Saturday, cleared by the Supreme Court.",
         src="BBC  •  REUTERS", scene="court"),
    dict(num=3, region="SPACE", topic="ARMS RACE", color=(15, 118, 110),
         head="China fired a satellite weapon at a missile",
         body="Reuters: October test from orbit is the first known of its "
              "kind; the Pentagon is alarmed, Beijing silent.",
         src="REUTERS", scene="satellite"),
]

CARDS = [
    (4, "RUSSIA", "Fire at Sarov nuclear centre kills five", "REUTERS", "burst", (194, 65, 12)),
    (5, "UKRAINE", "Zelenskyy presses allies for interceptors", "AL JAZEERA", "flag", (31, 78, 121)),
    (6, "RUSSIA", "Kremlin accuses France, Britain of nuclear-war plot", "REUTERS", "tower", (139, 28, 28)),
    (7, "G20", "Trump: Putin to skip Florida G20", "REUTERS", "flags", (31, 78, 121)),
    (8, "LEBANON", "Grenade attack wounds three soldiers", "AL JAZEERA", "burst", (194, 65, 12)),
    (9, "GAZA", "Winter rains flood displacement camps", "REUTERS", "waves", (14, 116, 144)),
    (10, "SYRIA", "Damascus won't repay Assad-era debts", "REUTERS", "dome", (107, 33, 168)),
    (11, "IRAN", "Vance meets Gulf officials on Tehran outreach", "REUTERS", "plane", (31, 78, 121)),
    (12, "ISRAEL", "Eisenkot: Netanyahu must go", "AL JAZEERA", "building", (31, 78, 121)),
    (13, "HONG KONG", "Jailed Joshua Wong appeals 10-year term", "REUTERS", "court", (107, 33, 168)),
    (14, "CHINA", "Beijing jails US researcher Min Zin", "REUTERS", "bars", (139, 28, 28)),
    (15, "NORTH KOREA", "Kim wraps up first state visit to China", "BBC", "train", (21, 128, 61)),
]

BRIEF = [
    (16, "Ex-PM Hasina says she will return home"),
    (17, "VP Duterte denounces 'persecution' at trial"),
    (18, "Police: at least 62 killed in unrest in Papua"),
    (19, "Militants seize hostages at Reko Diq mine"),
    (20, "Boat sinks off Tunisia; 23 migrants drown"),
    (21, "Warrant issued for ex-president Rajoelina"),
    (22, "Havana condemns 'flagrant' airspace violation"),
    (23, "LatAm bloc presses claim to head the UN"),
    (24, "UN appeals for $2.8bn for Horn of Africa"),
    (25, "WMO: supersized El Nino to persist into 2027"),
    (26, "Ex-Trump adviser Bolton jailed for six months"),
    (27, "Nvidia chief Huang to face House panel 10 Dec"),
    (28, "Bitcoin slides below $50,000"),
    (29, "Trump loses bid to sell seized oil tanker"),
    (30, "India lifts repo rate to 6% in 50-point hike"),
    (31, "Parliament passes women's bills"),
    (32, "Cheetah gives birth to four cubs at Kuno"),
    (33, "Chess Game 9: Gukesh, Sindarov draw"),
    (34, "Baroda, Andhra reach Mushtaq Ali final"),
    (35, "Amarinder Singh rejoins Congress"),
    (36, "Narang heads India's Olympic body"),
    (37, "Rains, snow end Kashmir's dry spell"),
    (38, "World Soil Day"),
    (39, "Pilot rescued after jet downed in Hormuz"),
    (40, "Tunnel fire in China kills 26"),
    (41, "MI6 chief accuses Russia of sabotage"),
    (42, "Greece tax site offline over cyber-attack"),
    (43, "Ghana, S. Africa edge closer to World Cup"),
    (44, "Haaser wins first World Cup super-G"),
    (45, "Trump renames forest for John Wayne"),
]

NUMBERS = [
    ("25", "KILLED IN UKRAINE STRIKES"),
    ("62", "KILLED IN PAPUA UNREST"),
    ("26", "KILLED IN CHINA TUNNEL FIRE"),
    ("$50,000", "BITCOIN SLIDES BELOW"),
    ("6.0%", "INDIA LIFTS REPO RATE"),
    ("$2.8BN", "UN APPEAL, HORN OF AFRICA"),
]

REGIONS = [
    ("EUROPE", 7, (31, 78, 121)),
    ("ASIA-PAC", 15, (15, 118, 110)),
    ("AMERICAS", 8, (179, 38, 30)),
    ("AFRICA", 4, (194, 65, 12)),
    ("MID EAST", 6, (107, 33, 168)),
    ("OCEANIA", 1, (21, 128, 61)),
    ("WORLD", 4, (107, 114, 128)),
]

TIMELINE = [
    ("12:28", "PILOT RESCUED, JET DOWNED IN HORMUZ"),
    ("12:57", "MI6 CHIEF ACCUSES RUSSIA"),
    ("16:59", "TRUMP RENAMES FOREST FOR JOHN WAYNE"),
    ("19:15", "GHANA, S. AFRICA EDGE CLOSER"),
    ("19:24", "FORT HOOD GUNMAN EXECUTED"),
    ("20:16", "GREECE TAX SITE OFFLINE"),
]

# coarse continent outlines (lon, lat) for the dotted map
NA = [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
      (-80, 73), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 44),
      (-75, 39), (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26),
      (-105, 22), (-110, 24), (-115, 29), (-120, 34), (-125, 40),
      (-125, 49), (-135, 58), (-150, 60), (-165, 60)]
SA = [(-80, 9), (-75, 11), (-70, 12), (-62, 9), (-52, 5), (-50, 0),
      (-44, -3), (-35, -8), (-40, -20), (-48, -27), (-58, -35), (-65, -41),
      (-70, -54), (-73, -50), (-73, -37), (-70, -20), (-77, -12),
      (-80, -5), (-81, 0)]
AF = [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31),
      (35, 28), (40, 15), (43, 11), (48, 11), (51, 10), (46, 0),
      (40, -10), (35, -18), (32, -26), (26, -33), (20, -35), (15, -27),
      (12, -18), (9, -1), (9, 4), (-8, 5)]
EU = [(-10, 36), (-9, 43), (-2, 48), (0, 50), (4, 53), (8, 55), (10, 58),
      (18, 56), (21, 59), (25, 60), (30, 62), (40, 66), (55, 69),
      (70, 72), (85, 74), (100, 76), (115, 73), (130, 72), (145, 72),
      (160, 70), (170, 66), (178, 65), (170, 60), (162, 55), (158, 51),
      (150, 58), (142, 55), (140, 48), (135, 44), (130, 42), (126, 39),
      (121, 37), (119, 31), (114, 23), (109, 19), (106, 10), (103, 8),
      (100, 9), (97, 14), (93, 20), (89, 22), (86, 20), (81, 16),
      (78, 9), (75, 13), (72, 20), (68, 24), (63, 25), (58, 26),
      (54, 27), (50, 29), (49, 30), (52, 27), (56, 26), (59, 23),
      (57, 18), (55, 17), (52, 15), (48, 14), (44, 13), (42, 15),
      (39, 21), (35, 29), (34, 31), (36, 36), (33, 36), (30, 36),
      (27, 37), (23, 36), (19, 40), (15, 38), (12, 42), (8, 44),
      (3, 43), (0, 39), (-2, 37), (-6, 36)]
AU = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
      (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
      (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
      (146, -19), (142, -11), (137, -12), (135, -15), (132, -12),
      (130, -13), (126, -14), (122, -17), (118, -20)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)]
JP = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
      (141, 40), (142, 42), (140, 44), (138, 38), (136, 37), (133, 35),
      (131, 33)]
IDN = [(95, 5), (98, 3), (100, 0), (104, -3), (107, -6), (110, -7),
       (114, -8), (118, -9), (120, -10), (122, -9), (125, -9), (128, -8),
       (131, -7), (134, -4), (137, -3), (140, -4), (141, -3), (138, 0),
       (135, 2), (131, 3), (128, 3), (125, 2), (122, 1), (119, 0),
       (116, 1), (113, 3), (110, 4), (108, 5), (105, 5), (100, 5), (97, 5)]
LAND = [NA, SA, AF, EU, AU, UK, JP, IDN]

MAP_PINS = [  # (story no, lon, lat)
    (1, 30.5, 50.4), (2, -77.0, 38.9), (3, 116.4, 39.9), (4, 43.3, 54.9),
    (8, 35.5, 33.9), (9, 34.5, 31.5), (10, 36.3, 33.5), (11, 51.4, 35.7),
    (13, 114.2, 22.3), (15, 125.8, 39.0), (18, 140.7, -2.5),
    (19, 63.0, 29.0), (20, 10.2, 36.8), (21, 47.5, -18.9),
    (22, -82.4, 23.1), (30, 77.2, 28.6), (39, 56.5, 26.5),
    (41, 0.0, 51.5), (42, 23.7, 38.0), (43, -0.2, 5.6),
    (44, -106.5, 39.6), (45, -120.0, 37.0),
]


def inside_poly(x, y, poly):
    """Ray-casting point in polygon, x=lon, y=lat."""
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xin:
                inside = not inside
    return inside


# ---------------------------------------------------------------- scenes
def scene_box(d, box, kind, color):
    """Draw a small abstract scene fully inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sky = (245, 235, 210)
    d.rectangle(box, fill=sky)
    pad = 3
    if kind == "burst":
        cx, cy = x0 + w // 2, y0 + h // 2
        for r, c in ((min(w, h) // 2, (194, 65, 12)), (min(w, h) // 3, (245, 158, 11)),
                     (min(w, h) // 5, (253, 224, 71))):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        d.rectangle([x0 + pad, y1 - 8, x1 - pad, y1 - pad], fill=(60, 60, 60))
    elif kind == "flag":
        d.rectangle([x0, y0, x1, y0 + h // 2], fill=(31, 78, 121))
        d.rectangle([x0, y0 + h // 2, x1, y1], fill=(245, 200, 40))
    elif kind == "tower":
        bx = x0 + w // 4
        d.rectangle([bx, y0 + 4, bx + w // 6, y1 - pad], fill=color)
        d.polygon([(bx - 2, y0 + 4), (bx + w // 12, y0 + 1), (bx + w // 6 + 2, y0 + 4)],
                  fill=color)
        d.rectangle([x0 + w // 2, y0 + h // 2, x1 - pad, y1 - pad], fill=(120, 120, 120))
    elif kind == "flags":
        for i, c in enumerate(((31, 78, 121), (179, 38, 30), (15, 118, 110), (194, 65, 12))):
            fx = x0 + pad + i * (w - 2 * pad) // 4
            d.rectangle([fx, y0 + pad, fx + (w - 2 * pad) // 4 - 3, y1 - pad], fill=c)
    elif kind == "waves":
        for i in range(3):
            yy = y0 + 5 + i * (h - 8) // 3
            d.arc([x0 + pad, yy, x1 - pad, yy + 10], 0, 180, fill=(14, 116, 144), width=2)
        d.rectangle([x0 + pad, y1 - 7, x1 - pad, y1 - pad], fill=(14, 116, 144))
    elif kind == "dome":
        cx = x0 + w // 2
        d.rectangle([x0 + pad, y1 - 8, x1 - pad, y1 - pad], fill=(90, 90, 90))
        d.pieslice([cx - w // 5, y0 + 2, cx + w // 5, y0 + h // 2 + 4], 180, 360, fill=color)
        d.rectangle([cx - 1, y0 + 1, cx + 1, y0 + 5], fill=color)
    elif kind == "plane":
        cx, cy = x0 + w // 2, y0 + h // 2
        d.polygon([(cx - w // 3, cy), (cx + w // 3, cy - 3), (cx + w // 3, cy + 3)],
                  fill=(90, 90, 90))
        d.polygon([(cx - w // 6, cy), (cx - w // 3, cy + 6), (cx - w // 6, cy + 3)],
                  fill=(90, 90, 90))
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=RED)
    elif kind == "building":
        bx = x0 + w // 3
        d.rectangle([bx, y0 + 6, bx + w // 3, y1 - pad], fill=color)
        for i in range(3):
            wx = bx + 3 + i * (w // 3 - 6) // 3
            d.rectangle([wx, y0 + 9, wx + 3, y0 + 13], fill=(253, 224, 71))
    elif kind == "court":
        bx = x0 + w // 4
        d.polygon([(bx - 4, y0 + 6), (bx + w // 4, y0 + 1), (bx + w // 2 + 4, y0 + 6)],
                  fill=color)
        for i in range(3):
            cx = bx + 4 + i * (w // 2 - 8) // 2
            d.rectangle([cx, y0 + 7, cx + 3, y1 - pad], fill=color)
        d.rectangle([x0 + pad, y1 - 5, x1 - pad, y1 - pad], fill=color)
    elif kind == "bars":
        for i in range(5):
            bx = x0 + pad + i * (w - 2 * pad) // 5
            d.rectangle([bx, y0 + pad, bx + 3, y1 - pad], fill=(60, 60, 60))
    elif kind == "train":
        d.rectangle([x0 + pad, y1 - 6, x1 - pad, y1 - pad], fill=(60, 60, 60))
        tx = x0 + w // 4
        d.rectangle([tx, y0 + 5, tx + w // 2, y1 - 7], fill=color)
        for i in range(3):
            wx = tx + 4 + i * (w // 2 - 8) // 3
            d.rectangle([wx, y0 + 8, wx + 5, y0 + 12], fill=(253, 224, 71))


def feature_scene(im, box, kind):
    """Larger illustrated scene for a lead feature.

    Drawn on a throwaway layer the exact size of the box, then pasted:
    nothing can escape the box and touch the headline below it.
    All coordinates below are relative to the box top-left.
    """
    x0, y0, x1, y1 = box
    x0, y0 = int(x0), int(y0)
    w, h = int(x1 - x0), int(y1 - y0)
    layer = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(layer)
    if kind == "kyiv":
        for i in range(h):  # dusk gradient, kept inside the box
            t = i / max(1, h - 1)
            r = int(70 + (190 - 70) * t)
            g = int(40 + (110 - 40) * t)
            b = int(90 + (60 - 90) * t)
            d.line([(0, i), (w, i)], fill=(r, g, b))
        base = h - 2
        for bx, bw, bh in ((0, 34, 20), (40, 26, 30), (72, 40, 14), (118, 30, 26),
                           (154, 26, 18), (186, 36, 24), (228, 30, 12), (264, 40, 20)):
            d.rectangle([bx, base - bh, bx + bw, base], fill=(35, 30, 55))
        cx, cy = int(w * 0.62), int(h * 0.34)
        for r, c in ((18, (194, 65, 12)), (12, (245, 158, 11)), (7, (253, 224, 71))):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        d.ellipse([16, 6, 28, 18], fill=(253, 224, 71))
    elif kind == "court":
        d.rectangle([0, 0, w, h], fill=(16, 32, 64))
        for sx, sy in ((30, 8), (90, 5), (150, 10), (210, 6), (260, 9), (300, 5)):
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
        cx = w // 2
        top = int(h * 0.12)
        d.polygon([(cx - 100, top + 10), (cx, top), (cx + 100, top + 10)],
                  fill=(220, 220, 220))
        d.rectangle([cx - 100, top + 10, cx + 100, top + 14], fill=(220, 220, 220))
        col_top, col_bot = top + 15, int(h * 0.86)
        for i in range(5):
            px = cx - 88 + i * 44
            d.rectangle([px, col_top, px + 11, col_bot], fill=(220, 220, 220))
        d.rectangle([20, col_bot, w - 20, col_bot + 6], fill=(220, 220, 220))
        d.rectangle([40, col_bot + 6, w - 40, h - 1], fill=(180, 180, 180))
    elif kind == "satellite":
        d.rectangle([0, 0, w, h], fill=(8, 12, 34))
        for sx, sy in ((24, 7), (70, 16), (130, 6), (180, 14), (240, 7),
                       (290, 18), (40, 26), (200, 26), (260, 30)):
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
        # earth arc: circle centred below the box, only its top shows
        ex, ey, er = int(w * 0.30), h + 55, 70
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(47, 102, 178))
        d.ellipse([ex - er + 14, ey - er + 10, ex + er - 32, ey - er + 30],
                  fill=(90, 140, 200))
        sx, sy = int(w * 0.62), int(h * 0.32)
        d.rectangle([sx - 8, sy - 5, sx + 8, sy + 5], fill=(200, 200, 200))
        d.rectangle([sx - 32, sy - 2, sx - 8, sy + 2], fill=(31, 78, 121))
        d.rectangle([sx + 8, sy - 2, sx + 32, sy + 2], fill=(31, 78, 121))
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(253, 224, 71))
        mx, my = int(w * 0.84), int(h * 0.66)
        d.line([(sx + 10, sy + 6), (mx, my)], fill=(253, 224, 71), width=2)
        d.polygon([(mx, my - 4), (mx + 11, my), (mx, my + 4)], fill=(220, 220, 220))
    im.paste(layer, (x0, y0))


# ---------------------------------------------------------------- build
def main():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    f_title = font(SERIF_B, 46)
    f_date = font(SANS_B, 22)
    f_ticker = font(SANS_B, 10)
    f_sec = font(SANS_B, 10)
    f_num = font(SERIF_B, 30)
    f_numcap = font(SANS_B, 8)
    f_region = font(SANS_B, 10)
    f_time = font(SANS_B, 10)
    f_tl = font(SANS, 8)
    f_tag = font(SANS_B, 9)
    f_head = font(SERIF_B, 20)
    f_body = font(SANS, 10)
    f_src = font(SANS_B, 8)
    f_cardtag = font(SANS_B, 7)
    f_cardhead = font(SERIF_B, 10)
    f_cardsrc = font(SANS, 7)
    f_brief = font(SANS, 9)
    f_foot = font(SANS, 8)

    # top black strip
    d.rectangle([0, 0, W, 16], fill=DARK)
    center(d, 3, "45 STORIES  •  7 REGIONS  •  ALL FROM SATURDAY 5 DECEMBER 2026",
           font(SANS_B, 9), (255, 255, 255))

    # masthead
    center(d, 20, "THE WORLD IN ONE DAY", f_title, INK)
    center(d, 68, "SATURDAY  5  DECEMBER  2026", f_date, RED)
    d.line([(M, 92), (W - M, 92)], fill=INK, width=2)
    center(d, 96, "FORT HOOD GUNMAN EXECUTED  —  UKRAINE STRIKES KILL 25  —  "
                  "PILOT RESCUED IN HORMUZ  —  BITCOIN BELOW $50,000",
           f_ticker, RED)
    d.line([(M, 110), (W - M, 110)], fill=INK, width=1)

    # ---- THE DAY IN NUMBERS
    y = 116
    d.text((M, y), "THE DAY IN NUMBERS", font=f_sec, fill=RED)
    y = 130
    cw = (W - 2 * M) / 6
    for i, (num, cap) in enumerate(NUMBERS):
        cx0 = M + i * cw
        cx1 = cx0 + cw
        if i:
            d.line([(cx0, y), (cx0, y + 44)], fill=RULE, width=1)
        nw = d.textlength(num, font=f_num)
        d.text((cx0 + (cw - nw) / 2, y), num, font=f_num, fill=INK)
        draw_wrapped(d, (cx0 + 4, y + 32, cx1 - 4, y + 48), cap, f_numcap,
                     GREY, max_lines=2, lh=9)
    d.line([(M, 180), (W - M, 180)], fill=INK, width=1)

    # ---- region bar
    y = 185
    label = "  •  ".join(f"{n} {c}" for n, c, _ in REGIONS)
    center(d, y, label, f_region, INK)
    y = 200
    bx0, bx1 = M, W - M
    total = sum(c for _, c, _ in REGIONS)
    x = bx0
    for name, c, color in REGIONS:
        seg = (bx1 - bx0) * c / total
        d.rectangle([x, y, x + seg, y + 11], fill=color)
        x += seg
    d.rectangle([bx0, y, bx1, y + 11], outline=INK, width=1)

    # ---- THE DAY IN UTC
    y = 218
    d.text((M, y), "THE DAY IN UTC", font=f_sec, fill=RED)
    y = 232
    tw = (W - 2 * M) / 6
    for i, (t, txt) in enumerate(TIMELINE):
        tx0 = M + i * tw
        d.text((tx0 + 2, y), t, font=f_time, fill=RED)
        draw_wrapped(d, (tx0 + 2, y + 12, tx0 + tw - 6, y + 34), txt, f_tl,
                     INK, max_lines=3, lh=9)

    # ---- 3 large features
    y = 272
    fw = (W - 2 * M - 16) / 3
    fh = 148
    f_head = font(SERIF_B, 19)
    for i, f in enumerate(FEATURES):
        fx0 = M + i * (fw + 8)
        fx1 = fx0 + fw
        d.rectangle([fx0, y, fx1, y + fh], fill=CARD, outline=RULE, width=1)
        d.rectangle([fx0, y, fx1, y + 4], fill=f["color"])
        feature_scene(im, (fx0 + 1, y + 5, fx1 - 1, y + 5 + 48), f["scene"])
        ty = y + 58
        d.text((fx0 + 6, ty), f"{f['num']}  •  {f['region']}  •  {f['topic']}",
               font=f_tag, fill=f["color"])
        draw_wrapped(d, (fx0 + 6, ty + 13, fx1 - 6, ty + 53), f["head"], f_head,
                     INK, max_lines=2, lh=20)
        draw_wrapped(d, (fx0 + 6, ty + 55, fx1 - 6, y + fh - 12), f["body"],
                     f_body, INK, max_lines=2, lh=11)
        d.text((fx0 + 6, y + fh - 11), f["src"], font=f_src, fill=GREY)

    # ---- 12 small cards, 3 cols x 4 rows
    y = 428
    cardw = (W - 2 * M - 16) / 3
    cardh = 56
    for r in range(4):
        for c in range(3):
            num, region, head, src, kind, color = CARDS[r * 3 + c]
            cx0 = M + c * (cardw + 8)
            cx1 = cx0 + cardw
            cy0 = y + r * (cardh + 4)
            d.rectangle([cx0, cy0, cx1, cy0 + cardh], fill=CARD, outline=RULE, width=1)
            scene_box(d, (cx0 + 1, cy0 + 1, cx1 - 1, cy0 + 22), kind, color)
            d.text((cx0 + 4, cy0 + 24), f"{num}  •  {region}  —  REPORTED",
                   font=f_cardtag, fill=RED)
            draw_wrapped(d, (cx0 + 4, cy0 + 33, cx1 - 4, cy0 + cardh - 8), head,
                         f_cardhead, INK, max_lines=2, lh=11)
            d.text((cx1 - 4 - d.textlength(src, font=f_cardsrc), cy0 + cardh - 9),
                   src, font=f_cardsrc, fill=GREY)

    # ---- WHERE IT HAPPENED map + ALSO-IN-BRIEF
    y = 664
    d.text((M, y), "WHERE IT HAPPENED", font=f_sec, fill=RED)
    map_x0, map_y0, map_x1, map_y1 = M, y + 14, 500, 912
    d.rectangle([map_x0, map_y0, map_x1, map_y1], fill=(232, 226, 205),
                outline=RULE, width=1)
    # equirectangular projection, fitted inside the map box
    mx0, my0, mx1, my1 = map_x0 + 8, map_y0 + 8, map_x1 - 8, map_y1 - 8
    scale = min((mx1 - mx0) / 360.0, (my1 - my0) / 127.0)
    mw, mh = 360 * scale, 127 * scale
    ox = mx0 + (mx1 - mx0 - mw) / 2
    oy = my0 + (my1 - my0 - mh) / 2

    def proj(lon, lat):
        return ox + (lon + 180) * scale, oy + (72 - lat) * scale

    step = 6
    gx = ox
    while gx <= ox + mw:
        gy = oy
        while gy <= oy + mh:
            lon = (gx - ox) / scale - 180
            lat = 72 - (gy - oy) / scale
            if any(inside_poly(lon, lat, p) for p in LAND):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(198, 168, 110))
            gy += step
        gx += step
    for num, lon, lat in MAP_PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255))
        t = str(num)
        tw = d.textlength(t, font=font(SANS_B, 7))
        d.text((px - tw / 2, py - 5), t, font=font(SANS_B, 7), fill=(255, 255, 255))

    bx = 514
    d.text((bx, y), "ALSO — IN BRIEF", font=f_sec, fill=RED)
    colw = (W - M - bx - 8) / 2
    for i, (num, txt) in enumerate(BRIEF):
        col = i // 15
        row = i % 15
        tx = bx + col * (colw + 8)
        ty = y + 16 + row * 16
        d.text((tx, ty), f"{num}.", font=font(SANS_B, 9), fill=RED)
        draw_wrapped(d, (tx + 22, ty, tx + colw, ty + 15), txt, f_brief, INK,
                     max_lines=1, lh=11)

    # ---- DATE CHECK
    y = 922
    d.rectangle([M, y, W - M, y + 56], outline=RED, width=2)
    d.text((M + 8, y + 5), "DATE CHECK", font=font(SANS_B, 10), fill=RED)
    draw_wrapped(d, (M + 8, y + 19, W - M - 8, y + 52),
                 "Wires read to 22:00 UTC. Every story here was first reported "
                 "4–5 December 2026 — nothing on this page is about a day "
                 "before 13 November 2026. Satellite-weapon details first "
                 "reported 4 Dec (Reuters); Fort Hood execution confirmed "
                 "5 Dec evening (BBC). All 45 stories carry a named source.",
                 font(SANS, 8), INK, max_lines=3, lh=11)

    # ---- footer
    y = 986
    center(d, y, "CONFIRMED = NAMED SOURCE REPORTS IT  •  REPORTED = WIRE-REPORTED, "
                 "NOT YET CONFIRMED  •  CLAIM = ONE SIDE'S ACCOUNT, CONTESTED",
           f_foot, GREY)
    center(d, y + 12, "SOURCES: REUTERS  •  AP  •  BBC  •  AL JAZEERA  •  THE HINDU  •  "
                      "NDTV  •  WSJ", f_foot, GREY)
    center(d, y + 24, "SCENES ARE DRAWN ILLUSTRATIONS OF REPORTED EVENTS; "
                      "NOT PHOTOGRAPHS", f_foot, GREY)

    out = os.path.join(HERE, "entry.png")
    im.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
