#!/usr/bin/env python3
"""The World Today - Saturday 5 December 2026.

Draws a one-page newspaper front page summing up the verified world
news of Saturday 5 December 2026, using only the Python standard
library. Writes the image to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

Every story on the page was verified against live news reporting
(Reuters, AP, CNN, UN News, UFC) on 5 December 2026 before it was
drawn. No network is used at run time: the stories are baked into
the program and the picture is drawn entirely by code.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- canvas

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 32, 44)
BLUE = (28, 68, 128)
GREY = (110, 108, 100)
LIGHT_GREY = (200, 196, 186)
SKY = (176, 208, 224)
SAND = (214, 178, 118)
ROCK = (146, 110, 74)
DARK_ROCK = (96, 72, 48)
SUN = (232, 164, 48)
GREEN = (46, 110, 62)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # scanline fill of a triangle
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        def interp(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa, xb = interp(y, (ax, ay), (bx, by)), interp(y, (ax, ay), (cx, cy))
            else:
                xa, xb = interp(y, (bx, by), (cx, cy)), interp(y, (ax, ay), (cx, cy))
            self.fill_rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, c)


# ------------------------------------------------------------------- font
# 5x7 pixel font, one row per string, '#' = ink.

FONT = {
    'A': ("01110","10001","10001","11111","10001","10001","10001"),
    'B': ("11110","10001","10001","11110","10001","10001","11110"),
    'C': ("01110","10001","10000","10000","10000","10001","01110"),
    'D': ("11110","10001","10001","10001","10001","10001","11110"),
    'E': ("11111","10000","10000","11110","10000","10000","11111"),
    'F': ("11111","10000","10000","11110","10000","10000","10000"),
    'G': ("01110","10001","10000","10111","10001","10001","01111"),
    'H': ("10001","10001","10001","11111","10001","10001","10001"),
    'I': ("01110","00100","00100","00100","00100","00100","01110"),
    'J': ("00111","00010","00010","00010","00010","10010","01100"),
    'K': ("10001","10010","10100","11000","10100","10010","10001"),
    'L': ("10000","10000","10000","10000","10000","10000","11111"),
    'M': ("10001","11011","10101","10101","10001","10001","10001"),
    'N': ("10001","11001","10101","10011","10001","10001","10001"),
    'O': ("01110","10001","10001","10001","10001","10001","01110"),
    'P': ("11110","10001","10001","11110","10000","10000","10000"),
    'Q': ("01110","10001","10001","10001","10101","10010","01101"),
    'R': ("11110","10001","10001","11110","10100","10010","10001"),
    'S': ("01111","10000","10000","01110","00001","00001","11110"),
    'T': ("11111","00100","00100","00100","00100","00100","00100"),
    'U': ("10001","10001","10001","10001","10001","10001","01110"),
    'V': ("10001","10001","10001","10001","10001","01010","00100"),
    'W': ("10001","10001","10001","10101","10101","11011","10001"),
    'X': ("10001","10001","01010","00100","01010","10001","10001"),
    'Y': ("10001","10001","01010","00100","00100","00100","00100"),
    'Z': ("11111","00001","00010","00100","01000","10000","11111"),
    '0': ("01110","10001","10011","10101","11001","10001","01110"),
    '1': ("00100","01100","00100","00100","00100","00100","01110"),
    '2': ("01110","10001","00001","00110","01000","10000","11111"),
    '3': ("11111","00010","00100","00010","00001","10001","01110"),
    '4': ("00010","00110","01010","10010","11111","00010","00010"),
    '5': ("11111","10000","11110","00001","00001","10001","01110"),
    '6': ("00110","01000","10000","11110","10001","10001","01110"),
    '7': ("11111","00001","00010","00100","01000","01000","01000"),
    '8': ("01110","10001","10001","01110","10001","10001","01110"),
    '9': ("01110","10001","10001","01111","00001","00010","01100"),
    ' ': ("00000","00000","00000","00000","00000","00000","00000"),
    '.': ("00000","00000","00000","00000","00000","01100","01100"),
    ',': ("00000","00000","00000","00000","01100","00100","01000"),
    ':': ("00000","01100","01100","00000","01100","01100","00000"),
    ';': ("00000","01100","01100","00000","01100","00100","01000"),
    '!': ("00100","00100","00100","00100","00100","00000","00100"),
    '?': ("01110","10001","00001","00010","00100","00000","00100"),
    '-': ("00000","00000","00000","01110","00000","00000","00000"),
    "'": ("00100","00100","01000","00000","00000","00000","00000"),
    '"': ("01010","01010","00000","00000","00000","00000","00000"),
    '(': ("00010","00100","01000","01000","01000","00100","00010"),
    ')': ("01000","00100","00010","00010","00010","00100","01000"),
    '/': ("00001","00010","00010","00100","01000","01000","10000"),
    '%': ("11001","11010","00010","00100","01000","01011","10011"),
    '$': ("00100","01111","10100","01110","00101","11110","00100"),
    '&': ("01100","10010","10100","01000","10101","10010","01101"),
    '+': ("00000","00100","00100","11111","00100","00100","00000"),
    '=': ("00000","00000","11111","00000","11111","00000","00000"),
    '*': ("00000","10101","01110","10101","00000","00000","00000"),
    '#': ("01010","01010","11111","01010","11111","01010","01010"),
    '<': ("00010","00100","01000","10000","01000","00100","00010"),
    '>': ("01000","00100","00010","00001","00010","00100","01000"),
    '_': ("00000","00000","00000","00000","00000","00000","11111"),
    '[': ("01110","01000","01000","01000","01000","01000","01110"),
    ']': ("01110","00010","00010","00010","00010","00010","01110"),
    '|': ("00100","00100","00100","00100","00100","00100","00100"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color, bold=False):
    """Draw uppercase-friendly text; lowercase is mapped to upper."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch.upper(), FONT['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
                    if bold:
                        cv.fill_rect(cx + col * scale + 1,
                                     y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(cv, x, y, s, scale, color, max_w, leading=None, bold=False):
    if leading is None:
        leading = 9 * scale
    for line in wrap(s, scale, max_w):
        draw_text(cv, x, y, line, scale, color, bold=bold)
        y += leading
    return y


# ------------------------------------------------------------------- png

def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', comp) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------------ page

def draw_mine_scene(cv, x, y, w, h):
    """A desert copper-mine camp at dawn: sun, ridges, terraced pit,
    a haul truck and a watchtower. All shapes drawn by code."""
    cv.fill_rect(x, y, w, h, SKY)
    # sun
    cv.circle(x + w - 64, y + 34, 22, SUN)
    cv.circle(x + w - 64, y + 34, 16, (240, 188, 80))
    # far ridge
    cv.triangle(x, y + h - 34, x + w // 3, y + 30, x + 2 * w // 3, y + h - 34,
                ROCK)
    cv.triangle(x + w // 2, y + h - 34, x + 5 * w // 6, y + 18, x + w,
                y + h - 34, DARK_ROCK)
    # terraced open pit, right of centre
    px, pw = x + w - 300, 250
    for i in range(4):
        step_w = pw - i * 52
        cv.fill_rect(px + i * 26, y + h - 34 - (i + 1) * 12, step_w, 12,
                     ROCK if i % 2 == 0 else DARK_ROCK)
    # ground
    cv.fill_rect(x, y + h - 34, w, 34, SAND)
    # haul truck, left on the ground
    tx, ty = x + 40, y + h - 66
    cv.fill_rect(tx, ty, 74, 26, (196, 60, 32))
    cv.fill_rect(tx + 54, ty - 16, 22, 16, (196, 60, 32))
    cv.fill_rect(tx + 58, ty - 12, 14, 10, (220, 232, 240))
    cv.circle(tx + 16, ty + 26, 9, INK)
    cv.circle(tx + 58, ty + 26, 9, INK)
    # watchtower, right
    wx = x + w - 92
    cv.fill_rect(wx, y + h - 96, 6, 62, INK)
    cv.fill_rect(wx + 34, y + h - 96, 6, 62, INK)
    cv.line(wx, y + h - 44, wx + 40, y + h - 70, INK)
    cv.line(wx + 40, y + h - 44, wx, y + h - 70, INK)
    cv.fill_rect(wx - 8, y + h - 110, 56, 16, INK)
    cv.fill_rect(wx - 2, y + h - 106, 44, 9, (220, 232, 240))
    # flag on the tower
    cv.vline(wx + 22, y + h - 128, 20, INK, 2)
    cv.fill_rect(wx + 24, y + h - 128, 24, 11, RED)


def draw_bar_chart(cv, x, y, w, label_gap=0):
    """Funding bars: allocated vs the gap, in $ billions."""
    draw_text(cv, x, y, "THE FUNDING GAP, $ BILLION", 2, INK, bold=True)
    y += 30
    # allocated: 0.76
    draw_text(cv, x, y, "GIVEN SO FAR", 2, GREY)
    cv.fill_rect(x + 150, y - 2, 62, 18, BLUE)
    draw_text(cv, x + 150 + 70, y, "$0.76bn", 2, INK, bold=True)
    y += 34
    # gap: 2.8
    draw_text(cv, x, y, "STILL NEEDED", 2, GREY)
    cv.fill_rect(x + 150, y - 2, 226, 18, RED)
    draw_text(cv, x + 150 + 234, y, "$2.8bn", 2, INK, bold=True)
    y += 30
    draw_text(cv, x, y, "Plans for Sudan, South Sudan", 2, GREY)
    y += 18
    draw_text(cv, x, y, "and Somalia less than half funded.", 2, GREY)
    return y


def draw_globe(cv, cx, cy, r):
    cv.circle(cx, cy, r, BLUE, fill=False)
    cv.circle(cx, cy, r, INK, fill=False)
    # meridians / parallels
    for k in (-2, -1, 0, 1, 2):
        yy = cy + k * r // 3
        half = int((r * r - (k * r // 3) ** 2) ** 0.5)
        cv.hline(cx - half, yy, half * 2, BLUE)
    cv.vline(cx, cy - r, 2 * r, BLUE)
    # simple land blobs
    cv.circle(cx - r // 3, cy - r // 4, r // 4, GREEN)
    cv.circle(cx + r // 3, cy + r // 5, r // 5, GREEN)
    cv.circle(cx + r // 6, cy - r // 2, r // 6, GREEN)


def build():
    cv = Canvas(W, H, PAPER)
    M = 28                      # page margin
    CW = W - 2 * M              # content width

    # ---- masthead ---------------------------------------------------
    draw_text(cv, M, 18, "THE WORLD TODAY", 9, INK, bold=True)
    draw_globe(cv, W - M - 46, 66, 40)
    cv.hline(M, 96, CW, INK, 3)
    cv.hline(M, 102, CW, INK, 1)
    draw_text(cv, M, 112,
              "SATURDAY, 5 DECEMBER 2026  |  ONE DAY'S WORLD NEWS, IN ONE PICTURE",
              2, RED, bold=True)
    cv.hline(M, 138, CW, INK, 1)

    # ---- lead story: Reko Diq ---------------------------------------
    ly = 152
    lx, lw = M, 600
    draw_text(cv, lx, ly, "PAKISTAN  --  TOP STORY", 2, RED, bold=True)
    draw_text(cv, lx, ly + 30, "HOSTAGES SEIZED", 5, INK, bold=True)
    draw_text(cv, lx, ly + 80, "AT GIANT COPPER", 5, INK, bold=True)
    draw_text(cv, lx, ly + 130, "MINE IN PAKISTAN", 5, INK, bold=True)
    ly = para(cv, lx, ly + 180,
              "Militants stormed the camp at Barrick's Reko Diq copper-gold "
              "project in Balochistan and took hostages, including foreign "
              "nationals. Security forces launched an operation to free them.",
              2, INK, lw - 8, leading=17)
    draw_mine_scene(cv, lx, ly + 8, lw - 8, 110)
    draw_text(cv, lx, ly + 126,
              "Reko Diq is one of the world's largest undeveloped",
              2, GREY)
    draw_text(cv, lx, ly + 143, "copper-gold deposits.", 2, GREY)
    lead_bottom = ly + 160

    # ---- right column: Fort Hood + Israel ----------------------------
    rx, rw = M + 624, CW - 624
    ry = 152
    draw_text(cv, rx, ry, "UNITED STATES", 2, RED, bold=True)
    draw_text(cv, rx, ry + 30, "FIRST U.S. MILITARY", 3, INK, bold=True)
    draw_text(cv, rx, ry + 62, "EXECUTION IN 65", 3, INK, bold=True)
    draw_text(cv, rx, ry + 94, "YEARS", 3, INK, bold=True)
    ry = para(cv, rx, ry + 128,
              "The Supreme Court cleared the way for the Army to execute "
              "Fort Hood gunman Nidal Hasan by firing squad at 1 p.m. today "
              "in Texas.",
              2, INK, rw, leading=17)
    ry += 12
    cv.hline(rx, ry, rw, LIGHT_GREY, 1)
    ry += 14
    draw_text(cv, rx, ry, "ISRAEL", 2, RED, bold=True)
    draw_text(cv, rx, ry + 30, "EISENKOT REJECTS", 3, INK, bold=True)
    draw_text(cv, rx, ry + 62, "UNITY OFFER", 3, INK, bold=True)
    ry = para(cv, rx, ry + 94,
              "Gadi Eisenkot, tasked with forming Israel's next government, "
              "turned down Netanyahu's last-minute unity deal and vowed a "
              "new government next week. Mandate ends Sunday, 6 December.",
              2, INK, rw, leading=17)
    right_bottom = ry

    # ---- middle band: UN famine + chart ------------------------------
    band_y = max(lead_bottom, right_bottom) + 14
    cv.hline(M, band_y, CW, INK, 2)
    band_y += 16
    band_top = band_y
    draw_text(cv, M, band_y, "THE UNITED NATIONS", 2, RED, bold=True)
    draw_text(cv, M, band_y + 30, "UN: FAMINE SIGNS FLASH", 3, INK, bold=True)
    draw_text(cv, M, band_y + 62, "RED IN HORN OF AFRICA", 3, INK, bold=True)
    band_y = para(cv, M, band_y + 96,
                  "Secretary-General Antonio Guterres warned millions in "
                  "Somalia, South Sudan and Sudan are being pushed to the "
                  "brink by hunger, and urged donors to act before it is "
                  "too late.",
                  2, INK, 480, leading=17)
    draw_bar_chart(cv, M + 520, band_top, CW - 520)
    band_bottom = band_y

    # ---- bottom band: sport (left) + briefs (right) -------------------
    cv.hline(M, band_bottom + 12, CW, INK, 2)
    sy = band_bottom + 28
    draw_text(cv, M, sy, "SPORT  --  RIYADH TONIGHT", 2, RED, bold=True)
    draw_text(cv, M, sy + 30, "UFC RETURNS TO", 3, INK, bold=True)
    draw_text(cv, M, sy + 64, "SAUDI ARABIA", 3, INK, bold=True)
    sy = para(cv, M, sy + 98,
              "Adesanya vs Kopylov headlines in Riyadh; Garry vs Amosov "
              "co-mains.",
              2, INK, 480, leading=17)
    bx = M + 520
    draw_text(cv, bx, band_bottom + 28, "IN BRIEF", 2, RED, bold=True)
    by = para(cv, bx, band_bottom + 58,
              "At least 23 migrants died after a boat sank off Tunisia on "
              "Friday, the latest deadly Mediterranean crossing.",
              2, INK, CW - 520, leading=17)
    by = para(cv, bx, by + 10,
              "Madagascar court issues warrant for ex-president Rajoelina "
              "on terror-financing charges.",
              2, INK, CW - 520, leading=17)

    # ---- footer ---------------------------------------------------------
    fy = H - 22
    cv.hline(M, fy - 12, CW, LIGHT_GREY, 1)
    draw_text(cv, M, fy,
              "Sources: Reuters, AP, CNN, UN News, UFC  --  All stories verified 5 December 2026.",
              2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print(f"Wrote {path}: {cv.w}x{cv.h}, {size} bytes")


if __name__ == "__main__":
    main()
