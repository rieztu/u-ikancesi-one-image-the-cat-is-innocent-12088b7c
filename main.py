#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

Draws a single deterministic PNG with the Python standard library only:
a cat sitting primly, eyes averted, beside a tipped plant pot and a
trail of muddy pawprints that leads straight to its own muddy paw.
No caption -- the evidence makes the joke.
"""
import math
import os
import struct
import zlib

W, H = 1200, 900
SS = 2  # supersampling factor, box-downscaled for smooth edges
CW, CH = W * SS, H * SS
canvas = bytearray(CW * CH * 3)

# palette
WALL = (246, 231, 205)
FLOOR = (196, 143, 96)
PLANK = (172, 120, 78)
BASEBOARD = (232, 214, 182)
RUG = (94, 143, 138)
RUG_EDGE = (74, 118, 113)
ORANGE = (238, 145, 52)
ORANGE_DARK = (205, 105, 32)
CREAM = (255, 240, 214)
PINK = (240, 138, 150)
INK = (52, 38, 30)
GREEN = (74, 150, 76)
GREEN_DARK = (52, 116, 58)
TERRA = (190, 92, 58)
TERRA_DARK = (158, 70, 42)
SOIL = (84, 56, 36)
SOIL_DARK = (62, 40, 26)
SHADOW = (176, 124, 82)


def _set(x, y, color):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        canvas[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        canvas[i:i + len(row)] = row


OX = 0  # horizontal offset, used to shift the cat right of the evidence


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = (cx + OX) * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < CH:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(CW, int(cx + dx) + 1)
        i = (y * CW + x0) * 3
        canvas[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def poly(points, color):
    pts = [((x + OX) * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        if not 0 <= y < CH:
            continue
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            x0, x1 = max(0, int(a)), min(CW, int(b) + 1)
            i = (y * CW + x0) * 3
            canvas[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)


def curve(p0, p1, p2, width, color):
    """Quadratic bezier stroke."""
    prev = p0
    for s in range(1, 61):
        t = s / 60
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        line(prev[0], prev[1], x, y, width, color)
        prev = (x, y)


def pawprint(cx, cy, scale, color=SOIL_DARK):
    ellipse(cx, cy, 24 * scale, 18 * scale, color)
    for dx, dy in ((-26, -16), (0, -24), (26, -16)):
        circle(cx + dx * scale, cy + dy * scale, 9 * scale, color)


def leaf(cx, cy, length, angle_deg, color):
    a = math.radians(angle_deg)
    tip = (cx + length * math.cos(a), cy + length * math.sin(a))
    side = a + math.pi / 2
    w = length * 0.22
    poly([(cx, cy),
          (cx + length * 0.5 * math.cos(a) + w * math.cos(side),
           cy + length * 0.5 * math.sin(a) + w * math.sin(side)),
          tip,
          (cx + length * 0.5 * math.cos(a) - w * math.cos(side),
           cy + length * 0.5 * math.sin(a) - w * math.sin(side))], color)


def draw():
    global OX
    # room
    rect(0, 0, W, 618, WALL)
    rect(0, 618, W, H, FLOOR)
    rect(0, 590, W, 622, BASEBOARD)
    for y in (680, 748, 816):
        rect(0, y, W, y + 5, PLANK)
    for x in (140, 420, 700, 980):
        rect(x, 622, x + 5, 680, PLANK)
        rect(x + 180, 748, x + 185, 816, PLANK)

    # rug under the cat
    ellipse(855, 852, 320, 52, RUG_EDGE)
    ellipse(855, 846, 320, 52, RUG)

    # shadows
    ellipse(285, 798, 215, 30, SHADOW)
    ellipse(855, 858, 250, 34, (80, 122, 117))

    # ---- the crime scene: tipped pot, spilled soil, sprawled plant ----
    ellipse(405, 792, 150, 42, SOIL)          # soil spill
    for cx, cy, r in ((330, 778, 26), (415, 764, 30), (485, 784, 22),
                      (375, 800, 20), (455, 806, 17)):
        circle(cx, cy, r, SOIL_DARK)
    # pot lying on its side, mouth facing left
    poly([(205, 636), (395, 668), (405, 776), (215, 790)], TERRA)
    poly([(205, 636), (395, 668), (398, 706), (208, 682)], TERRA_DARK)
    ellipse(208, 713, 34, 78, TERRA_DARK)     # rim
    ellipse(202, 713, 24, 64, SOIL_DARK)      # dark mouth
    # plant sprawling out of the mouth
    for ang, ln in ((-165, 150), (-140, 175), (-115, 160), (-190, 130),
                    (-90, 120)):
        leaf(195, 700, ln, ang, GREEN if ang % 2 else GREEN_DARK)
    line(205, 705, 120, 640, 9, GREEN_DARK)
    line(205, 715, 95, 730, 9, GREEN_DARK)

    # ---- the suspect: sitting primly, far too calm ----
    OX = 90
    # haunches and body
    ellipse(598, 752, 92, 118, ORANGE)
    ellipse(922, 752, 92, 118, ORANGE)
    ellipse(760, 640, 188, 232, ORANGE)
    ellipse(760, 686, 112, 168, CREAM)        # chest
    for x, y in ((588, 600), (580, 664), (932, 600), (940, 664)):
        line(x, y, x + (26 if x < 760 else -26), y + 16, 15, ORANGE_DARK)
    # tail curled neatly around the front, over the haunches
    curve((940, 740), (1015, 855), (815, 862), 54, ORANGE_DARK)
    curve((815, 862), (650, 864), (605, 822), 54, ORANGE_DARK)
    curve((940, 740), (1015, 855), (815, 862), 44, ORANGE)
    curve((815, 862), (650, 864), (605, 822), 44, ORANGE)
    for x in (668, 735, 802, 868):
        line(x, 838, x + 8, 862, 13, ORANGE_DARK)
    # front legs pressed together, paws aligned like a choirboy
    ellipse(712, 772, 40, 96, ORANGE)
    ellipse(808, 772, 40, 96, ORANGE)
    ellipse(712, 856, 46, 26, CREAM)
    ellipse(808, 856, 46, 26, CREAM)
    for x in (700, 724, 796, 820):
        line(x, 842, x, 864, 5, ORANGE_DARK)
    # ...except one paw is caked in the same mud as the prints
    ellipse(712, 862, 44, 20, SOIL)
    circle(688, 848, 13, SOIL_DARK)
    circle(724, 844, 11, SOIL_DARK)
    circle(712, 856, 15, SOIL_DARK)
    # the evidence, in the foreground: muddy pawprints from the spilled
    # soil, across the floor, ending at that one muddy paw
    OX = 0
    for cx, cy, s in ((475, 850, 0.8), (540, 820, 0.88), (600, 856, 0.95),
                      (665, 826, 1.0), (725, 858, 1.05)):
        pawprint(cx, cy, s)
    OX = 90

    # head
    poly([(632, 292), (652, 128), (748, 222)], ORANGE)   # left ear
    poly([(888, 292), (868, 128), (772, 222)], ORANGE)   # right ear
    poly([(656, 262), (668, 168), (722, 224)], PINK)
    poly([(864, 262), (852, 168), (798, 224)], PINK)
    circle(760, 368, 168, ORANGE)
    for x in (712, 760, 808):                              # forehead stripes
        line(x, 216, x, 262, 16, ORANGE_DARK)
    ellipse(760, 448, 100, 68, CREAM)                      # muzzle
    # half-lidded eyes, pupils slid away from the pot: pure innocence
    for cx in (692, 828):
        ellipse(cx, 362, 34, 30, (255, 252, 244))
        circle(cx + 15, 366, 17, GREEN_DARK)
        circle(cx + 17, 366, 8, INK)
        circle(cx + 21, 358, 4, (255, 255, 255))
        poly([(cx - 36, 362), (cx + 36, 362), (cx + 30, 326),
              (cx - 30, 326)], ORANGE)                     # heavy eyelid
        line(cx - 36, 360, cx + 36, 360, 7, INK)
    # raised, blameless brows
    curve((648, 312), (692, 292), (736, 310), 9, ORANGE_DARK)
    curve((784, 310), (828, 292), (872, 312), 9, ORANGE_DARK)
    # nose and a small, flat, deny-everything mouth
    poly([(742, 428), (778, 428), (760, 448)], PINK)
    line(760, 448, 760, 462, 6, INK)
    curve((760, 462), (742, 474), (724, 464), 6, INK)
    curve((760, 462), (778, 474), (796, 464), 6, INK)
    # whiskers, perfectly composed
    for dy, tilt in ((-14, -10), (2, 0), (18, 12)):
        line(668, 440 + dy, 548, 440 + dy + tilt, 5, (210, 190, 168))
        line(852, 440 + dy, 972, 440 + dy + tilt, 5, (210, 190, 168))


def downscale():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = ((y * SS) * CW + x * SS) * 3
            j = (y * W + x) * 3
            for c in range(3):
                out[j + c] = (canvas[i + c] + canvas[i + 3 + c] +
                              canvas[i + CW * 3 + c] +
                              canvas[i + CW * 3 + 3 + c]) // 4
    return bytes(out)


def write_png(path, pixels):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + pixels[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downscale())


if __name__ == "__main__":
    main()
