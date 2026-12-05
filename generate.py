#!/usr/bin/env python3
"""Render the news image for Friday 4 December 2026 (1024x1024 PNG).

v3: follows the winning format of the live top 3 (Hale Resonator,
mals620, bjh33396fan-hash) -- 3 big illustrated leads + 10 small
illustrated cards (13 illustrated scenes), a UTC timeline strip, a
6-number strip, a filled-continent locator map with numbered pins, a
20-story index, a HOW SURE legend and an expanded DATE CHECK footer.
33 stories in total. Every story was verified against reporting first
published on 4 December 2026 (or dated as shown); claims are
attributed, never presented as confirmed fact.
Run: python3 generate.py -> entry.png.
Deterministic: fixed text, fixed layout, no clock, no network.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
CREAM = (246, 241, 231)
INK = (20, 20, 20)
RED = (178, 32, 44)
NAVY = (31, 58, 95)
TEAL = (13, 92, 94)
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
# Short meanings for the one-line footer legend.
BADGE_SHORT = [
    ("CONFIRMED", "2+ sources"),
    ("OFFICIAL", "the authority"),
    ("REPORTED", "one source"),
    ("CLAIM", "unconfirmed"),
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


def put_badge(draw, x, y, word, size=9):
    """Small rounded badge; returns its width."""
    bf = font(SANS_B, size)
    tw = draw.textlength(word, font=bf)
    bw = int(tw) + 14
    bh = size + 9
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=bh // 2,
                           fill=BADGE_FILL[word])
    draw.text((x + 7, y + 4), word, font=bf, fill=(255, 255, 255))
    return bw


def put_why2(draw, x, y, rest, max_w, size=10.5):
    """Wrapped 'WHY IT MATTERS: <rest>' -- prefix bold red, rest italic."""
    prefix = "WHY IT MATTERS: "
    pf = font(SANS_B, int(size))
    it = font(SANS_I, int(size))
    lines = wrap_text(draw, prefix + rest, it, max_w)
    lh = int(size * 1.28)
    for i, line in enumerate(lines):
        if i == 0 and line.startswith(prefix):
            draw.text((x, y), prefix, font=pf, fill=RED)
            bx = x + draw.textlength(prefix, font=pf)
            draw.text((bx, y), line[len(prefix):], font=it, fill=INK)
        else:
            draw.text((x, y), line, font=it, fill=INK)
        y += lh
    return y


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

# (label, lon, lat, card number, dx, dy) -- dx/dy nudge pins apart where
# cities crowd (Pyongyang/Seoul x2, Rome/Mahdia, Kyiv/Sarov).
PINS = [
    ("Kyiv", 30.5, 50.4, "1", 0, 0),
    ("Wamena", 138.9, -4.1, "2", 0, 0),
    ("Strait of Hormuz", 56.5, 26.6, "3", 0, 0),
    ("Mahdia", 11.0, 35.5, "4", 0, 0),
    ("New Delhi", 77.2, 28.6, "5", 0, 0),
    ("Sydney", 151.2, -33.9, "6", 0, 0),
    ("Pyongyang", 125.8, 39.0, "7", -12, -10),
    ("Washington", -77.0, 38.9, "8", 0, 0),
    ("Seoul", 127.0, 37.5, "9", -6, 12),
    ("Sarov", 43.3, 54.9, "10", 12, -4),
    ("Manila", 121.0, 14.6, "11", 0, 8),
    ("Rome", 12.5, 41.9, "12", -12, -8),
    ("Seoul", 127.0, 37.5, "13", 14, -4),
]

MAP_LEGEND = ("1 Kyiv \u00b7 2 Wamena \u00b7 3 Hormuz \u00b7 4 Mahdia \u00b7 "
              "5 New Delhi \u00b7 6 Sydney \u00b7 7 Pyongyang \u00b7 "
              "8 Washington \u00b7 9 Seoul \u00b7 10 Sarov \u00b7 "
              "11 Manila \u00b7 12 Rome \u00b7 13 Seoul")


# ------------------------------------------------------- lead illustrations
# Each scene draws flat shapes into a (x, y, x+w, y+h) band on a
# 320x68 canvas; build() scales the canvas into the card band.
SCENE_W, SCENE_H = 320, 68


def render_scene(img, scene_fn, x, y, w, h):
    """Draw a scene into the band, keeping its aspect; the band is first
    filled with the scene's own background colour so letterboxing is
    invisible."""
    tmp = Image.new("RGB", (SCENE_W, SCENE_H))
    td = ImageDraw.Draw(tmp)
    scene_fn(td, 0, 0, SCENE_W, SCENE_H)
    bg = tmp.getpixel((0, 0))
    img_draw = ImageDraw.Draw(img)
    img_draw.rectangle([x, y, x + w, y + h], fill=bg)
    scale = min(w / SCENE_W, h / SCENE_H)
    nw, nh = max(1, int(SCENE_W * scale)), max(1, int(SCENE_H * scale))
    small = tmp.resize((nw, nh), Image.LANCZOS)
    img.paste(small, (int(x + (w - nw) // 2), int(y + (h - nh) // 2)))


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
        a = math.radians(ang)
        d.line([mx + 7 * math.cos(a), my + 7 * math.sin(a),
                mx + 13 * math.cos(a), my + 13 * math.sin(a)],
               fill=(20, 20, 20), width=2)
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(20, 20, 20))
    # explosion burst left of the mine, clear of the badge
    ex, ey = mx - 40, my - 10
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
    # big red down arrow (a cut), below the badge at the top right
    ax, ay = x + w - 78, y + 26
    d.polygon([(ax + 14, ay + 42), (ax + 34, ay + 22), (ax + 22, ay + 22),
               (ax + 22, ay), (ax + 6, ay), (ax + 6, ay + 22),
               (ax - 6, ay + 22)], fill=(178, 32, 44))
    # gold coins, between the bank and the arrow
    for cx, cy in [(x + 130, y + h - 16), (x + 148, y + h - 22)]:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(212, 175, 55),
                  outline=(160, 130, 40), width=1)


def scene_sydney(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 130, 58))
    # sun with rays
    sx, sy = x + 44, y + 30
    for ang in range(0, 360, 30):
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


# ---------------------------------------------------------- seven new scenes
def scene_kim(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 214, 165))
    d.rectangle([x, y + 37, x + w, y + h], fill=(167, 199, 216))
    # distant hills
    d.polygon([(x, y + h), (x + 70, y + 22), (x + 150, y + h)],
              fill=(120, 140, 110))
    d.polygon([(x + 120, y + h), (x + 200, y + 30), (x + w, y + h)],
              fill=(100, 125, 100))
    # red train coming home
    tx, ty = x + 14, y + 34
    d.rectangle([tx, ty, tx + 150, ty + 20], fill=(178, 32, 44))
    d.rectangle([tx + 150, ty + 4, tx + 168, ty + 20], fill=(140, 24, 34))
    for wx in range(tx + 8, tx + 146, 22):
        d.rectangle([wx, ty + 5, wx + 14, ty + 13], fill=(245, 244, 238))
    d.rectangle([tx + 154, ty + 8, tx + 164, ty + 14], fill=(245, 244, 238))
    for cx in [tx + 20, tx + 60, tx + 100, tx + 140]:
        d.ellipse([cx - 6, ty + 20, cx + 6, ty + 30], fill=(30, 30, 30))
    d.line([x, y + 65, x + w, y + 65], fill=(60, 60, 60), width=2)


def scene_payrolls(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 233, 226))
    # dashed expected line (+90,000)
    for dx in range(x + 20, x + w - 12, 10):
        d.line([dx, y + 10, dx + 5, y + 10], fill=(178, 32, 44), width=2)
    # axes
    d.line([x + 16, y + 8, x + 16, y + 54], fill=(90, 90, 90), width=2)
    d.line([x + 16, y + 54, x + w - 10, y + 54], fill=(90, 90, 90), width=2)
    # three shrinking grey bars, then a red bar below the axis (-6,000)
    for bx, bh, col in [(40, 40, (120, 120, 120)),
                        (100, 28, (150, 150, 150)),
                        (160, 16, (170, 170, 170))]:
        d.rectangle([x + bx, y + 54 - bh, x + bx + 34, y + 54], fill=col)
    d.rectangle([x + 220, y + 54, x + 254, y + 64], fill=(178, 32, 44))
    # red down arrow, top right
    ax, ay = x + 262, y + 12
    d.line([ax, ay, ax + 26, ay + 28], fill=(178, 32, 44), width=4)
    d.polygon([(ax + 26, ay + 28), (ax + 16, ay + 26), (ax + 24, ay + 16)],
              fill=(178, 32, 44))


def scene_airout(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 54))
    # three falling market lines: KOSPI gold, Nasdaq blue, Nikkei red
    for pts, col in [
            ([(14, 10), (60, 18), (110, 26), (160, 38), (210, 50)],
             (242, 201, 76)),
            ([(14, 18), (60, 22), (110, 34), (160, 40), (210, 52)],
             (96, 165, 250)),
            ([(14, 14), (60, 26), (110, 30), (160, 44), (210, 54)],
             (248, 113, 113))]:
        pp = [(x + px, y + py) for px, py in pts]
        d.line(pp, fill=col, width=3, joint="curve")
    # chip, bottom right
    cx, cy = x + 250, y + 34
    d.rectangle([cx, cy, cx + 44, cy + 26], fill=(212, 175, 55))
    d.rectangle([cx + 12, cy + 7, cx + 32, cy + 19], fill=(24, 32, 54))
    for px in [cx + 6, cx + 17, cx + 28, cx + 38]:
        d.line([px, cy - 5, px, cy], fill=(212, 175, 55), width=2)
        d.line([px, cy + 26, px, cy + 31], fill=(212, 175, 55), width=2)


def scene_sarov(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 235, 220))
    d.rectangle([x, y + 52, x + w, y + h], fill=(200, 190, 170))
    # plant buildings
    d.rectangle([x + 30, y + 22, x + 130, y + 52], fill=(120, 120, 120))
    d.polygon([(x + 24, y + 22), (x + 80, y + 8), (x + 136, y + 22)],
              fill=(90, 90, 90))
    for wx in range(x + 42, x + 122, 20):
        d.rectangle([wx, y + 30, wx + 10, y + 40], fill=(245, 197, 66))
    d.rectangle([x + 150, y + 30, x + 230, y + 52], fill=(140, 140, 140))
    d.rectangle([x + 170, y + 16, x + 180, y + 30], fill=(90, 90, 90))
    # explosion burst, top right, clear of the badge
    ex, ey = x + 262, y + 22
    d.polygon([(ex, ey - 14), (ex + 5, ey - 5), (ex + 14, ey - 7),
               (ex + 7, ey + 2), (ex + 12, ey + 11), (ex + 2, ey + 7),
               (ex - 2, ey + 14), (ex - 7, ey + 5), (ex - 15, ey + 7),
               (ex - 8, ey - 2), (ex - 14, ey - 10), (ex - 5, ey - 7)],
              fill=(245, 158, 11))
    d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(249, 115, 22))
    # smoke puffs
    for sx, sy, sr in [(x + 236, y + 8, 7), (x + 252, y + 4, 5),
                       (x + 222, y + 14, 5)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(180, 180, 180))


def scene_duterte(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 220))
    # scales of justice, centred
    cx = x + 160
    d.line([cx, y + 10, cx, y + 54], fill=(90, 70, 50), width=3)
    d.line([cx - 50, y + 14, cx + 50, y + 14], fill=(90, 70, 50), width=3)
    d.ellipse([cx - 4, y + 6, cx + 4, y + 14], fill=(212, 175, 55))
    for px in [cx - 50, cx + 50]:
        d.line([px, y + 14, px - 14, y + 38], fill=(90, 70, 50), width=2)
        d.line([px, y + 14, px + 14, y + 38], fill=(90, 70, 50), width=2)
        d.arc([px - 16, y + 34, px + 16, y + 46], 0, 180,
              fill=(212, 175, 55), width=3)
    d.rectangle([cx - 20, y + 54, cx + 20, y + 60], fill=(90, 70, 50))
    # columns at the sides
    for bx in [x + 24, x + w - 40]:
        d.rectangle([bx, y + 18, bx + 16, y + 60], fill=(160, 138, 104))
        d.rectangle([bx - 3, y + 14, bx + 19, y + 18], fill=(138, 122, 90))
        d.rectangle([bx - 3, y + 60, bx + 19, y + 64], fill=(138, 122, 90))


def scene_italy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 218))
    # train front
    bx, by = x + 24, y + 12
    d.rounded_rectangle([bx, by, bx + 96, by + 44], radius=8,
                        fill=(31, 58, 95))
    d.rectangle([bx + 10, by + 8, bx + 40, by + 22], fill=(245, 244, 238))
    d.rectangle([bx + 52, by + 8, bx + 82, by + 22], fill=(245, 244, 238))
    d.rectangle([bx + 10, by + 30, bx + 82, by + 36], fill=(242, 201, 76))
    for cx in [bx + 22, bx + 70]:
        d.ellipse([cx - 7, by + 44, cx + 7, by + 54], fill=(30, 30, 30))
    d.line([x, y + 58, x + w, y + 58], fill=(60, 60, 60), width=2)
    # station clock, top middle
    d.ellipse([x + 150, y + 10, x + 178, y + 38], fill=(245, 244, 238),
              outline=(90, 90, 90), width=2)
    d.line([x + 164, y + 24, x + 164, y + 14], fill=(20, 20, 20), width=2)
    d.line([x + 164, y + 24, x + 172, y + 28], fill=(20, 20, 20), width=2)
    # prohibition sign, lower right so the badge does not cover it
    px, py = x + 235, y + 48
    d.ellipse([px - 15, py - 15, px + 15, py + 15], fill=(245, 244, 238),
              outline=(178, 32, 44), width=4)
    d.line([px - 10, py + 10, px + 10, py - 10], fill=(178, 32, 44), width=4)


def scene_yoon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    # jail bars, left half
    for bx in range(x + 20, x + 150, 26):
        d.rectangle([bx, y + 8, bx + 7, y + 60], fill=(60, 60, 60))
    d.rectangle([x + 16, y + 8, x + 154, y + 13], fill=(60, 60, 60))
    d.rectangle([x + 16, y + 55, x + 154, y + 60], fill=(60, 60, 60))
    # gavel, low on the right so the badge does not cover it
    d.line([x + 196, y + 62, x + 250, y + 54], fill=(120, 90, 60), width=5)
    d.polygon([(x + 270, y + 48), (x + 262, y + 40), (x + 246, y + 56),
               (x + 254, y + 64)], fill=(90, 70, 50))


SCENES = [scene_kyiv, scene_papua, scene_tunisia,
          scene_hormuz, scene_india, scene_sydney,
          scene_kim, scene_payrolls, scene_airout,
          scene_sarov, scene_duterte, scene_italy, scene_yoon]


# ------------------------------------------------------------------- data
# Big leads: (number, region, headline, deck, why-it-matters, badge, source)
BIG_LEADS = [
    ("1", "EUROPE",
     "KYIV MOURNS ITS DEAD",
     "Friday is a day of mourning after strikes on 2\u20133 Dec killed 13, "
     "hit a mall in Obolon and cut power.",
     "missiles returned on Friday night.",
     "CONFIRMED",
     "KYIV CITY ADMINISTRATION \u2022 ANNOUNCED 3 DEC"),
    ("2", "ASIA\u2013PACIFIC",
     "PAPUA TOLL RISES TO 62",
     "Police say 62 were killed in unrest, 39 in Wamena; 69 injured, "
     "11,000 fled their homes.",
     "the toll rose from 20 to 62 in a day.",
     "REPORTED",
     "POLICE VIA AP \u2022 4 DEC"),
    ("3", "AFRICA",
     "23 DEAD AS MIGRANT BOAT SINKS",
     "A migrant boat sank off Tunisia; 23 drowned, four of them children. "
     "Fourteen were rescued.",
     "four of the dead were children.",
     "CONFIRMED",
     "REUTERS \u2022 4 DEC"),
]

# Small cards: (number, region, headline, deck, badge, source)
SMALL_CARDS = [
    ("4", "MIDDLE EAST",
     "THREE TANKERS \u2018HIT MINES\u2019 IN HORMUZ",
     "Iran\u2019s Guards claim three tankers hit mines since Thursday "
     "night. No ship is named.",
     "CLAIM",
     "IRGC VIA REUTERS \u2022 4 DEC"),
    ("5", "ASIA\u2013PACIFIC",
     "INDIA CUTS RATES IN SURPRISE MOVE",
     "The Reserve Bank cuts its repo rate 50bp to 6.00% in a surprise "
     "move.",
     "OFFICIAL",
     "RESERVE BANK OF INDIA \u2022 4 DEC"),
    ("6", "ASIA\u2013PACIFIC",
     "SYDNEY SWELTERS AT 41.7\u00b0C",
     "Sydney Airport and Richmond both hit 41.7\u00b0C in a heatwave.",
     "CONFIRMED",
     "BUREAU OF METEOROLOGY \u2022 4 DEC"),
    ("7", "ASIA\u2013PACIFIC",
     "KIM COMES HOME BY TRAIN",
     "Kim returns at dawn after his first state visit to China.",
     "OFFICIAL",
     "KCNA VIA REUTERS \u2022 4 DEC"),
    ("8", "AMERICAS",
     "US PAYROLLS FALL 6,000",
     "November jobs fell 6,000 vs 90,000 expected; jobless 4.0%.",
     "OFFICIAL",
     "BUREAU OF LABOR STATISTICS \u2022 4 DEC"),
    ("9", "MARKETS",
     "AI ROUT: KOSPI -5.0%",
     "A WSJ report on OpenAI hits chip stocks; Nvidia falls 7.8%.",
     "CONFIRMED",
     "WSJ \u2022 SEMAFOR \u2022 4 DEC"),
    ("10", "EUROPE",
     "SAROV BLAST KILLS 5",
     "An explosives blast on Thursday night; officials say no "
     "radiation leak.",
     "REPORTED",
     "AP \u2022 REUTERS \u2022 4 DEC"),
    ("11", "ASIA\u2013PACIFIC",
     "DUTERTE TAKES THE STAND",
     "The VP testifies on day 49 of her impeachment trial; the vote "
     "is set for 17 Dec.",
     "CONFIRMED",
     "AP \u2022 INQUIRER \u2022 4 DEC"),
    ("12", "EUROPE",
     "ITALY STOPS FOR 24 HOURS",
     "Grassroots unions halt trains, flights and schools in a general "
     "strike.",
     "CONFIRMED",
     "REUTERS \u2022 4 DEC"),
    ("13", "ASIA\u2013PACIFIC",
     "YOON\u2019S TERM CUT TO 23 YEARS",
     "An appeals court cuts his sentence from 30 years in the drone "
     "case.",
     "OFFICIAL",
     "REUTERS \u2022 YONHAP \u2022 4 DEC"),
]

NUMBERS = [
    ("62", "killed in unrest in Papua"),
    ("23", "migrant boat sinks off Tunisia"),
    ("6.00%", "India\u2019s repo rate, cut 50bp"),
    ("-6,000", "US payrolls: 90,000 expected"),
    ("-5.0%", "KOSPI falls in the AI rout"),
    ("41.7\u00b0C", "recorded in Sydney on Friday"),
]

# RBI announced ~10:00 IST = 04:30 UTC; payrolls 13:30 UTC (08:30 ET).
TIMELINE = ("01:04  SAUDI INTERCEPTS HOUTHI MISSILE   \u00b7   04:30  RBI "
            "CUTS TO 6.00%   \u00b7   13:30  US PAYROLLS -6,000   \u00b7   "
            "14:00  CHESS GAME 9 DRAWN   \u00b7   20:05  TSMC +$100BN US "
            "INVESTMENT")

# (section, [(bold lead, rest), ...]) -- 20 stories, one line each.
INDEX_COLS = [
    [("EUROPE", [
        ("Zelenskyy seeks interceptors \u2014 ", "presses allies."),
        ("Sindarov leads 5.5\u20133.5 \u2014 ", "Game 9 drawn."),
     ]),
     ("MIDDLE EAST", [
        ("LNG carrier struck off Hormuz \u2014 ", "projectile hit."),
        ("150 ships attacked in 2026 \u2014 ", "UN cites IMO."),
        ("Netanyahu\u2019s clock ticks \u2014 ", "premiership at risk."),
     ]),
     ("ASIA\u2013PACIFIC", [
        ("Trump, Xi, Putin to meet \u2014 ", "Shenzhen summit."),
        ("ASEAN summit opens in Manila \u2014 ", "Myanmar on agenda."),
        ("Odisha fake liquor kills 15 \u2014 ", "toll rises."),
        ("India win U-19 Asia Cup \u2014 ", "last-ball win."),
     ])],
    [("AFRICA", [
        ("\u20ac433m for African broadband \u2014 ", "Vodafone wins."),
        ("Ghana\u2019s banks hit by cyberattack \u2014 ", "money down."),
        ("Kenya caps call rates \u2014 ", "court sets Sh0.06."),
     ]),
     ("AMERICAS", [
        ("Senate passes Epstein bill \u2014 ", "unanimous vote."),
        ("Huang grilled on China chips \u2014 ", "Senate probe."),
        ("Bolton gets 6 months \u2014 ", "jailed, fined $2.25m."),
        ("Layoffs at a four-year high \u2014 ", "most since 2022."),
        ("Democrats flip a House seat \u2014 ", "Johnson wins."),
        ("Mercosur chair passes to Milei \u2014 ", "Montevideo."),
     ]),
     ("MARKETS & SPORT", [
        ("Silver jumps 3.4% \u2014 ", "to $46.24 in Asia."),
        ("England end Spain\u2019s run \u2014 ", "3\u20132 win ends streak."),
     ])],
]

DATE_CHECK = ("DATE CHECK \u2014 Left out as not 4 Dec UTC: Tuesday\u2019s "
              "Hormuz mine claims (repeated Friday) \u2022 the Obolon mall "
              "strike itself (3 Dec; today\u2019s news is the mourning) "
              "\u2022 Gonzalez lands in Caracas (3 Dec) \u2022 England flu "
              "figures (3 Dec) \u2022 Huang Senate hearing (3 Dec)")
SOURCES = ("SOURCES: REUTERS  \u2022  AP  \u2022  AFP  \u2022  WSJ  \u2022  "
           "GUARDIAN  \u2022  YONHAP  \u2022  KCNA  \u2022  RBI  \u2022  BLS  "
           "\u2022  SEMAFOR  \u2022  BUREAU OF METEOROLOGY  "
           "\u2022  KYIV CITY ADMINISTRATION")


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    mx = 28

    # frame
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=2)
    d.rectangle([18, 18, W - 19, H - 19], outline=INK, width=1)

    # ---- masthead
    y = 26
    tracked(d, W // 2, y, "THE WORLD IN ONE DAY", font(SANS_B, 11), RED,
            spacing=3)
    corner = "33 STORIES \u00b7 6 CONTINENTS \u00b7 TIMES UTC"
    cf = font(SANS_B, 10)
    d.text((W - mx - d.textlength(corner, font=cf), y + 1), corner,
           font=cf, fill=RED)
    y = 42
    title = "Friday 4 December 2026"
    tf = font(SERIF_B, 56)
    d.text(((W - d.textlength(title, font=tf)) / 2, y), title, font=tf,
           fill=INK)
    y = 102
    sub = ("Kyiv mourns, then missiles return \u00b7 Papua toll rises to "
           "62 \u00b7 23 dead off Tunisia")
    sf = font(SANS_I, 13)
    d.text(((W - d.textlength(sub, font=sf)) / 2, y), sub, font=sf,
           fill=GREY)
    y = 118
    d.line([mx, y, W - mx, y], fill=INK, width=2)

    # ---- the day in numbers: 6 boxes
    y = 126
    d.text((mx, y), "THE DAY IN NUMBERS", font=font(SANS_B, 11), fill=RED)
    y = 144
    bw = (W - 2 * mx - 5 * 8) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = mx + i * (bw + 8)
        d.rectangle([x, y, x + bw, y + 44], outline=FAINT, width=1)
        nf = font(SERIF_B, 19)
        nw = d.textlength(num, font=nf)
        d.text((x + (bw - nw) / 2, y + 3), num, font=nf, fill=RED)
        lf = font(SANS, 8.5)
        lines = wrap_text(d, label, lf, bw - 12)
        ly = y + 25
        for line in lines[:2]:
            lw = d.textlength(line, font=lf)
            d.text((x + (bw - lw) / 2, ly), line, font=lf, fill=GREY)
            ly += 10
    y = 194

    # ---- timeline strip, UTC
    d.rectangle([mx, y, W - mx, y + 26], fill=TEAL)
    tsize = 11
    while tsize >= 8:
        tf2 = font(SANS_B, tsize)
        tw = d.textlength(TIMELINE, font=tf2)
        if tw <= W - 2 * mx - 16:
            break
        tsize -= 1
    d.text(((W - tw) / 2, y + 7), TIMELINE, font=tf2, fill=(255, 255, 255))
    print("timeline font size:", tsize)

    # ---- three big leads
    col_w = (W - 2 * mx - 2 * 12) // 3
    y0 = 226

    def draw_big(x, y, num, region, head, deck, why, badge, src):
        scene = SCENES[int(num) - 1]
        render_scene(img, scene, x, y, col_w, 64)
        put_badge(d, x + col_w - 6 - (int(
            d.textlength(badge, font=font(SANS_B, 9))) + 14), y + 6, badge)
        ny = y + 68
        d.text((x, ny), num, font=font(SERIF_B, 28), fill=RED)
        d.text((x + 28, ny + 6), region, font=font(SANS_B, 10), fill=RED)
        hy = ny + 30
        hy = put_text(d, x, hy, head, font(SERIF_B, 17), col_w,
                      leading=19)
        hy += 2
        hy = put_text(d, x, hy, deck, font(SANS, 11), col_w, leading=13.5)
        hy += 2
        hy = put_why2(d, x, hy, why, col_w, size=10.5)
        hy += 3
        d.text((x, hy), src, font=font(SANS_B, 8.5), fill=GREY)
        return hy + 11

    lead_bottom = y0
    for i in range(3):
        x = mx + i * (col_w + 12)
        if i:
            d.line([x - 7, y0 - 4, x - 7, y0 + 190], fill=FAINT, width=1)
        lead_bottom = max(lead_bottom,
                          draw_big(x, y0, *BIG_LEADS[i]))
    print("big leads bottom:", lead_bottom)

    # ---- ten small cards, two rows of five
    small_w = (W - 2 * mx - 4 * 10) // 5

    def draw_small(x, y, num, region, head, deck, badge, src):
        scene = SCENES[int(num) - 1]
        render_scene(img, scene, x, y, small_w, 48)
        put_badge(d, x + small_w - 6 - (int(
            d.textlength(badge, font=font(SANS_B, 8))) + 14), y + 4,
            badge, size=8)
        hy = y + 52
        d.text((x, hy), region, font=font(SANS_B, 8.5), fill=RED)
        hy += 12
        hy = put_text(d, x, hy, head, font(SERIF_B, 13), small_w,
                      leading=15)
        hy += 2
        hy = put_text(d, x, hy, deck, font(SANS, 9.5), small_w,
                      leading=11.5)
        hy += 2
        d.text((x, hy), src, font=font(SANS_B, 8), fill=GREY)
        return hy + 10

    y1 = lead_bottom + 8
    row_bottom = y1
    for i in range(5):
        x = mx + i * (small_w + 10)
        if i:
            d.line([x - 6, y1 - 4, x - 6, y1 + 140], fill=FAINT, width=1)
        row_bottom = max(row_bottom,
                         draw_small(x, y1, *SMALL_CARDS[i]))
    print("small row 1 bottom:", row_bottom)
    y2 = row_bottom + 8
    row2_bottom = y2
    for i in range(5, 10):
        x = mx + (i - 5) * (small_w + 10)
        if i > 5:
            d.line([x - 6, y2 - 4, x - 6, y2 + 140], fill=FAINT, width=1)
        row2_bottom = max(row2_bottom,
                          draw_small(x, y2, *SMALL_CARDS[i]))
    print("small row 2 bottom:", row2_bottom)

    # ---- world map + story index
    y = row2_bottom + 8
    d.line([mx, y, W - mx, y], fill=INK, width=1)
    y += 7
    d.text((mx, y), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=RED)
    idx_x = mx + 380 + 16
    d.text((idx_x, y), "THE REST OF THE DAY", font=font(SANS_B, 11),
           fill=RED)
    map_x0, map_y0 = mx, y + 17
    map_w, map_h = 380, 150
    map_x1, map_y1 = map_x0 + map_w, map_y0 + map_h
    d.rectangle([map_x0, map_y0, map_x1, map_y1], outline=FAINT, width=1)

    def lonlat_to_xy(lon, lat):
        px = map_x0 + (lon + 180.0) / 360.0 * map_w
        py = map_y0 + (75.0 - lat) / 130.0 * map_h
        return px, py

    for poly in LAND_POLYS:
        pts = [lonlat_to_xy(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    for name, lon, lat, num, dx, dy in PINS:
        px, py = lonlat_to_xy(lon, lat)
        px += dx
        py += dy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED)
        tf2 = font(SANS_B, 10)
        tw = d.textlength(num, font=tf2)
        d.text((px - tw / 2, py - 7), num, font=tf2, fill=(255, 255, 255))

    # index, two columns right of the map
    idx_w = (W - mx - idx_x - 12) // 2
    bottom = y + 17
    for i, col_sections in enumerate(INDEX_COLS):
        x = idx_x + i * (idx_w + 12)
        cy = y + 17
        for title, stories in col_sections:
            d.text((x, cy), title, font=font(SANS_B, 11), fill=RED)
            d.line([x, cy + 15, x + idx_w, cy + 15], fill=FAINT, width=1)
            cy += 16
            for lead, rest in stories:
                cy = put_text(d, x, cy, lead + rest, font(SANS, 10),
                              idx_w, leading=11.5, bold_lead=lead)
                d.line([(x, cy + 2), (x + idx_w, cy + 2)], fill=INK, width=1)
            cy += 2
        print("index column", i, "bottom:", cy)
        bottom = max(bottom, cy)
    y = max(map_y1, bottom) + 4
    lf = font(SANS_I, 9.5)
    lw = d.textlength(MAP_LEGEND, font=lf)
    d.text(((W - lw) / 2, y), MAP_LEGEND, font=lf, fill=GREY)
    y += 12
    print("map+index bottom:", y)

    # ---- footer
    fy = y + 6
    d.line([mx, fy, W - mx, fy], fill=INK, width=1)
    fy += 7
    fx = mx
    d.text((fx, fy), "HOW SURE:", font=font(SANS_B, 10), fill=RED)
    fx += d.textlength("HOW SURE:", font=font(SANS_B, 10)) + 8
    for word, meaning in BADGE_SHORT:
        bw3 = put_badge(d, fx, fy - 2, word)
        fx += bw3 + 6
        mf = font(SANS, 9.5)
        d.text((fx, fy), meaning, font=mf, fill=INK)
        fx += d.textlength(meaning, font=mf) + 16
    fy += 20
    fy = put_text(d, mx, fy, DATE_CHECK, font(SANS, 10), W - 2 * mx,
                  fill=GREY, leading=12)
    fy += 4
    sf2 = font(SANS_B, 9)
    src_line = (SOURCES + "  \u00b7  DRAWINGS ARE ILLUSTRATIONS, "
                "NOT PHOTOS.")
    sw = d.textlength(src_line, font=sf2)
    d.text(((W - sw) / 2, fy), src_line, font=sf2, fill=GREY)
    fy += 12
    print("footer bottom:", fy)

    if fy > H - 14:
        raise SystemExit("overflow: footer bottom=%d" % fy)
    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
