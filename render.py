#!/usr/bin/env python3
"""Render the 5 December 2026 world-news front page, 1024x1024 PNG.

Written fresh for news-image-20261205 in this session. Layout, written
from scratch: masthead with the date, three lead panels with drawn
pictograms, a 4x8 grid of brief stories, an "also today" ticker and a
sources footer. Every story was reported on 5 December 2026 (or, for
the space-weapon lead, first reported 4 December and carried in the
day's round-ups). Nothing is copied from any earlier day's renderer.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
INK = (20, 20, 20)
GREY = (96, 94, 88)
RED = (158, 24, 30)
BLUE = (24, 62, 120)
TEAL = (16, 92, 86)
AMBER = (150, 88, 8)
PAPER = (252, 250, 244)
PANEL = (247, 243, 233)
RULE = (32, 32, 32)
FAINT = (196, 190, 178)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, max(8, int(round(size))))


def wrap(draw, text, fnt, width, max_lines=None):
    """Greedy word wrap by pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        # trim the last line so it ends with an ellipsis
        while lines and draw.textlength(lines[-1] + " ...", font=fnt) > width:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] = lines[-1] + " ..."
    return lines


def draw_burst(d, cx, cy, r, colour):
    """Starburst: alternating long/short spikes around a centre."""
    import math
    pts = []
    for i in range(24):
        ang = math.pi * 2 * i / 24
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=colour)
    d.ellipse([cx - r * 0.30, cy - r * 0.30, cx + r * 0.30, cy + r * 0.30],
              fill=(255, 214, 90))


def draw_skyline(d, x0, y0, w, h, colour):
    """Simple city skyline: a row of rectangles of varied heights."""
    heights = [0.55, 0.85, 0.65, 1.0, 0.75, 0.9, 0.6]
    n = len(heights)
    bw = w / n
    for i, frac in enumerate(heights):
        bh = h * frac
        d.rectangle([x0 + i * bw + 1, y0 + h - bh,
                     x0 + (i + 1) * bw - 1, y0 + h], fill=colour)


def draw_courthouse(d, cx, y0, w, h, colour):
    """Courthouse: triangular pediment, three columns, stepped base."""
    d.polygon([(cx - w / 2, y0 + h * 0.30), (cx + w / 2, y0 + h * 0.30),
               (cx, y0)], fill=colour)
    d.rectangle([cx - w / 2, y0 + h * 0.30, cx + w / 2, y0 + h * 0.38],
                fill=colour)
    for i in (-1, 0, 1):
        x = cx + i * w * 0.28
        d.rectangle([x - 4, y0 + h * 0.38, x + 4, y0 + h * 0.82], fill=colour)
    d.rectangle([cx - w / 2, y0 + h * 0.82, cx + w / 2, y0 + h * 0.92],
                fill=colour)
    d.rectangle([cx - w / 2 - 4, y0 + h * 0.92, cx + w / 2 + 4, y0 + h],
                fill=colour)


def draw_satellite(d, cx, cy, colour):
    """Satellite: body, two solar panels, dish; small earth below."""
    d.rectangle([cx - 52, cy - 26, cx - 16, cy - 10], fill=colour)
    d.rectangle([cx + 16, cy - 26, cx + 52, cy - 10], fill=colour)
    d.rectangle([cx - 14, cy - 34, cx + 14, cy - 2], fill=(60, 60, 60))
    d.ellipse([cx - 5, cy - 20, cx + 5, cy - 10], fill=(255, 214, 90))
    d.line([cx + 14, cy - 8, cx + 30, cy + 6], fill=colour, width=2)
    d.ellipse([cx + 26, cy + 2, cx + 38, cy + 14], outline=colour, width=2)
    d.ellipse([cx - 30, cy + 18, cx + 30, cy + 54], fill=(70, 110, 160))
    d.arc([cx - 30, cy + 18, cx + 30, cy + 54], 200, 330, fill=(255, 255, 255),
          width=3)


HEROES = [
    {
        "kicker": "UKRAINE  •  WAR",
        "colour": RED,
        "head": "Russian strikes kill 25 across Ukraine",
        "deck": "Drones and missiles hit Kyiv; a strike damages the "
                "German embassy and Berlin summons Moscow's envoy.",
        "icon": "burst",
    },
    {
        "kicker": "UNITED STATES  •  JUSTICE",
        "colour": BLUE,
        "head": "First US military execution in 65 years",
        "deck": "Supreme Court clears the firing-squad execution of "
                "Fort Hood gunman Nidal Hasan, set for Saturday.",
        "icon": "court",
    },
    {
        "kicker": "SPACE  •  ARMS RACE",
        "colour": TEAL,
        "head": "China fired a satellite weapon at a missile",
        "deck": "Reuters: October test from orbit is the first known "
                "of its kind; the Pentagon is alarmed, Beijing silent.",
        "icon": "satellite",
    },
]

# (region, headline) — 32 briefs, four columns of eight.
BRIEFS = [
    ("RUSSIA", "Fire at Sarov nuclear research centre kills five; "
               "officials say no radiation risk"),
    ("UKRAINE", "Zelenskyy presses allies for interceptors as Russian "
                "attacks intensify"),
    ("RUSSIA", "Kremlin accuses France and Britain of planning "
               "nuclear war with Russia"),
    ("G20", "Trump says Putin will skip the Florida G20; Lavrov to "
            "lead Russia's delegation"),
    ("LEBANON", "Grenade attack wounds three soldiers amid "
               "Hezbollah protests"),
    ("GAZA", "Winter rains flood displacement camps, deepening "
            "the humanitarian crisis"),
    ("SYRIA", "Damascus says it will not repay Assad-era debts "
             "to Russia and Iran"),
    ("IRAN", "Vance meets Qatari and Emirati officials to "
            "coordinate outreach to Tehran"),
    ("ISRAEL", "Eisenkot's party insists Netanyahu must go as "
              "PM offers concessions"),
    ("HONG KONG", "Jailed activist Joshua Wong appeals his "
                  "10-year sentence"),
    ("CHINA", "Beijing jails American researcher Min Zin days "
             "before a leaders' summit"),
    ("NORTH KOREA", "Kim Jong Un wraps up first state visit to "
                    "China after talks with Xi"),
    ("BANGLADESH", "Ex-PM Sheikh Hasina says she will return "
                   "home in early December"),
    ("PHILIPPINES", "VP Duterte denounces 'persecution' as her "
                    "impeachment trial opens"),
    ("INDONESIA", "Police say at least 62 killed in unrest "
                  "in Papua"),
    ("PAKISTAN", "Militants seize hostages at Barrick's Reko Diq "
                 "mine in Balochistan"),
    ("TUNISIA", "Boat sinks off Tunisia; at least 23 African "
               "migrants drown"),
    ("MADAGASCAR", "Court issues international warrant for "
                   "ex-president Rajoelina"),
    ("CUBA", "Havana condemns 'flagrant' airspace violation "
            "by a military jet"),
    ("UNITED NATIONS", "Latin America and Caribbean bloc presses "
                       "its claim to head the UN"),
    ("AID", "UN appeals for $2.8bn to fight hunger and famine "
           "risk in the Horn of Africa"),
    ("CLIMATE", "WMO: supersized El Niño set to persist into "
               "2027, prolonging extreme weather"),
    ("UNITED STATES", "Ex-Trump adviser John Bolton sentenced "
                     "to six months in prison"),
    ("TECH", "Nvidia chief Jensen Huang to face House "
            "intelligence panel on 10 December"),
    ("MARKETS", "Bitcoin slides below $50,000 on "
               "encryption-security fears"),
    ("UNITED STATES", "Trump loses bid to sell seized oil tanker "
                     "in sanctions blow"),
    ("INDIA", "Central bank lifts repo rate to 6% in a "
             "50-point hike to tame inflation"),
    ("INDIA", "Parliament passes women's reservation and "
             "delimitation bills"),
    ("INDIA", "Botswana-born cheetah gives birth to four "
             "cubs at Kuno National Park"),
    ("CHESS", "World title Game 9: Gukesh and Sindarov draw; "
             "Sindarov leads by two"),
    ("CRICKET", "Baroda and Andhra reach the Syed Mushtaq "
               "Ali Trophy final"),
    ("INDIA", "Amarinder Singh rejoins Congress, vowing a "
             "'bloody good fight' in Punjab"),
]

TICKER = ("ALSO TODAY:  Narang heads India's Olympic body  •  "
          "Rains and snow end Kashmir's dry spell  •  "
          "World Soil Day")


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    y = 30
    f_kick = font(SANS_B, 13)
    d.text((MARGIN, y), "MAKE.FUN  •  THE WORLD IN ONE DAY",
           font=f_kick, fill=RED)
    right = "38 STORIES  •  EVERY CONTINENT"
    d.text((W - MARGIN - d.textlength(right, font=f_kick), y), right,
           font=f_kick, fill=GREY)
    y += 22
    f_title = font(SERIF_B, 56)
    d.text((MARGIN, y), "THE WORLD IN ONE DAY", font=f_title, fill=INK)
    y += 66
    f_date = font(SANS_B, 21)
    d.text((MARGIN, y), "SATURDAY  5  DECEMBER  2026",
           font=f_date, fill=RED)
    f_sub = font(SANS, 15)
    sub = "The day's news, from every region and every field"
    d.text((W - MARGIN - d.textlength(sub, font=f_sub), y + 3), sub,
           font=f_sub, fill=GREY)
    y += 34
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=3)
    d.line([(MARGIN, y + 5), (W - MARGIN, y + 5)], fill=RULE, width=1)

    # ---- three lead panels ----
    hero_y = y + 16
    hero_h = 240
    gap = 12
    pw = (W - 2 * MARGIN - 2 * gap) // 3
    for i, hero in enumerate(HEROES):
        x0 = MARGIN + i * (pw + gap)
        x1 = x0 + pw
        d.rectangle([x0, hero_y, x1, hero_y + hero_h], fill=PANEL)
        d.rectangle([x0, hero_y, x1, hero_y + 4], fill=hero["colour"])
        cx = (x0 + x1) // 2
        if hero["icon"] == "burst":
            draw_skyline(d, x0 + 30, hero_y + 74, pw - 60, 34, (120, 120, 120))
            draw_burst(d, cx, hero_y + 48, 30, (214, 90, 40))
        elif hero["icon"] == "court":
            draw_courthouse(d, cx, hero_y + 30, 120, 78, hero["colour"])
        else:
            draw_satellite(d, cx, hero_y + 54, hero["colour"])
        ty = hero_y + 118
        f_hk = font(SANS_B, 11)
        d.text((x0 + 14, ty), hero["kicker"], font=f_hk,
               fill=hero["colour"])
        ty += 18
        f_hh = font(SERIF_B, 20)
        for line in wrap(d, hero["head"], f_hh, pw - 28, max_lines=2):
            d.text((x0 + 14, ty), line, font=f_hh, fill=INK)
            ty += 24
        ty += 2
        f_hd = font(SANS, 12.5)
        for line in wrap(d, hero["deck"], f_hd, pw - 28, max_lines=3):
            d.text((x0 + 14, ty), line, font=f_hd, fill=(52, 52, 52))
            ty += 16

    # ---- section label ----
    gy = hero_y + hero_h + 18
    f_sec = font(SANS_B, 12)
    d.text((MARGIN, gy), "THE DAY IN BRIEF", font=f_sec, fill=INK)
    d.line([(MARGIN + 150, gy + 8), (W - MARGIN, gy + 8)], fill=FAINT, width=1)
    gy += 24

    # ---- 4 x 8 grid of briefs ----
    cols, rows = 4, 8
    cw = (W - 2 * MARGIN - (cols - 1) * 14) // cols
    ch = 63
    for idx, (region, head) in enumerate(BRIEFS):
        r, c = divmod(idx, cols)
        x0 = MARGIN + c * (cw + 14)
        y0 = gy + r * ch
        d.line([(x0, y0), (x0 + cw, y0)], fill=FAINT, width=1)
        f_rk = font(SANS_B, 10)
        d.text((x0, y0 + 5), region, font=f_rk, fill=RED)
        f_bh = font(SANS, 13)
        ty = y0 + 20
        for line in wrap(d, head, f_bh, cw, max_lines=3):
            d.text((x0, ty), line, font=f_bh, fill=INK)
            ty += 15

    # ---- ticker + footer ----
    ty = gy + rows * ch + 8
    d.line([(MARGIN, ty), (W - MARGIN, ty)], fill=RULE, width=2)
    f_tk = font(SANS_B, 12)
    d.text((MARGIN, ty + 8), TICKER, font=f_tk, fill=INK)
    fy = ty + 32
    d.line([(MARGIN, fy), (W - MARGIN, fy)], fill=FAINT, width=1)
    f_ft = font(SANS, 10)
    foot = ("Sources: Reuters, AP, BBC, Al Jazeera, The Hindu, NDTV, wire "
            "round-ups — stories reported 5 December 2026. "
            "Drawn for make.fun.")
    d.text((MARGIN, fy + 7), foot, font=f_ft, fill=GREY)

    return img


def main():
    img = render()
    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
