#!/usr/bin/env python3
"""Render the news image for Friday 4 December 2026 (1024x1024 PNG).

Draws a one-page newspaper front page with PIL: masthead, six lead
stories in two rows, a by-the-numbers strip, a dotted world locator map,
and a 40-story index grouped by region. Every story was verified against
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
    ("Washington", -77.0, 38.9, "4"),
    ("Seoul", 127.0, 37.5, "5"),
    ("Silicon Valley", -122.0, 37.4, "6"),
    ("New Delhi", 77.2, 28.6, None),
    ("Rome", 12.5, 41.9, None),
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
    ("4", "AMERICAS",
     "SENATE PASSES EPSTEIN BILL",
     "Senate votes unanimously to force out more Epstein files; the bill "
     "now sits on Trump\u2019s desk, and it is unclear if he will sign.",
     "US SENATE VIA CNN \u2022 2 DEC"),
    ("5", "ASIA",
     "YOON\u2019S TERM CUT TO 23 YEARS",
     "South Korea\u2019s appeals court reduces the ex-president\u2019s jail "
     "term in the North Korea drone case.",
     "YONHAP VIA REUTERS \u2022 4 DEC"),
    ("6", "AMERICAS",
     "HUANG GRILLED ON CHINA CHIPS",
     "Senators of both parties call Nvidia\u2019s chief a liar over AI chips "
     "reaching China; the panel vows to keep digging.",
     "US SENATE VIA REUTERS \u2022 3 DEC"),
]

NUMBERS = [
    ("13", "killed in Kyiv in Russian strikes on 2\u20133 December"),
    ("150+", "commercial vessels attacked in the Middle East in 2026 \u2014 IMO"),
    ("6.00%", "India\u2019s repo rate after a surprise 50bp hike"),
    ("~90K", "US payrolls expected in today\u2019s November jobs report"),
    ("$52,358", "Bitcoin after a 9% plunge to its lowest in two years"),
]

# (section, [(bold lead, rest), ...])
SECTIONS = [
    ("EUROPE", [
        ("Kyiv in mourning \u2014 ", "13 killed in strikes on 2\u20133 Dec; flags at half-mast."),
        ("Zelenskyy seeks interceptors \u2014 ", "presses allies for air defences."),
        ("Italy strike halts rail \u2014 ", "unions stop trains, ports, schools."),
        ("France\u2019s borrowing costs fall \u2014 ", "lowest since September."),
        ("Paris hosts shadow-fleet talks \u2014 ", "France, Britain weigh boardings."),
        ("Britain bans smart glasses \u2014 ", "barred from parliament."),
        ("Ukraine father home \u2014 ", "after 3 years captive."),
    ]),
    ("MIDDLE EAST", [
        ("Tanker \u2018hits mine\u2019 in Hormuz \u2014 ", "CLAIM: no ship named."),
        ("LNG carrier struck off Hormuz \u2014 ", "hit by a projectile."),
        ("150 ships attacked in 2026 \u2014 ", "UN cites IMO count."),
        ("Netanyahu\u2019s clock ticks \u2014 ", "premiership could end."),
        ("Blockade row at sea \u2014 ", "Tehran objects to blockade."),
        ("Hezbollah case sparks roadblocks \u2014 ", "Beirut roads blocked."),
    ]),
    ("ASIA\u2013PACIFIC", [
        ("Kim home from China \u2014 ", "back by train after visit."),
        ("Yoon\u2019s term cut to 23 years \u2014 ", "court cuts jail term."),
        ("India hikes rates 50bp \u2014 ", "repo rate to 6.00%."),
        ("Trump, Xi, Putin to meet \u2014 ", "Shenzhen summit reported."),
        ("ASEAN summit opens in Manila \u2014 ", "Myanmar on agenda."),
        ("Woolworths\u2019 discounts \u2018illusory\u2019 \u2014 ", "court rules."),
        ("Odisha fake liquor kills 15 \u2014 ", "15 die in India."),
        ("Adani\u2019s slum bid upheld \u2014 ", "court rejects challenge."),
    ]),
    ("AMERICAS", [
        ("Senate passes Epstein bill \u2014 ", "unanimous vote."),
        ("Huang grilled on China chips \u2014 ", "Senate probe goes on."),
        ("US jobs report due today \u2014 ", "~90,000 payrolls expected."),
        ("Trump talks rates with Warsh \u2014 ", "wants lower rates."),
        ("Layoffs at a four-year high \u2014 ", "most since 2022."),
        ("Democrats flip a House seat \u2014 ", "Johnson wins Minnesota."),
        ("Ronaldinho returns at 46 \u2014 ", "Brazilian star\u2019s comeback."),
        ("Cartel founder dies at 80 \u2014 ", "F\u00e9lix Gallardo, 80."),
    ]),
    ("AFRICA", [
        ("\u20ac433m for African broadband \u2014 ", "Vodafone wins funding."),
        ("Ghana\u2019s banks hit by cyberattack \u2014 ", "mobile money down."),
        ("Kenya caps call rates \u2014 ", "court sets Sh0.06 rate."),
        ("Canary crossings at record high \u2014 ", "arrivals peak."),
        ("Gambia\u2019s migrants hope for jobs \u2014 ", "eye next president."),
    ]),
    ("MARKETS & SPORT", [
        ("Nasdaq futures fall \u2014 ", "OpenAI report rattles tech."),
        ("Silver jumps 3.4% \u2014 ", "to $46.24 in Asian trading."),
        ("Microsoft outage ends \u2014 ", "services restored."),
        ("England end Spain\u2019s run \u2014 ", "3\u20132 win ends streak."),
        ("India win U-19 Asia Cup \u2014 ", "last-ball win over Pakistan."),
        ("Bitcoin sinks to a two-year low \u2014 ", "falls to $52,358."),
    ]),
]

# Pixel offset for a numbered marker so it does not hide behind a
# neighbouring marker (Pyongyang and Seoul are ~2px apart on this map).
MARKER_OFFSETS = {"Pyongyang": (-12, -16)}

LEGEND = [
    ("1", "Kyiv \u2014 day of mourning"),
    ("2", "Strait of Hormuz \u2014 mine claim"),
    ("3", "Pyongyang \u2014 Kim returns"),
    ("4", "Washington \u2014 Epstein bill passes"),
    ("5", "Seoul \u2014 Yoon\u2019s term cut"),
    ("6", "Silicon Valley \u2014 Huang grilled"),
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
    right = "46 STORIES \u2022 6 CONTINENTS"
    d.text((mx, y), left, font=date_f, fill=INK)
    rw = d.textlength(right, font=date_f)
    d.text((W - mx - rw, y), right, font=date_f, fill=RED)
    y += 32
    d.line([mx, y, W - mx, y], fill=INK, width=1)

    # ---- six leads, two rows of three
    y0 = 184
    col_w = (W - 2 * mx - 28) // 3

    def draw_lead(x, y, num, kicker, head, deck, src,
                  head_size=17, deck_size=11, num_size=40, head_lead=20,
                  deck_lead=13.5, top_gap=48):
        d.text((x, y), num, font=font(SERIF_B, num_size), fill=RED)
        d.text((x + 32, y + 5), kicker, font=font(SANS_B, 11), fill=RED)
        hy = y + top_gap
        hy = draw_wrapped(d, x, hy, head, font(SANS_B, head_size),
                          col_w, leading=head_lead)
        hy += 3
        hy = draw_wrapped(d, x, hy, deck, font(SANS, deck_size),
                          col_w, leading=deck_lead)
        d.text((x, hy + 5), src, font=font(SANS_B, 9), fill=GREY)
        return hy + 16

    lead_bottom = y0
    for i in range(3):
        x = mx + i * (col_w + 14)
        if i:
            d.line([x - 8, y0 - 6, x - 8, y0 + 128], fill=LIGHT, width=1)
        num, kicker, head, deck, src = LEADS[i]
        lead_bottom = max(lead_bottom,
                          draw_lead(x, y0, num, kicker, head, deck, src))
    # second row, compact
    y1 = lead_bottom + 10
    d.line([mx, y1 - 4, W - mx, y1 - 4], fill=LIGHT, width=1)
    row2_bottom = y1
    for i in range(3, 6):
        x = mx + (i - 3) * (col_w + 14)
        if i > 3:
            d.line([x - 8, y1 - 6, x - 8, y1 + 100], fill=LIGHT, width=1)
        num, kicker, head, deck, src = LEADS[i]
        row2_bottom = max(row2_bottom,
                          draw_lead(x, y1, num, kicker, head, deck, src,
                                    head_size=16, deck_size=10,
                                    num_size=32, head_lead=19,
                                    deck_lead=12.5, top_gap=40))
    lead_bottom = row2_bottom

    # ---- by the numbers
    y = lead_bottom + 12
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 8
    d.text((mx, y), "THE DAY IN NUMBERS", font=font(SANS_B, 11), fill=RED)
    y += 18
    bw = (W - 2 * mx - 4 * 10) // 5
    for i, (num, label) in enumerate(NUMBERS):
        x = mx + i * (bw + 10)
        d.rectangle([x, y, x + bw, y + 46], outline=LIGHT, width=1)
        nf = font(SERIF_B, 22)
        nw = d.textlength(num, font=nf)
        d.text((x + (bw - nw) / 2, y + 3), num, font=nf, fill=RED)
        draw_wrapped(d, x + 8, y + 26, label, font(SANS, 9), bw - 16,
                     fill=GREY, leading=10)
    y += 54

    # ---- world map + legend
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 8
    d.text((mx, y), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=RED)
    map_x0, map_y0 = mx, y + 18
    map_w, map_h = 560, 120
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
            dx, dy = MARKER_OFFSETS.get(name, (0, 0))
            if dx or dy:
                d.line([px, py, px + dx, py + dy], fill=GREY, width=1)
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
                px, py = px + dx, py + dy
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
        ly += 18
    d.text((lx, ly + 4), "Dots mark the places behind today's leads.",
           font=font(SANS_I, 11), fill=GREY)

    # ---- story index, three columns
    y = map_y1 + 12
    print("leads bottom:", lead_bottom, "map_y1:", map_y1, "index start:", y)
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 8
    cols = [[SECTIONS[0], SECTIONS[1]], [SECTIONS[2], SECTIONS[5]],
            [SECTIONS[3], SECTIONS[4]]]
    col_w = (W - 2 * mx - 28) // 3
    bottom = y
    for i, col_sections in enumerate(cols):
        x = mx + i * (col_w + 14)
        cy = y
        for title, stories in col_sections:
            d.text((x, cy), title, font=font(SANS_B, 12), fill=RED)
            d.line([x, cy + 16, x + col_w, cy + 16], fill=LIGHT, width=1)
            cy += 19
            for lead, rest in stories:
                cy = draw_wrapped(d, x, cy, lead + rest, font(SANS, 11),
                                  col_w, leading=11.5, bold_lead=lead)
                cy += 1
            cy += 2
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
    foot2 = "SOURCES: REUTERS  \u2022  KCNA  \u2022  CNN  \u2022  USA TODAY  \u2022  YONHAP  \u2022  KYIV CITY ADMINISTRATION  \u2022  RBI  \u2022  UKMTO  \u2022  IMO  \u2022  AFP"
    ff2 = font(SANS_B, 9)
    d.text(((W - d.textlength(foot2, font=ff2)) / 2, fy + 22), foot2,
           font=ff2, fill=GREY)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
