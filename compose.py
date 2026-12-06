#!/usr/bin/env python3
"""Compose the 5 December 2026 news image: a dense 1024x1024 collage.

Draws 25 verified news stories (see BRIEF.md) plus a markets ticker, using
Pillow only. Deterministic: no network, no clock, no randomness. The program
writes entry.png next to this file (or to $OUT_DIR when set).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RULE = (196, 188, 172)
RED = (179, 32, 44)
BLUE = (31, 78, 121)
GOLD = (176, 141, 26)
TEAL = (18, 110, 105)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def sky(d, box, top, bottom):
    """Vertical gradient sky inside box."""
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def sun(d, cx, cy, r, col=(240, 200, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def skyline(d, x0, y0, x1, y1, col, seed_heights):
    """Row of building rectangles along the bottom of the box."""
    n = len(seed_heights)
    w = (x1 - x0) / n
    for i, hfrac in enumerate(seed_heights):
        bx0 = x0 + i * w + 1
        bx1 = x0 + (i + 1) * w - 1
        by1 = y1
        by0 = y1 - hfrac * (y1 - y0)
        d.rectangle([bx0, by0, bx1, by1], fill=col)
        for wy in range(int(by0) + 6, int(by1) - 4, 12):
            d.rectangle([bx0 + 3, wy, bx0 + 7, wy + 5], fill=(250, 220, 130))


def burst(d, cx, cy, r, col=(255, 170, 40)):
    spikes = 12
    pts = []
    for i in range(spikes * 2):
        ang = 3.14159 * i / spikes
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * __import__("math").cos(ang),
                    cy + rr * __import__("math").sin(ang)))
    d.polygon(pts, fill=col)
    d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
              fill=(255, 220, 120))


def waves(d, x0, y0, x1, y1, col=(40, 90, 140)):
    d.rectangle([x0, y0, x1, y1], fill=(28, 68, 110))
    for yy in range(y0 + 6, y1, 10):
        for xx in range(x0, x1, 26):
            d.arc([xx, yy - 3, xx + 22, yy + 5], 180, 360, fill=(180, 210, 235), width=2)


def figures(d, x0, y, n, gap, col, scale=1.0):
    """Row of simple standing-figure silhouettes."""
    for i in range(n):
        cx = x0 + i * gap
        r = 5 * scale
        d.ellipse([cx - r, y - 26 * scale, cx + r, y - 16 * scale], fill=col)
        d.rectangle([cx - r, y - 16 * scale, cx + r, y + 8 * scale], fill=col)


# ---------------------------------------------------------------- scenes
def scene_fire(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (30, 24, 22), (70, 40, 26))
    d.ellipse([x0 + 8, y0 + 6, x1 - 8, y1 - 6], outline=(120, 80, 50), width=3)
    d.ellipse([x0 + 34, y0 + 26, x1 - 34, y1 - 10], fill=(255, 120, 30))
    d.ellipse([x0 + 52, y0 + 42, x1 - 52, y1 - 14], fill=(255, 190, 60))
    d.rectangle([x0, y1 - 16, x1, y1], fill=(20, 18, 16))
    d.line([(x0 + 20, y1 - 4), (x1 - 20, y1 - 4)], fill=(230, 200, 90), width=2)


def scene_mine(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (235, 205, 150), (205, 160, 105))
    sun(d, x1 - 26, y0 + 20, 13)
    d.polygon([(x0, y1), (x0 + 70, y0 + 34), (x0 + 140, y1)], fill=(150, 105, 60))
    d.polygon([(x0 + 100, y1), (x0 + 180, y0 + 22), (x1, y1)], fill=(130, 88, 50))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(190, 150, 95))
    for bx in range(x0 + 12, x1 - 30, 34):
        d.rectangle([bx, y1 - 44, bx + 24, y1 - 26], fill=(90, 70, 55))
        d.rectangle([bx + 9, y1 - 52, bx + 15, y1 - 44], fill=(70, 55, 42))


def scene_squad(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (52, 58, 74), (96, 96, 104))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(38, 40, 48))
    figures(d, x0 + 22, y1 - 14, 7, 26, (22, 22, 28), 0.9)
    d.ellipse([x1 - 46, y0 + 14, x1 - 14, y0 + 46], outline=(240, 240, 235), width=3)
    d.ellipse([x1 - 36, y0 + 24, x1 - 24, y0 + 36], fill=(179, 32, 44))


def scene_jet(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (120, 165, 205), (205, 220, 235))
    sun(d, x1 - 30, y0 + 18, 12)
    d.polygon([(x0 + 30, y0 + 44), (x0 + 78, y0 + 52), (x0 + 118, y0 + 44),
               (x0 + 78, y0 + 60)], fill=(60, 66, 76))
    d.polygon([(x0 + 96, y0 + 40), (x0 + 112, y0 + 52), (x0 + 96, y0 + 56)],
              fill=(60, 66, 76))
    waves(d, x0, y1 - 34, x1, y1)


def scene_missile(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (64, 48, 66), (150, 90, 70))
    skyline(d, x0, y0 + 40, x1, y1, (40, 34, 40), [0.5, 0.8, 0.6, 0.9, 0.55, 0.75])
    d.arc([x0 + 40, y0 + 6, x1 - 20, y0 + 90], 200, 330, fill=(255, 210, 120), width=3)
    burst(d, x0 + 62, y0 + 34, 12)
    d.polygon([(x1 - 44, y0 + 18), (x1 - 30, y0 + 26), (x1 - 40, y0 + 30)],
              fill=(220, 220, 210))


def scene_kyiv(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (44, 62, 96), (140, 150, 180))
    skyline(d, x0, y0 + 30, x1, y1, (30, 34, 46), [0.6, 0.85, 0.5, 0.95, 0.7, 0.6])
    burst(d, x0 + 52, y0 + 30, 13)


def scene_ballot(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(226, 232, 238))
    d.rectangle([x0 + 22, y0 + 26, x1 - 22, y1 - 10], fill=(31, 78, 121))
    d.rectangle([x0 + 34, y0 + 20, x1 - 34, y0 + 28], fill=(22, 58, 92))
    d.line([(x0 + 52, y0 + 24), (x1 - 52, y0 + 24)], fill=(246, 241, 231), width=3)
    d.text((x0 + 30, y0 + 30), "VOTE", font=font(SANS_B, 13), fill=WHITE)
    d.ellipse([x1 - 34, y1 - 34, x1 - 10, y1 - 10], fill=(176, 141, 26))


def scene_boat(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 185, 215), (215, 228, 240))
    waves(d, x0, y1 - 40, x1, y1)
    d.polygon([(x0 + 30, y1 - 34), (x1 - 30, y1 - 34), (x1 - 44, y1 - 18),
               (x0 + 44, y1 - 18)], fill=(110, 70, 40))
    d.line([(x0 + 78, y1 - 34), (x0 + 78, y1 - 52)], fill=(70, 50, 30), width=3)
    d.polygon([(x0 + 78, y1 - 52), (x0 + 104, y1 - 40), (x0 + 78, y1 - 40)],
              fill=(240, 240, 235))


def scene_court(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(228, 224, 212))
    d.polygon([(x0 + 12, y0 + 30), ((x0 + x1) // 2, y0 + 8), (x1 - 12, y0 + 30)],
              fill=(120, 110, 96))
    for cx in range(x0 + 24, x1 - 20, 24):
        d.rectangle([cx, y0 + 32, cx + 9, y1 - 12], fill=(250, 248, 242))
    d.rectangle([x0 + 10, y1 - 12, x1 - 10, y1 - 6], fill=(90, 84, 72))


def scene_whitehouse(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (140, 175, 210), (210, 224, 238))
    d.rectangle([x0 + 26, y0 + 34, x1 - 26, y1 - 10], fill=(248, 248, 244))
    d.polygon([((x0 + x1) // 2 - 26, y0 + 34), ((x0 + x1) // 2, y0 + 16),
               ((x0 + x1) // 2 + 26, y0 + 34)], fill=(220, 220, 212))
    for cx in range(x0 + 38, x1 - 36, 18):
        d.rectangle([cx, y0 + 44, cx + 7, y1 - 10], fill=(200, 200, 192))
    d.line([((x0 + x1) // 2, y0 + 16), ((x0 + x1) // 2, y0 + 4)], fill=INK, width=2)
    d.polygon([((x0 + x1) // 2, y0 + 4), ((x0 + x1) // 2 + 14, y0 + 9),
               ((x0 + x1) // 2, y0 + 14)], fill=RED)


def scene_chip(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 28, 34))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.rectangle([cx - 22, cy - 22, cx + 22, cy + 22], fill=(40, 130, 90))
    d.rectangle([cx - 12, cy - 12, cx + 12, cy + 12], fill=(20, 60, 45))
    for i in range(-2, 3):
        d.line([(cx + i * 10, cy - 30), (cx + i * 10, cy - 22)], fill=(200, 200, 190), width=2)
        d.line([(cx + i * 10, cy + 22), (cx + i * 10, cy + 30)], fill=(200, 200, 190), width=2)
    d.line([(x1 - 30, y1 - 30), (x1 - 12, y1 - 12)], fill=RED, width=4)
    d.polygon([(x1 - 34, y1 - 16), (x1 - 8, y1 - 16), (x1 - 12, y1 - 6)], fill=RED)


def scene_chart(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(238, 238, 232))
    d.line([(x0 + 10, y1 - 12), (x1 - 8, y1 - 12)], fill=INK, width=2)
    d.line([(x0 + 10, y0 + 8), (x0 + 10, y1 - 12)], fill=INK, width=2)
    pts = [(x0 + 14, y0 + 20), (x0 + 40, y0 + 26), (x0 + 62, y0 + 24),
           (x0 + 88, y0 + 38), (x0 + 112, y0 + 44), (x1 - 14, y0 + 50)]
    d.line(pts, fill=RED, width=3, joint="curve")
    for i, h in enumerate([18, 26, 22, 12, 8]):
        bx = x0 + 16 + i * 24
        d.rectangle([bx, y1 - 12 - h, bx + 14, y1 - 12], fill=(31, 78, 121))


def scene_mountains(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (170, 200, 225), (225, 232, 240))
    d.polygon([(x0, y1), (x0 + 40, y0 + 30), (x0 + 90, y1)], fill=(90, 110, 130))
    d.polygon([(x0 + 60, y1), (x0 + 120, y0 + 18), (x1, y1)], fill=(60, 82, 104))
    d.polygon([(x0 + 40, y0 + 30), (x0 + 30, y0 + 44), (x0 + 50, y0 + 44)], fill=WHITE)
    d.polygon([(x0 + 120, y0 + 18), (x0 + 110, y0 + 34), (x0 + 130, y0 + 34)], fill=WHITE)
    d.line([(x1 - 30, y0 + 12), (x1 - 30, y0 + 40)], fill=INK, width=2)
    d.polygon([(x1 - 30, y0 + 12), (x1 - 12, y0 + 18), (x1 - 30, y0 + 24)], fill=BLUE)


def scene_eye(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(18, 22, 30))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.ellipse([cx - 46, cy - 18, cx + 46, cy + 18], outline=(120, 200, 190), width=3)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(120, 200, 190))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(18, 22, 30))
    for gx, gy in [(x0 + 14, y0 + 12), (x1 - 20, y0 + 14), (x0 + 18, y1 - 18),
                    (x1 - 16, y1 - 16)]:
        d.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=(240, 200, 90))


def scene_asteroid(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(12, 14, 24))
    for sx, sy in [(x0 + 16, y0 + 12), (x1 - 22, y0 + 20), (x0 + 30, y1 - 14),
                    (x1 - 34, y1 - 20), ((x0 + x1) // 2, y0 + 10)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=WHITE)
    cx, cy = (x0 + x1) // 2 - 8, (y0 + y1) // 2 + 4
    d.ellipse([cx - 26, cy - 22, cx + 26, cy + 22], fill=(150, 140, 125))
    for ox, oy, orad in [(cx - 12, cy - 8, 5), (cx + 8, cy + 6, 7), (cx + 2, cy - 14, 4)]:
        d.ellipse([ox - orad, oy - orad, ox + orad, oy + orad], fill=(120, 112, 100))
    d.rectangle([cx + 34, cy - 22, cx + 44, cy - 12], fill=(200, 200, 190))
    d.line([(cx + 26, cy - 12), (cx + 34, cy - 17)], fill=(200, 200, 190), width=2)


def scene_plane(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (140, 180, 215), (215, 230, 242))
    skyline(d, x0, y1 - 30, x1, y1, (70, 80, 95), [0.5, 0.7, 0.6, 0.8])
    d.polygon([(x0 + 22, y0 + 30), (x0 + 84, y0 + 38), (x0 + 118, y0 + 30),
               (x0 + 84, y0 + 46)], fill=(240, 240, 235))
    d.polygon([(x0 + 62, y0 + 26), (x0 + 78, y0 + 38), (x0 + 62, y0 + 42)],
              fill=(240, 240, 235))
    for i, lx in enumerate([x0 + 40, x0 + 64, x0 + 88, x0 + 108]):
        d.rectangle([lx, y0 + 38 + i * 3, lx + 10, y0 + 46 + i * 3], fill=WHITE)


def scene_protest(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 160, 120), (235, 205, 165))
    d.rectangle([x0, y1 - 12, x1, y1], fill=(120, 95, 70))
    figures(d, x0 + 16, y1 - 12, 6, 24, (40, 36, 32), 1.0)
    d.rectangle([x0 + 30, y0 + 14, x0 + 66, y0 + 30], fill=(246, 241, 231))
    d.rectangle([x0 + 86, y0 + 18, x0 + 118, y0 + 34], fill=(179, 32, 44))


def scene_school(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (165, 200, 225), (220, 232, 240))
    d.rectangle([x0 + 22, y0 + 34, x1 - 22, y1 - 10], fill=(196, 150, 110))
    d.polygon([(x0 + 14, y0 + 34), ((x0 + x1) // 2, y0 + 14), (x1 - 14, y0 + 34)],
              fill=(140, 60, 50))
    for wx in range(x0 + 32, x1 - 34, 26):
        d.rectangle([wx, y0 + 42, wx + 14, y0 + 52], fill=(250, 248, 235))
    d.rectangle([(x0 + x1) // 2 - 8, y1 - 26, (x0 + x1) // 2 + 8, y1 - 10],
                fill=(70, 55, 42))


def scene_bitcoin(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 26, 30))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=(240, 150, 40))
    d.text((cx - 10, cy - 13), "B", font=font(SANS_B, 24), fill=WHITE)
    d.line([(x1 - 34, y1 - 26), (x1 - 14, y1 - 10)], fill=RED, width=4)
    d.polygon([(x1 - 38, y1 - 14), (x1 - 12, y1 - 14), (x1 - 16, y1 - 4)], fill=RED)


def scene_argentina(d, box):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, (y0 + y1) // 2], fill=(110, 180, 220))
    d.rectangle([x0, (y0 + y1) // 2, x1, y1], fill=(240, 240, 235))
    d.rectangle([x0, y0, x1, y0 + 8], fill=(110, 180, 220))
    sun(d, (x0 + x1) // 2, (y0 + y1) // 2, 12, (240, 200, 90))
    pts = [(x0 + 12, y1 - 14), (x0 + 44, y1 - 22), (x0 + 76, y1 - 18),
           (x0 + 108, y1 - 30), (x1 - 12, y1 - 26)]
    d.line(pts, fill=RED, width=3, joint="curve")


def scene_lock(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(30, 36, 52))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 4
    d.arc([cx - 16, cy - 26, cx + 16, cy + 2], 180, 360, fill=(240, 200, 90), width=4)
    d.rectangle([cx - 22, cy - 4, cx + 22, cy + 22], fill=(240, 200, 90))
    d.ellipse([cx - 4, cy + 4, cx + 4, cy + 12], fill=(30, 36, 52))
    for gx, gy in [(x0 + 14, y0 + 12), (x1 - 18, y0 + 16), (x0 + 18, y1 - 16),
                    (x1 - 14, y1 - 14)]:
        d.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=(120, 200, 190))
        d.line([(gx, gy), (cx, cy)], fill=(120, 200, 190), width=1)


def scene_flags(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 180, 210), (215, 228, 240))
    d.line([(x0 + 52, y0 + 10), (x0 + 52, y1 - 8)], fill=INK, width=2)
    d.line([(x1 - 52, y0 + 10), (x1 - 52, y1 - 8)], fill=INK, width=2)
    d.polygon([(x0 + 52, y0 + 10), (x0 + 92, y0 + 17), (x0 + 52, y0 + 24)],
              fill=(31, 78, 121))
    d.polygon([(x1 - 52, y0 + 10), (x1 - 92, y0 + 17), (x1 - 52, y0 + 24)],
              fill=(176, 141, 26))
    d.rectangle([x0 + 30, y1 - 8, x1 - 30, y1 - 2], fill=(90, 84, 72))


def scene_parliament(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(222, 226, 232))
    d.ellipse([(x0 + x1) // 2 - 18, y0 + 12, (x0 + x1) // 2 + 18, y0 + 40],
              fill=(90, 100, 115))
    d.rectangle([x0 + 18, y0 + 40, x1 - 18, y1 - 10], fill=(150, 158, 170))
    for cx in range(x0 + 28, x1 - 26, 22):
        d.rectangle([cx, y0 + 44, cx + 8, y1 - 10], fill=(240, 242, 245))


def scene_tanker(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 185, 210), (215, 228, 240))
    waves(d, x0, y1 - 16, x1, y1)
    d.rectangle([x0 + 26, y1 - 30, x1 - 26, y1 - 16], fill=(60, 60, 66))
    d.rectangle([x0 + 30, y1 - 42, x0 + 52, y1 - 30], fill=(90, 90, 96))
    burst(d, x0 + 78, y1 - 40, 9)


def scene_straits(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(28, 68, 110))
    d.polygon([(x0 + 10, y0 + 20), (x0 + 60, y0 + 8), (x0 + 90, y0 + 34),
               (x0 + 40, y0 + 44)], fill=(190, 160, 105))
    d.polygon([(x1 - 70, y1 - 44), (x1 - 16, y1 - 52), (x1 - 10, y1 - 18),
               (x1 - 60, y1 - 12)], fill=(150, 120, 80))
    d.rectangle([x0 + 56, y1 - 52, x0 + 92, y1 - 40], fill=(240, 240, 235))
    d.text((x0 + 10, y1 - 24), "40%", font=font(SANS_B, 16), fill=(255, 210, 90))


SCENES = {
    "fire": scene_fire, "mine": scene_mine, "squad": scene_squad,
    "jet": scene_jet, "missile": scene_missile, "kyiv": scene_kyiv,
    "ballot": scene_ballot, "boat": scene_boat, "court": scene_court,
    "whitehouse": scene_whitehouse, "chip": scene_chip, "chart": scene_chart,
    "mountains": scene_mountains, "eye": scene_eye, "asteroid": scene_asteroid,
    "plane": scene_plane, "protest": scene_protest, "school": scene_school,
    "bitcoin": scene_bitcoin, "argentina": scene_argentina, "lock": scene_lock,
    "parliament": scene_parliament, "tanker": scene_tanker,
    "straits": scene_straits, "flags": scene_flags,
}

# ---------------------------------------------------------------- layout
# (kicker, headline, deck, scene, accent)
HERO = [
    ("CHINA", "TUNNEL FIRE KILLS 26", "Truck blaze traps bus in Fujian tunnel; 5 detained", "fire", RED),
    ("PAKISTAN", "MINE ATTACK: 9 DEAD", "BLF raid at Reko Diq; 30 hostages, 1,000 rescued", "mine", RED),
    ("USA", "FIRING SQUAD EXECUTION", "Fort Hood gunman shot dead — first in 65 years", "squad", BLUE),
]
WIDE = [
    ("HORMUZ", "F-16 DOWN, PILOT RESCUED", "Jet lost near the strait; drone boat pulls pilot from the sea — cause disputed", "jet", BLUE),
    ("MIDDLE EAST", "SAUDI STRIKES BACK", "Coalition hits Houthis after Farasan port attack; Riyadh defences fire 3rd night", "missile", RED),
]
SMALL = [
    [("UKRAINE", "KYIV TOLL RISES TO 4", "Friday strike toll climbs; 12 hurt", "kyiv", RED),
     ("GAMBIA", "GAMBIA VOTES", "Barrow seeks 3rd term; results Sunday", "ballot", TEAL),
     ("TUNISIA", "BOAT SINKS: 23 DEAD", "Migrants drown off coast; 15 saved", "boat", BLUE),
     ("USA", "BOLTON JAILED 6 MONTHS", "Ex-NSA chief sentenced over secrets", "court", BLUE),
     ("USA", "WALTZ TO WHITE HOUSE", "Press secretary from 1 January", "whitehouse", TEAL)],
    [("TECH", "HUANG: 'I DON'T RECALL'", "Nvidia chief 250+ times; 10-Q delayed", "chip", RED),
     ("ECONOMY", "US JOBS MISS", "Payrolls −6,000; jobless 4.0%", "chart", RED),
     ("DAVOS", "LAGARDE TO LEAD WEF", "ECB chief takes forum chair", "mountains", TEAL),
     ("SECURITY", "MI6: AI PERIL 'REAL'", "Spy chief warns of catastrophic risk", "eye", BLUE),
     ("SPACE", "ASTEROID SAMPLED", "Tianwen-2 grabs rock from Kamo'oalewa", "asteroid", TEAL)],
    [("CUBA", "LEAFLETS OVER HAVANA", "Plane drops calls for free elections", "plane", BLUE),
     ("LEBANON", "HEZBOLLAH PROTESTS", "Roads blocked over disarmament", "protest", RED),
     ("INDONESIA", "MALANG BULLYING DEATH", "Schoolboy killed; riots follow", "school", RED),
     ("CRYPTO", "BITCOIN CRASHES", "BTC $45,194, −12% in a day", "bitcoin", RED),
     ("ARGENTINA", "OECD CUTS FORECAST", "Growth 0.8%; strike called 21 Dec", "argentina", BLUE)],
    [("TECH", "POST-QUANTUM PANIC", "Encryption fears hit markets", "lock", BLUE),
     ("FRANCE", "BUDGET FIGHT", "Senate rejects 2027 growth figures", "parliament", TEAL),
     ("EUROPE", "EUROPE SPLIT", "Belgium talks; AfD eyes first premier", "flags", BLUE),
     ("UAE", "TANKER HIT OFF FUJAIRAH", "Projectile strike; crew safe", "tanker", RED),
     ("SHIPPING", "HORMUZ AT 40%", "Strait traffic far below normal", "straits", TEAL)],
]
TICKER1 = ("CAC 8,347 −0.22%   DAX 25,917 +0.40%   FTSE 10,976 +0.46%   "
           "S&P 7,297 −1.47%   NASDAQ 24,187 −2.37%   BRENT $91.63 −1.41%   "
           "GOLD $3,783 +0.33%")
TICKER2 = ("NIKKEI 59,945 −2.70%   BTC $45,194 −12.18%   ETH $1,415 −9.26%   "
           "SOL $58.03 −14.50%   XRP $0.75 −10.94%")


def panel(d, box, kicker, headline, deck, scene, accent, big=False):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=RULE, width=1)
    if big:
        sh = 110
        SCENES[scene](d, (x0 + 1, y0 + 1, x1 - 1, y0 + sh))
        ty = y0 + sh + 5
        d.rectangle([x0 + 1, ty, x1 - 1, ty + 2], fill=accent)
        d.text((x0 + 8, ty + 6), kicker, font=font(SANS_B, 10), fill=accent)
        hl = wrap(d, headline, font(SANS_B, 17), x1 - x0 - 16)[:2]
        y = text_block(d, x0 + 8, ty + 22, hl, font(SANS_B, 17), INK, 18)
        dl = wrap(d, deck, font(SANS, 11), x1 - x0 - 16)[:2]
        text_block(d, x0 + 8, y + 1, dl, font(SANS, 11), MUTED, 12)
    else:
        sh = 56
        SCENES[scene](d, (x0 + 1, y0 + 1, x1 - 1, y0 + sh))
        ty = y0 + sh + 4
        d.rectangle([x0 + 1, ty, x1 - 1, ty + 2], fill=accent)
        d.text((x0 + 6, ty + 5), kicker, font=font(SANS_B, 9), fill=accent)
        hl = wrap(d, headline, font(SANS_B, 12), x1 - x0 - 12)[:2]
        y = text_block(d, x0 + 6, ty + 19, hl, font(SANS_B, 12), INK, 13)
        dl = wrap(d, deck, font(SANS, 9), x1 - x0 - 12)[:1]
        text_block(d, x0 + 6, y + 1, dl, font(SANS, 9), MUTED, 11)


def wide_panel(d, box, kicker, headline, deck, scene, accent):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=RULE, width=1)
    sw = 176
    SCENES[scene](d, (x0 + 1, y0 + 1, x0 + sw, y1 - 1))
    tx = x0 + sw + 10
    d.text((tx, y0 + 10), kicker, font=font(SANS_B, 10), fill=accent)
    d.rectangle([tx, y0 + 28, x1 - 10, y0 + 30], fill=accent)
    hl = wrap(d, headline, font(SANS_B, 18), x1 - tx - 10)[:2]
    y = text_block(d, tx, y0 + 36, hl, font(SANS_B, 18), INK, 21)
    dl = wrap(d, deck, font(SANS, 11), x1 - tx - 10)[:3]
    text_block(d, tx, y + 3, dl, font(SANS, 11), MUTED, 14)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead
    d.text((10, 4), "THE WORLD TODAY", font=font(SERIF_B, 36), fill=INK)
    d.text((10, 44), "SATURDAY 5 DECEMBER 2026", font=font(SANS_B, 11),
           fill=RED)
    d.text((W - 10, 44), "25 STORIES · ONE DAY", font=font(SANS_B, 11),
           fill=MUTED, anchor="ra")
    d.line([(8, 56), (W - 8, 56)], fill=INK, width=2)
    d.line([(8, 59), (W - 8, 59)], fill=INK, width=1)
    # hero row
    y0, y1 = 64, 266
    hw = (W - 16 - 12) // 3
    for i, item in enumerate(HERO):
        x0 = 8 + i * (hw + 6)
        panel(d, (x0, y0, x0 + hw, y1), *item, big=True)
    # wide row
    y0, y1 = 272, 430
    ww = (W - 16 - 6) // 2
    for i, item in enumerate(WIDE):
        x0 = 8 + i * (ww + 6)
        wide_panel(d, (x0, y0, x0 + ww, y1), *item)
    # small rows
    sw = 197
    ys = [(436, 560), (566, 690), (696, 820), (826, 950)]
    for row, (ry0, ry1) in zip(SMALL, ys):
        for i, item in enumerate(row):
            x0 = 8 + i * (sw + 6)
            w = sw if i < 4 else W - 8 - x0
            panel(d, (x0, ry0, x0 + w, ry1), *item)
    # ticker
    d.rectangle([8, 956, W - 8, 1016], fill=INK)
    d.text((16, 964), "MARKETS", font=font(SANS_B, 11), fill=(255, 210, 90))
    d.text((108, 964), TICKER1, font=font(SANS, 11), fill=(235, 235, 228))
    d.text((108, 986), TICKER2, font=font(SANS, 11), fill=(235, 235, 228))
    out = os.environ.get("OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(out, "entry.png")
    img.save(path, format="PNG")
    print(f"wrote {path} {os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
