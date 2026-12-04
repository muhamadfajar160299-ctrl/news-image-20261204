#!/usr/bin/env python3
"""Render the news image for Friday 4 December 2026 (1024x1024 PNG).

Draws a one-page newspaper front page with PIL: masthead, three lead
stories, a by-the-numbers strip, a dotted world locator map, and a
30-story index grouped by region. Every story was verified against
reporting first published on 4 December 2026 (or dated as shown).
Run: python3 generate.py  ->  writes entry.png next to this script.
Deterministic: fixed text, fixed layout, no clock, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (20, 20, 20)
RED = (178, 32, 44)
BLUE = (31, 58, 95)
GREY = (105, 100, 92)
LIGHT = (214, 206, 192)
MAPDOT = (122, 147, 168)

F = "/usr/share/fonts/truetype/noto/"
SERIF = F + "NotoSerif-Regular.ttf"
SERIF_B = F + "NotoSerif-Bold.ttf"
SANS = F + "NotoSans-Regular.ttf"
SANS_B = F + "NotoSans-Bold.ttf"
SANS_I = F + "NotoSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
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


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None, bold_lead=None):
    """Draw wrapped text; bold_lead (a string prefix) is drawn bold."""
    lines = wrap(draw, text, fnt, max_w)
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


def letterspaced(draw, cx, y, text, fnt, fill, spacing=3):
    total = sum(draw.textlength(ch, font=fnt) + spacing for ch in text) - spacing
    x = cx - total / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return cx + total / 2


# ---------------------------------------------------------------- map data
# Rough continent outlines in (lon, lat); only a stylised locator map.
CONTINENTS = [
    [(-168, 66), (-145, 70), (-128, 71), (-115, 68), (-100, 68), (-90, 69),
     (-82, 66), (-76, 62), (-70, 58), (-60, 55), (-55, 47), (-65, 44),
     (-70, 42), (-75, 38), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-89, 29), (-93, 29), (-97, 26), (-97, 19), (-94, 17), (-91, 14),
     (-87, 13), (-83, 9), (-79, 9), (-81, 13), (-84, 16), (-87, 21),
     (-90, 21), (-91, 19), (-95, 19), (-97, 26), (-102, 29), (-110, 31),
     (-114, 29), (-120, 34), (-124, 40), (-124, 48), (-130, 55),
     (-140, 60), (-155, 58), (-165, 60), (-168, 66)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-71, -54),
     (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -34),
     (-52, -32), (-48, -28), (-41, -23), (-39, -17), (-35, -9),
     (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
     (-62, 9), (-68, 11), (-72, 12), (-76, 10), (-79, 9)],
    [(-58, 64), (-52, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70),
     (-20, 74), (-25, 76), (-35, 76), (-50, 74), (-58, 70), (-58, 64)],
    [(-10, 36), (-9, 44), (-2, 49), (0, 51), (5, 53), (8, 58), (6, 62),
     (12, 64), (18, 57), (21, 55), (24, 60), (28, 65), (31, 70),
     (40, 68), (44, 66), (40, 60), (38, 56), (36, 52), (32, 50),
     (30, 46), (28, 44), (23, 40), (22, 37), (26, 38), (30, 36),
     (26, 36), (23, 36), (19, 42), (14, 45), (12, 44), (8, 44),
     (3, 42), (-2, 37), (-6, 36), (-10, 36)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-12, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, -1),
     (12, -5), (13, -10), (12, -17), (14, -22), (16, -28), (19, -34),
     (26, -34), (32, -29), (35, -24), (40, -16), (40, -10), (42, -4),
     (46, 0), (51, 2), (51, 11), (48, 11), (44, 13), (40, 15),
     (38, 18), (37, 22), (35, 28), (33, 31), (30, 32), (25, 32),
     (20, 32), (15, 32), (11, 34), (10, 37), (5, 37), (0, 36), (-6, 35)],
    [(30, 36), (32, 42), (36, 46), (40, 48), (42, 52), (48, 54),
     (50, 58), (55, 60), (60, 62), (65, 68), (68, 72), (75, 73),
     (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (158, 66), (162, 60), (158, 55), (150, 59),
     (142, 55), (140, 50), (135, 44), (130, 42), (127, 40), (127, 35),
     (122, 38), (120, 32), (122, 28), (118, 25), (110, 21), (108, 18),
     (105, 10), (103, 8), (100, 7), (98, 10), (97, 16), (94, 17),
     (91, 22), (89, 22), (86, 20), (83, 18), (80, 15), (77, 8),
     (76, 10), (73, 16), (70, 20), (66, 25), (62, 25), (58, 26),
     (56, 27), (54, 26), (52, 26), (50, 29), (48, 30), (44, 29),
     (42, 27), (40, 22), (38, 20), (36, 24), (34, 28), (32, 31), (30, 36)],
    [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (114, -22)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (103, -5), (99, 2), (95, 5)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -4),
     (110, -2), (109, 1)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9),
     (142, -8), (136, -6), (131, -4), (131, -1)],
    [(105, -6), (110, -7), (114, -7), (114, -8), (108, -8), (105, -7)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (-1, 51), (-5, 50)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41),
     (142, 44), (140, 40), (137, 37), (133, 34), (130, 31)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -40),
     (172, -43), (168, -46), (167, -45)],
]

# (label, lon, lat, lead_number or None)
PLACES = [
    ("Kyiv", 30.5, 50.4, "1"),
    ("Strait of Hormuz", 56.5, 26.6, "2"),
    ("Pyongyang", 125.8, 39.0, "3"),
    ("New Delhi", 77.2, 28.6, None),
    ("Rome", 12.5, 41.9, None),
    ("Washington", -77.0, 38.9, None),
    ("Manila", 121.0, 14.6, None),
    ("Canberra", 149.1, -35.3, None),
    ("Nairobi", 36.8, -1.3, None),
    ("Brasilia", -47.9, -15.8, None),
]

LEADS = [
    ("1", "EUROPE",
     "KYIV MOURNS ITS DEAD",
     "Friday is a day of mourning after Russian strikes on 2\u20133 Dec killed "
     "13, hit a shopping mall in Obolon and cut power across the capital.",
     "KYIV CITY ADMINISTRATION \u2022 ANNOUNCED 3 DEC"),
    ("2", "MIDDLE EAST",
     "A TANKER \u2018HITS A MINE\u2019 IN HORMUZ",
     "Iran\u2019s Revolutionary Guards claim a tanker caught fire on an "
     "unauthorised route. No ship is named; the US denies any strike.",
     "IRGC VIA REUTERS \u2022 3 DEC \u2014 CLAIM, UNCONFIRMED"),
    ("3", "ASIA",
     "KIM COMES HOME FROM CHINA",
     "North Korea\u2019s leader returns by private train after his first state "
     "visit, telling Xi their ties have reached a \u201cnew higher stage\u201d.",
     "KCNA VIA REUTERS \u2022 4 DEC"),
]

NUMBERS = [
    ("13", "killed in Kyiv in Russian strikes on 2\u20133 December"),
    ("150+", "commercial vessels attacked in the Middle East in 2026 \u2014 IMO"),
    ("6.00%", "India\u2019s repo rate after a surprise 50bp hike"),
    ("~90K", "US payrolls expected in today\u2019s November jobs report"),
    ("5", "IRGC mine-strike claims in a week \u2014 no ship named in any"),
]

# (section, [(bold lead, rest), ...])
SECTIONS = [
    ("EUROPE", [
        ("Kyiv in mourning \u2014 ", "13 killed in Russian strikes on 2\u20133 Dec; flags at half-mast."),
        ("Zelenskyy seeks interceptors \u2014 ", "presses allies for air defences as drones keep coming."),
        ("Italy strike halts rail \u2014 ", "grassroots unions stop high-speed trains, ports, schools."),
        ("France\u2019s borrowing costs fall \u2014 ", "to their lowest since September as markets steady."),
        ("Paris hosts shadow-fleet talks \u2014 ", "France and Britain weigh more tanker boardings."),
    ]),
    ("MIDDLE EAST", [
        ("Tanker \u2018hits mine\u2019 in Hormuz \u2014 ", "CLAIM: Iran\u2019s Guards report a fire; no ship named."),
        ("LNG carrier struck off Hormuz \u2014 ", "hit by an unknown projectile leaving the strait."),
        ("150 ships attacked in 2026 \u2014 ", "UN cites the IMO\u2019s count for the Middle East."),
        ("Netanyahu\u2019s clock ticks \u2014 ", "his premiership could end if a rival forms a government."),
        ("Blockade row at sea \u2014 ", "Tehran objects to the US naval blockade; CENTCOM: routes clear."),
    ]),
    ("ASIA\u2013PACIFIC", [
        ("Kim home from China \u2014 ", "back by train after state visit."),
        ("India hikes rates 50bp \u2014 ", "repo rate to 6.00%, a bigger rise than markets expected."),
        ("Trump, Xi, Putin to meet \u2014 ", "Shenzhen summit reported."),
        ("ASEAN summit opens in Manila \u2014 ", "Myanmar and the South China Sea on the agenda."),
        ("Woolworths\u2019 discounts \u2018illusory\u2019 \u2014 ", "court rules."),
    ]),
    ("AMERICAS", [
        ("US jobs report due today \u2014 ", "~90,000 payrolls expected; last read before the Fed meets."),
        ("Trump talks rates with Warsh \u2014 ", "president repeats his call for lower rates."),
        ("Layoffs at a four-year high \u2014 ", "most US job cuts since 2022; 27% linked to AI."),
        ("Democrats flip a House seat \u2014 ", "Johnson wins Minnesota\u2019s 1st District after a recount."),
        ("Ronaldinho returns at 46 \u2014 ", "Brazilian star makes a professional comeback."),
        ("Cartel founder dies at 80 \u2014 ", "Miguel \u00c1ngel F\u00e9lix Gallardo, of the Guadalajara cartel."),
    ]),
    ("AFRICA", [
        ("\u20ac433m for African broadband \u2014 ", "Vodafone wins EU funding for five countries."),
        ("Ghana\u2019s banks hit by cyberattack \u2014 ", "mobile money disrupted for thousands."),
        ("Kenya caps call rates \u2014 ", "court orders a Sh0.06 termination rate."),
        ("Canary crossings at record high \u2014 ", "migrant arrivals reach a new peak."),
    ]),
    ("MARKETS & SPORT", [
        ("Nasdaq futures fall \u2014 ", "WSJ report on OpenAI\u2019s finances rattles tech stocks."),
        ("Silver jumps 3.4% \u2014 ", "to $46.24 in early Asian trading."),
        ("Microsoft outage ends \u2014 ", "services restored after a failure hit 74 countries."),
        ("England end Spain\u2019s run \u2014 ", "3\u20132 win ends a 43-match unbeaten streak."),
        ("India win U-19 Asia Cup \u2014 ", "last-ball victory over Pakistan."),
    ]),
]

LEGEND = [
    ("1", "Kyiv \u2014 day of mourning"),
    ("2", "Strait of Hormuz \u2014 mine claim"),
    ("3", "Pyongyang \u2014 Kim returns"),
    ("\u2022", "New Delhi \u2014 rates up 50bp"),
    ("\u2022", "Rome \u2014 general strike"),
    ("\u2022", "Washington \u2014 jobs report due"),
    ("\u2022", "Manila \u2014 ASEAN opens"),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # margin

    # frame
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=2)
    d.rectangle([18, 18, W - 19, H - 19], outline=INK, width=1)

    # ---- masthead
    y = 30
    letterspaced(d, W // 2, y, "ONE DAY  \u2022  ONE PAGE  \u2022  THE WHOLE WORLD",
                 font(SANS_B, 11), RED, spacing=3)
    y = 48
    title = "THE WORLD"
    tf = font(SERIF_B, 78)
    d.text(((W - d.textlength(title, font=tf)) / 2, y), title, font=tf, fill=INK)
    y = 134
    d.line([mx, y, W - mx, y], fill=INK, width=2)
    y += 7
    date_f = font(SERIF_B, 21)
    left = "FRIDAY, 4 DECEMBER 2026"
    right = "33 STORIES \u2022 6 CONTINENTS"
    d.text((mx, y), left, font=date_f, fill=INK)
    rw = d.textlength(right, font=date_f)
    d.text((W - mx - rw, y), right, font=date_f, fill=RED)
    y += 32
    d.line([mx, y, W - mx, y], fill=INK, width=1)

    # ---- three leads
    y0 = 184
    col_w = (W - 2 * mx - 28) // 3
    lead_bottom = y0
    for i, (num, kicker, head, deck, src) in enumerate(LEADS):
        x = mx + i * (col_w + 14)
        if i:
            d.line([x - 8, y0 - 6, x - 8, y0 + 128], fill=LIGHT, width=1)
        d.text((x, y0), num, font=font(SERIF_B, 40), fill=RED)
        d.text((x + 32, y0 + 5), kicker, font=font(SANS_B, 11), fill=RED)
        hy = y0 + 48
        hy = draw_wrapped(d, x, hy, head, font(SANS_B, 17),
                          col_w, leading=20)
        hy += 3
        hy = draw_wrapped(d, x, hy, deck, font(SANS, 11),
                          col_w, leading=13.5)
        d.text((x, hy + 5), src, font=font(SANS_B, 9), fill=GREY)
        lead_bottom = max(lead_bottom, hy + 16)

    # ---- by the numbers
    y = lead_bottom + 12
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 8
    d.text((mx, y), "THE DAY IN NUMBERS", font=font(SANS_B, 11), fill=RED)
    y += 18
    bw = (W - 2 * mx - 4 * 10) // 5
    for i, (num, label) in enumerate(NUMBERS):
        x = mx + i * (bw + 10)
        d.rectangle([x, y, x + bw, y + 54], outline=LIGHT, width=1)
        nf = font(SERIF_B, 22)
        nw = d.textlength(num, font=nf)
        d.text((x + (bw - nw) / 2, y + 3), num, font=nf, fill=RED)
        draw_wrapped(d, x + 8, y + 29, label, font(SANS, 9), bw - 16,
                     fill=GREY, leading=10)
    y += 62

    # ---- world map + legend
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 8
    d.text((mx, y), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=RED)
    map_x0, map_y0 = mx, y + 18
    map_w, map_h = 560, 182
    map_x1, map_y1 = map_x0 + map_w, map_y0 + map_h
    d.rectangle([map_x0, map_y0, map_x1, map_y1], outline=LIGHT, width=1)

    def lonlat_to_xy(lon, lat):
        px = map_x0 + (lon + 180.0) / 360.0 * map_w
        py = map_y0 + (75.0 - lat) / 130.0 * map_h
        return px, py

    mask = Image.new("L", (map_w + 1, map_h + 1), 0)
    md = ImageDraw.Draw(mask)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat) for lon, lat in poly]
        pts = [(px - map_x0, py - map_y0) for px, py in pts]
        md.polygon(pts, fill=255)
    step = 8
    for gy in range(4, map_h - 2, step):
        for gx in range(4, map_w - 2, step):
            if mask.getpixel((gx, gy)):
                d.ellipse([map_x0 + gx - 2, map_y0 + gy - 2,
                           map_x0 + gx + 2, map_y0 + gy + 2], fill=MAPDOT)
    for name, lon, lat, num in PLACES:
        px, py = lonlat_to_xy(lon, lat)
        if num:
            d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED)
            tf2 = font(SANS_B, 10)
            tw = d.textlength(num, font=tf2)
            d.text((px - tw / 2, py - 7), num, font=tf2, fill=(255, 255, 255))
        else:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=INK)

    lx = map_x1 + 18
    ly = y + 18
    for mark, text in LEGEND:
        if mark == "\u2022":
            d.ellipse([lx, ly + 4, lx + 5, ly + 9], fill=INK)
        else:
            d.ellipse([lx - 2, ly - 1, lx + 13, ly + 14], fill=RED)
            tf2 = font(SANS_B, 10)
            tw = d.textlength(mark, font=tf2)
            d.text((lx - 2 + (15 - tw) / 2, ly), mark, font=tf2,
                   fill=(255, 255, 255))
        d.text((lx + 20, ly + 1), text, font=font(SANS, 12), fill=INK)
        ly += 20
    d.text((lx, ly + 4), "Dots mark the places behind",
           font=font(SANS_I, 11), fill=GREY)
    d.text((lx, ly + 19), "today\u2019s leads and regions below.",
           font=font(SANS_I, 11), fill=GREY)

    # ---- story index, three columns
    y = map_y1 + 12
    print("leads bottom:", lead_bottom, "map_y1:", map_y1, "index start:", y)
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 8
    cols = [[SECTIONS[0], SECTIONS[1]], [SECTIONS[2], SECTIONS[3]],
            [SECTIONS[4], SECTIONS[5]]]
    col_w = (W - 2 * mx - 28) // 3
    bottom = y
    for i, col_sections in enumerate(cols):
        x = mx + i * (col_w + 14)
        cy = y
        for title, stories in col_sections:
            d.text((x, cy), title, font=font(SANS_B, 12), fill=RED)
            d.line([x, cy + 16, x + col_w, cy + 16], fill=LIGHT, width=1)
            cy += 20
            for lead, rest in stories:
                cy = draw_wrapped(d, x, cy, lead + rest, font(SANS, 11),
                                  col_w, leading=12, bold_lead=lead)
                cy += 2
            cy += 3
        print("column", i, "bottom:", cy)
        bottom = max(bottom, cy)

    if bottom > H - 62:
        raise SystemExit("index overflow: bottom=%d" % bottom)
    print("index bottom:", bottom)

    # ---- footer
    fy = H - 52
    d.line([mx, fy, W - mx, fy], fill=INK, width=1)
    foot = ("All stories first reported 4 December 2026 unless dated  \u2022  "
            "CLAIM = attributed, not independently confirmed")
    ff = font(SANS, 10)
    d.text(((W - d.textlength(foot, font=ff)) / 2, fy + 7), foot,
           font=ff, fill=GREY)
    foot2 = "SOURCES: REUTERS  \u2022  KCNA  \u2022  KYIV CITY ADMINISTRATION  \u2022  RBI  \u2022  UKMTO  \u2022  IMO  \u2022  AFP"
    ff2 = font(SANS_B, 9)
    d.text(((W - d.textlength(foot2, font=ff2)) / 2, fy + 22), foot2,
           font=ff2, fill=GREY)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
