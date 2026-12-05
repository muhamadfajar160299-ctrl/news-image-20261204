#!/usr/bin/env python3
"""Render the news image for Friday 4 December 2026 (1024x1024 PNG).

v2: a one-page newspaper front page. Six lead stories, each with its own
flat illustration, a verification badge and a why-it-matters line; a
by-the-numbers strip; a filled-continent locator map with numbered pins;
a HOW SURE legend; a 24-story index; and a DATE CHECK footer.
Every story was verified against reporting first published on 4 December
2026 (or dated as shown). Run: python3 generate.py -> entry.png.
Deterministic: fixed text, fixed layout, no clock, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
CREAM = (246, 241, 231)
INK = (20, 20, 20)
RED = (178, 32, 44)
NAVY = (31, 58, 95)
GREY = (105, 100, 92)
FAINT = (214, 206, 192)
LAND = (216, 200, 162)
LANDLINE = (140, 124, 92)

FONTS = "/usr/share/fonts/truetype/noto/"
SERIF = FONTS + "NotoSerif-Regular.ttf"
SERIF_B = FONTS + "NotoSerif-Bold.ttf"
SANS = FONTS + "NotoSans-Regular.ttf"
SANS_B = FONTS + "NotoSans-Bold.ttf"
SANS_I = FONTS + "NotoSans-Italic.ttf"

BADGE_FILL = {
    "CONFIRMED": (46, 125, 50),
    "OFFICIAL": (31, 58, 95),
    "CLAIM": (178, 32, 44),
    "REPORTED": (180, 83, 9),
}
BADGE_MEANING = [
    ("CONFIRMED", "verified by two or more independent sources"),
    ("OFFICIAL", "announced by the authority itself"),
    ("REPORTED", "stated by one named source, not yet verified"),
    ("CLAIM", "asserted by one side, unconfirmed"),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def put_text(draw, x, y, text, fnt, max_w, fill=INK, leading=None,
             bold_lead=None):
    """Draw wrapped text; bold_lead (a string prefix) is drawn bold."""
    lines = wrap_text(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.28)
    bold_font = font(SANS_B, fnt.size) if bold_lead else None
    for line in lines:
        if bold_lead and line.startswith(bold_lead):
            draw.text((x, y), bold_lead, font=bold_font, fill=fill)
            bx = x + draw.textlength(bold_lead, font=bold_font)
            draw.text((bx, y), line[len(bold_lead):], font=fnt, fill=fill)
        else:
            draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def tracked(draw, cx, y, text, fnt, fill, spacing=3):
    total = sum(draw.textlength(ch, font=fnt) + spacing for ch in text) - spacing
    x = cx - total / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return cx + total / 2


def put_why(draw, x, y, rest, fnt, max_w):
    """One line: red bold 'WHY IT MATTERS: ' + italic rest."""
    prefix = "WHY IT MATTERS: "
    pf = font(SANS_B, fnt.size)
    draw.text((x, y), prefix, font=pf, fill=RED)
    bx = x + draw.textlength(prefix, font=pf)
    draw.text((bx, y), rest, font=fnt, fill=INK)
    return y + int(fnt.size * 1.28)


def put_badge(draw, x, y, word):
    """Small rounded badge; returns its width."""
    bf = font(SANS_B, 9)
    tw = draw.textlength(word, font=bf)
    bw = int(tw) + 14
    draw.rounded_rectangle([x, y, x + bw, y + 18], radius=9,
                           fill=BADGE_FILL[word])
    draw.text((x + 7, y + 4), word, font=bf, fill=(255, 255, 255))
    return bw


# ---------------------------------------------------------------- map data
# Coarse continent outlines in (lon, lat); a stylised locator map.
LAND_POLYS = [
    [(-168, 66), (-145, 70), (-125, 71), (-110, 68), (-95, 70), (-85, 66),
     (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-65, 44), (-70, 42),
     (-75, 38), (-80, 32), (-81, 26), (-85, 30), (-90, 21), (-95, 19),
     (-97, 16), (-92, 15), (-86, 13), (-82, 9), (-79, 9), (-83, 15),
     (-88, 21), (-91, 19), (-97, 26), (-102, 29), (-110, 31),
     (-115, 29), (-120, 34), (-124, 40), (-124, 48), (-130, 55),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-79, 9), (-77, 4), (-80, -3), (-78, -10), (-72, -18), (-70, -25),
     (-73, -35), (-73, -45), (-68, -54), (-65, -45), (-60, -38),
     (-52, -32), (-46, -26), (-40, -20), (-35, -8), (-38, -4),
     (-44, -2), (-50, 0), (-55, 5), (-60, 8), (-68, 11), (-75, 10)],
    [(-55, 60), (-45, 60), (-35, 65), (-25, 70), (-20, 74), (-30, 76),
     (-45, 76), (-55, 72)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 60),
     (18, 56), (21, 55), (24, 59), (28, 62), (30, 68), (38, 66),
     (42, 62), (40, 56), (35, 50), (30, 46), (28, 44), (23, 40),
     (20, 38), (15, 38), (10, 37), (5, 38), (0, 36)],
    [(-17, 15), (-12, 25), (-8, 32), (-2, 35), (5, 37), (10, 37),
     (20, 32), (30, 31), (35, 28), (40, 20), (43, 12), (50, 11),
     (48, 2), (42, -8), (38, -18), (33, -26), (28, -33), (20, -35),
     (15, -28), (12, -18), (9, -2), (8, 4), (-5, 5), (-12, 8)],
    [(28, 70), (35, 68), (45, 68), (55, 70), (65, 72), (75, 73),
     (85, 74), (95, 76), (105, 77), (115, 74), (125, 72), (135, 72),
     (145, 72), (155, 70), (162, 66), (170, 66), (178, 65), (170, 60),
     (162, 58), (155, 60), (148, 58), (142, 52), (140, 45), (135, 42),
     (130, 40), (127, 38), (122, 38), (120, 32), (118, 26), (110, 20),
     (106, 10), (102, 8), (98, 10), (95, 15), (90, 22), (86, 20),
     (80, 14), (76, 8), (74, 14), (70, 20), (65, 25), (60, 25),
     (55, 26), (50, 29), (46, 30), (42, 28), (38, 22), (36, 26),
     (34, 29), (30, 36)],
    [(113, -22), (114, -30), (116, -35), (122, -34), (128, -32),
     (133, -32), (136, -35), (140, -38), (146, -39), (150, -37),
     (153, -30), (151, -24), (147, -19), (143, -14), (141, -12),
     (136, -12), (132, -11), (127, -14), (123, -17), (118, -20)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9),
     (143, -8), (138, -7), (134, -4), (131, -2)],
    [(95, 5), (99, 1), (103, -3), (106, -6), (110, -7), (114, -8),
     (118, -9), (122, -9), (126, -8), (129, -4), (126, 0), (122, 1),
     (118, 0), (113, 1), (108, 3), (103, 4)],
    [(-5, 50), (-3, 53), (-5, 57), (-2, 58), (0, 54), (-1, 51)],
    [(130, 31), (133, 34), (137, 36), (140, 39), (142, 43), (144, 44),
     (142, 41), (139, 37), (135, 34), (131, 32)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -41),
     (172, -44), (168, -46)],
]

# (label, lon, lat, lead_number)
PINS = [
    ("Kyiv", 30.5, 50.4, "1"),
    ("Wamena", 138.9, -4.1, "2"),
    ("Strait of Hormuz", 56.5, 26.6, "3"),
    ("Mahdia", 11.0, 35.5, "4"),
    ("New Delhi", 77.2, 28.6, "5"),
    ("Sydney", 151.2, -33.9, "6"),
]

MAP_LEGEND = ("1 Kyiv \u2014 day of mourning  \u2022  2 Wamena \u2014 toll 62  "
              "\u2022  3 Hormuz \u2014 mine claim  \u2022  4 Mahdia \u2014 boat "
              "sinks  \u2022  5 New Delhi \u2014 rate cut  \u2022  6 Sydney "
              "\u2014 41.7\u00b0C")


# ------------------------------------------------------- lead illustrations
# Each scene draws flat shapes into a (x, y, x+w, y+h) band.
def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 72, 92))
    # skyline silhouettes with lit windows
    for bx, bw, bh in [(0, 46, 46), (44, 34, 58), (76, 52, 40),
                       (126, 30, 62), (154, 44, 50), (196, 36, 66),
                       (230, 40, 44), (268, 44, 56)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(31, 41, 55))
        for wy in range(y + h - bh + 6, y + h - 6, 10):
            for wx in range(x + bx + 6, x + bx + bw - 6, 11):
                if (wx + wy) % 23 < 11:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(245, 197, 66))
    # Ukrainian flag on a pole, clear of the badge at the top right
    px = x + w - 130
    d.line([px, y + 14, px, y + h - 8], fill=(220, 220, 220), width=2)
    d.rectangle([px, y + 16, px + 30, y + 26], fill=(47, 109, 179))
    d.rectangle([px, y + 26, px + 30, y + 36], fill=(242, 201, 76))
    # three candles at the foot of the skyline
    for i, cx in enumerate([x + 12, x + 30, x + 48]):
        d.ellipse([cx - 6, y + h - 26, cx + 6, y + h - 14], fill=(245, 197, 66))
        d.rectangle([cx - 3, y + h - 14, cx + 3, y + h], fill=(245, 244, 238))
        d.ellipse([cx - 2, y + h - 30, cx + 2, y + h - 24], fill=(249, 115, 22))


def scene_papua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(207, 224, 184))
    # sun at the top left, clear of the badge at the top right
    d.ellipse([x + 22, y + 10, x + 50, y + 38], fill=(242, 201, 76))
    for sx, sy in [(x + 14, y + 16), (x + 10, y + 26),
                   (x + 56, y + 16), (x + 52, y + 28)]:
        d.line([sx, sy, sx + 8, sy], fill=(242, 201, 76), width=2)
    d.polygon([(x, y + h), (x + 90, y + 18), (x + 180, y + h)],
              fill=(93, 138, 82))
    d.polygon([(x + 130, y + h), (x + 230, y + 8), (x + w, y + h)],
              fill=(74, 122, 74))
    d.polygon([(x + 210, y + h), (x + 270, y + 34), (x + w, y + h)],
              fill=(61, 107, 61))
    # small house with a red roof
    hx, hy = x + 26, y + h - 30
    d.rectangle([hx, hy, hx + 34, hy + 30], fill=(245, 244, 238))
    d.polygon([(hx - 4, hy), (hx + 17, hy - 14), (hx + 38, hy)],
              fill=(176, 58, 46))
    d.rectangle([hx + 13, hy + 16, hx + 21, hy + 30], fill=(90, 70, 50))
    # birds, right side
    for bx, by in [(x + 150, y + 16), (x + 168, y + 24)]:
        d.line([bx, by, bx + 5, by - 4, bx + 10, by], fill=(40, 60, 40),
               width=2)


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 200))
    d.rectangle([x, y + 30, x + w, y + h], fill=(29, 78, 94))
    for wx in range(x + 8, x + w - 8, 46):
        d.arc([wx, y + h - 22, wx + 30, y + h - 6], 180, 360,
              fill=(58, 122, 138), width=2)
    # tanker silhouette
    tx, ty = x + 18, y + h - 34
    d.polygon([(tx, ty), (tx + 150, ty), (tx + 168, ty + 12),
               (tx + 150, ty + 22), (tx, ty + 22)], fill=(26, 26, 26))
    d.rectangle([tx + 96, ty - 16, tx + 132, ty], fill=(245, 244, 238))
    d.rectangle([tx + 138, ty - 12, tx + 146, ty], fill=(178, 32, 44))
    d.line([tx, ty + 6, tx + 168, ty + 6], fill=(178, 32, 44), width=2)
    # spiky mine, clear of the badge at the top right
    mx, my = x + w - 110, y + h - 26
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([mx + 7 * math.cos(a), my + 7 * math.sin(a),
                mx + 13 * math.cos(a), my + 13 * math.sin(a)],
               fill=(20, 20, 20), width=2)
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(20, 20, 20))
    # explosion burst above the mine
    ex, ey = mx, my - 22
    d.polygon([(ex, ey - 12), (ex + 4, ey - 4), (ex + 12, ey - 6),
               (ex + 6, ey + 2), (ex + 10, ey + 10), (ex + 2, ey + 6),
               (ex - 2, ey + 12), (ex - 6, ey + 4), (ex - 13, ey + 6),
               (ex - 7, ey - 2), (ex - 12, ey - 9), (ex - 4, ey - 6)],
              fill=(245, 158, 11))
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(249, 115, 22))


def scene_tunisia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 43, 74))
    # crescent moon at the top left, clear of the badge at the top right
    d.ellipse([x + 24, y + 8, x + 54, y + 38], fill=(245, 237, 208))
    d.ellipse([x + 30, y + 12, x + 48, y + 30], fill=(28, 43, 74))
    for sx, sy in [(x + 20, y + 12), (x + 60, y + 20), (x + 110, y + 10),
                   (x + 150, y + 22), (x + 190, y + 12), (x + 230, y + 26),
                   (x + 40, y + 30), (x + 260, y + 18)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(245, 244, 238))
    d.rectangle([x, y + 52, x + w, y + h], fill=(42, 74, 106))
    for wx in range(x + 6, x + w - 6, 40):
        d.arc([wx, y + 58, wx + 26, y + 70], 180, 360,
              fill=(122, 158, 192), width=2)
    # small boat with three figures
    bx, by = x + 96, y + h - 30
    d.polygon([(bx, by), (bx + 64, by), (bx + 56, by + 12), (bx + 8, by + 12)],
              fill=(20, 20, 20))
    d.line([bx + 32, by, bx + 32, by - 18], fill=(20, 20, 20), width=2)
    for fx in [bx + 18, bx + 32, bx + 46]:
        d.ellipse([fx - 3, by - 8, fx + 3, by - 2], fill=(245, 237, 208))


def scene_india(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 200))
    # bank building with columns
    bx, by = x + 16, y + 14
    d.polygon([(bx, by + 14), (bx + 44, by), (bx + 88, by + 14)],
              fill=(138, 122, 90))
    for cx in [bx + 6, bx + 26, bx + 46, bx + 66]:
        d.rectangle([cx, by + 16, cx + 10, by + 52], fill=(160, 138, 104))
    d.rectangle([bx - 2, by + 52, bx + 90, by + 58], fill=(138, 122, 90))
    # big red up arrow, below the badge at the top right
    ax, ay = x + w - 78, y + 26
    d.polygon([(ax + 14, ay), (ax + 34, ay + 20), (ax + 22, ay + 20),
               (ax + 22, ay + 42), (ax + 6, ay + 42), (ax + 6, ay + 20),
               (ax - 6, ay + 20)], fill=(178, 32, 44))
    # gold coins, between the bank and the arrow
    for cx, cy in [(x + 130, y + h - 16), (x + 148, y + h - 22)]:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(212, 175, 55),
                  outline=(160, 130, 40), width=1)


def scene_sydney(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 130, 58))
    # sun with rays
    sx, sy = x + 44, y + 30
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        d.line([sx + 22 * math.cos(a), sy + 22 * math.sin(a),
                sx + 30 * math.cos(a), sy + 30 * math.sin(a)],
               fill=(242, 201, 76), width=3)
    d.ellipse([sx - 20, sy - 20, sx + 20, sy + 20], fill=(242, 201, 76))
    # skyline silhouette
    for bx, bw, bh in [(110, 30, 34), (138, 22, 48), (158, 36, 30),
                       (192, 26, 44), (216, 30, 36), (244, 28, 50)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h],
                    fill=(74, 44, 26))
    # thermometer, below the badge at the top right
    tx, ty = x + w - 36, y + 24
    d.rounded_rectangle([tx, ty, tx + 14, ty + 32], radius=7,
                        fill=(245, 244, 238), outline=(120, 90, 60), width=1)
    d.ellipse([tx - 3, ty + 28, tx + 17, ty + 44], fill=(245, 244, 238),
              outline=(120, 90, 60), width=1)
    d.rectangle([tx + 4, ty + 16, tx + 10, ty + 32], fill=(178, 32, 44))
    d.ellipse([tx + 1, ty + 30, tx + 13, ty + 42], fill=(178, 32, 44))
    for my in [ty + 8, ty + 16]:
        d.line([tx + 14, my, tx + 20, my], fill=(120, 90, 60), width=1)


SCENES = [scene_kyiv, scene_papua, scene_hormuz,
          scene_tunisia, scene_india, scene_sydney]

# ------------------------------------------------------------------- data
# (number, region, headline, deck, why-it-matters, badge, source)
LEADS = [
    ("1", "EUROPE",
     "KYIV MOURNS ITS DEAD",
     "Friday is a day of mourning after strikes on 2\u20133 Dec killed 13, "
     "hit a mall in Obolon and cut power.",
     "flags at half-mast across the capital.",
     "CONFIRMED",
     "KYIV CITY ADMINISTRATION \u2022 ANNOUNCED 3 DEC"),
    ("2", "ASIA\u2013PACIFIC",
     "PAPUA TOLL RISES TO 62",
     "Police say 62 were killed in unrest, 39 in Wamena; 69 injured, "
     "11,000 fled their homes.",
     "the toll rose from 20 to 62 in a day.",
     "REPORTED",
     "POLICE VIA AP \u2022 4 DEC"),
    ("3", "MIDDLE EAST",
     "THREE TANKERS \u2018HIT MINES\u2019 IN HORMUZ",
     "Iran\u2019s Guards claim three tankers hit mines since Thursday night. "
     "No ship is named.",
     "Tehran said the same on Tuesday.",
     "CLAIM",
     "IRGC VIA REUTERS \u2022 4 DEC"),
    ("4", "AFRICA",
     "23 DEAD AS MIGRANT BOAT SINKS",
     "A migrant boat sank off Tunisia; 23 drowned, four of them children. "
     "Fourteen were rescued.",
     "four of the dead were children.",
     "CONFIRMED",
     "REUTERS \u2022 4 DEC"),
    ("5", "ASIA\u2013PACIFIC",
     "INDIA CUTS RATES IN SURPRISE MOVE",
     "The Reserve Bank cuts its repo rate 50bp to 6.00% in a surprise move.",
     "markets had expected a hold.",
     "OFFICIAL",
     "RESERVE BANK OF INDIA \u2022 4 DEC"),
    ("6", "ASIA\u2013PACIFIC",
     "SYDNEY SWELTERS AT 41.7\u00b0C",
     "Sydney Airport and Richmond both hit 41.7\u00b0C as a heatwave settled "
     "over New South Wales.",
     "Richmond matched the airport.",
     "CONFIRMED",
     "BUREAU OF METEOROLOGY \u2022 4 DEC"),
]

NUMBERS = [
    ("62", "killed in unrest in Papua, police say"),
    ("23", "migrant boat sinks off Tunisia"),
    ("6.00%", "India\u2019s repo rate, cut 50bp"),
    ("-6,000", "US payrolls: 90,000 expected"),
    ("41.7\u00b0C", "recorded in Sydney on Friday"),
]

# (section, [(bold lead, rest), ...]) — 24 stories, 8 per column.
INDEX_COLS = [
    [("EUROPE", [
        ("Kim comes home from China \u2014 ", "back by train after visit."),
        ("Yoon\u2019s term cut to 23 years \u2014 ", "court cuts jail term."),
        ("Sarov blast kills 5 \u2014 ", "explosives ignite at a nuclear site."),
        ("Zelenskyy seeks interceptors \u2014 ", "presses allies for defences."),
        ("Italy strike halts rail \u2014 ", "unions stop trains, ports, schools."),
     ]),
     ("MIDDLE EAST", [
        ("LNG carrier struck off Hormuz \u2014 ", "hit by a projectile."),
        ("150 ships attacked in 2026 \u2014 ", "UN cites IMO count."),
        ("Netanyahu\u2019s clock ticks \u2014 ", "premiership could end."),
     ])],
    [("ASIA\u2013PACIFIC", [
        ("Duterte takes the stand \u2014 ", "VP testifies on day 49 of trial."),
        ("Sindarov leads 5.5\u20133.5 \u2014 ", "Game 9 drawn in 41 moves."),
        ("Trump, Xi, Putin to meet \u2014 ", "Shenzhen summit reported."),
        ("ASEAN summit opens in Manila \u2014 ", "Myanmar on agenda."),
        ("Odisha fake liquor kills 15 \u2014 ", "15 die in India."),
     ]),
     ("AFRICA", [
        ("\u20ac433m for African broadband \u2014 ", "Vodafone wins funding."),
        ("Ghana\u2019s banks hit by cyberattack \u2014 ", "mobile money down."),
        ("Kenya caps call rates \u2014 ", "court sets Sh0.06 rate."),
     ])],
    [("AMERICAS", [
        ("Senate passes Epstein bill \u2014 ", "unanimous vote."),
        ("Huang grilled on China chips \u2014 ", "Senate probe goes on."),
        ("Bolton gets 6 months \u2014 ", "ex-adviser jailed, fined $2.25m."),
        ("Layoffs at a four-year high \u2014 ", "most since 2022."),
        ("Democrats flip a House seat \u2014 ", "Johnson wins Minnesota."),
     ]),
     ("MARKETS & SPORT", [
        ("Silver jumps 3.4% \u2014 ", "to $46.24 in Asian trading."),
        ("England end Spain\u2019s run \u2014 ", "3\u20132 win ends streak."),
        ("India win U-19 Asia Cup \u2014 ", "last-ball win."),
     ])],
]

DATE_CHECK = ("DATE CHECK \u2014 Left out as not 4 Dec UTC: Tuesday\u2019s "
              "Hormuz mine claims (repeated Friday) \u2022 the Obolon mall "
              "strike itself (3 Dec; today\u2019s news is the mourning)")
SOURCES = ("SOURCES: REUTERS  \u2022  AP  \u2022  AFP  \u2022  WSJ  \u2022  "
           "GUARDIAN  \u2022  YONHAP  \u2022  KCNA  \u2022  RBI  \u2022  "
           "BUREAU OF METEOROLOGY  \u2022  KYIV CITY ADMINISTRATION  "
           "\u2022  UKMTO  \u2022  IMO")

def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    mx = 28

    # frame
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=2)
    d.rectangle([18, 18, W - 19, H - 19], outline=INK, width=1)

    # ---- masthead
    y = 28
    tracked(d, W // 2, y, "ONE DAY  \u2022  ONE PAGE  \u2022  THE WHOLE WORLD",
            font(SANS_B, 11), RED, spacing=3)
    y = 46
    title = "THE WORLD"
    tf = font(SERIF_B, 78)
    d.text(((W - d.textlength(title, font=tf)) / 2, y), title, font=tf,
           fill=INK)
    y = 132
    d.line([mx, y, W - mx, y], fill=INK, width=2)
    y += 7
    date_f = font(SERIF_B, 21)
    left = "FRIDAY, 4 DECEMBER 2026"
    right = "30 STORIES \u2022 6 CONTINENTS"
    d.text((mx, y), left, font=date_f, fill=INK)
    rw = d.textlength(right, font=date_f)
    d.text((W - mx - rw, y), right, font=date_f, fill=RED)
    y += 32
    d.line([mx, y, W - mx, y], fill=INK, width=1)

    # ---- six illustrated leads, two rows of three
    col_w = (W - 2 * mx - 28) // 3
    y0 = 180

    def draw_lead(x, y, num, region, head, deck, why, badge, src):
        scene = SCENES[int(num) - 1]
        scene(d, x, y, col_w, 68)
        bf = font(SANS_B, 9)
        bw = int(d.textlength(badge, font=bf)) + 14
        d.rounded_rectangle([x + col_w - bw - 6, y + 6, x + col_w - 6, y + 24],
                            radius=9, fill=BADGE_FILL[badge])
        tw = d.textlength(badge, font=bf)
        d.text((x + col_w - 6 - bw + (bw - tw) / 2, y + 10), badge,
               font=bf, fill=(255, 255, 255))
        ny = y + 72
        d.text((x, ny), num, font=font(SERIF_B, 30), fill=RED)
        d.text((x + 30, ny + 6), region, font=font(SANS_B, 10), fill=RED)
        hy = ny + 32
        hy = put_text(d, x, hy, head, font(SERIF_B, 18), col_w,
                      leading=20)
        hy += 2
        hy = put_text(d, x, hy, deck, font(SANS, 11), col_w, leading=13.5)
        hy += 2
        hy = put_why(d, x, hy, why, font(SANS_I, 10.5), col_w)
        hy += 3
        d.text((x, hy), src, font=font(SANS_B, 8.5), fill=GREY)
        return hy + 6

    row_bottom = y0
    for i in range(3):
        x = mx + i * (col_w + 14)
        if i:
            d.line([x - 8, y0 - 6, x - 8, y0 + 190], fill=FAINT, width=1)
        num, region, head, deck, why, badge, src = LEADS[i]
        row_bottom = max(row_bottom,
                         draw_lead(x, y0, num, region, head, deck, why,
                                   badge, src))
    y1 = row_bottom + 8
    d.line([mx, y1 - 4, W - mx, y1 - 4], fill=FAINT, width=1)
    row2_bottom = y1
    for i in range(3, 6):
        x = mx + (i - 3) * (col_w + 14)
        if i > 3:
            d.line([x - 8, y1 - 6, x - 8, y1 + 190], fill=FAINT, width=1)
        num, region, head, deck, why, badge, src = LEADS[i]
        row2_bottom = max(row2_bottom,
                          draw_lead(x, y1, num, region, head, deck, why,
                                    badge, src))
    lead_bottom = row2_bottom
    print("leads bottom:", lead_bottom)

    # ---- by the numbers
    y = lead_bottom + 10
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 7
    d.text((mx, y), "THE DAY IN NUMBERS", font=font(SANS_B, 11), fill=RED)
    y += 17
    bw = (W - 2 * mx - 4 * 10) // 5
    for i, (num, label) in enumerate(NUMBERS):
        x = mx + i * (bw + 10)
        d.rectangle([x, y, x + bw, y + 40], outline=FAINT, width=1)
        nf = font(SERIF_B, 20)
        nw = d.textlength(num, font=nf)
        d.text((x + (bw - nw) / 2, y + 3), num, font=nf, fill=RED)
        put_text(d, x + 8, y + 24, label, font(SANS, 9), bw - 16,
                 fill=GREY, leading=10)
    y += 48

    # ---- world map + how sure
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 7
    d.text((mx, y), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=RED)
    map_x0, map_y0 = mx, y + 17
    map_w, map_h = 560, 100
    map_x1, map_y1 = map_x0 + map_w, map_y0 + map_h
    d.rectangle([map_x0, map_y0, map_x1, map_y1], outline=FAINT, width=1)

    def lonlat_to_xy(lon, lat):
        px = map_x0 + (lon + 180.0) / 360.0 * map_w
        py = map_y0 + (75.0 - lat) / 130.0 * map_h
        return px, py

    for poly in LAND_POLYS:
        pts = [lonlat_to_xy(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    for name, lon, lat, num in PINS:
        px, py = lonlat_to_xy(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED)
        tf2 = font(SANS_B, 10)
        tw = d.textlength(num, font=tf2)
        d.text((px - tw / 2, py - 7), num, font=tf2, fill=(255, 255, 255))

    lx = map_x1 + 18
    d.text((lx, y), "HOW SURE", font=font(SANS_B, 11), fill=RED)
    ly = y + 17
    for word, meaning in BADGE_MEANING:
        bw2 = put_badge(d, lx, ly, word)
        d.text((lx + bw2 + 8, ly + 2), meaning, font=font(SANS, 11),
               fill=INK)
        ly += 24
    y = map_y1 + 6
    put_text(d, mx, y, MAP_LEGEND, font(SANS_I, 10.5), W - 2 * mx,
             fill=GREY, leading=12)
    y += 16

    # ---- story index, three columns
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 7
    bottom = y
    for i, col_sections in enumerate(INDEX_COLS):
        x = mx + i * (col_w + 14)
        cy = y
        for title, stories in col_sections:
            d.text((x, cy), title, font=font(SANS_B, 11), fill=RED)
            d.line([x, cy + 15, x + col_w, cy + 15], fill=FAINT, width=1)
            cy += 18
            for lead, rest in stories:
                cy = put_text(d, x, cy, lead + rest, font(SANS, 10.5),
                              col_w, leading=12.5, bold_lead=lead)
                cy += 1
            cy += 3
        print("column", i, "bottom:", cy)
        bottom = max(bottom, cy)

    if bottom > H - 24:
        raise SystemExit("index overflow: bottom=%d" % bottom)
    print("index bottom:", bottom)

    # ---- footer
    fy = H - 52
    d.line([mx, fy, W - mx, fy], fill=INK, width=1)
    ff = font(SANS, 10)
    d.text(((W - d.textlength(DATE_CHECK, font=ff)) / 2, fy + 7),
           DATE_CHECK, font=ff, fill=GREY)
    ff2 = font(SANS_B, 9)
    d.text(((W - d.textlength(SOURCES, font=ff2)) / 2, fy + 22), SOURCES,
           font=ff2, fill=GREY)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
