#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue.

Draws a fake chat screenshot: the user asks their AI agent to book a flight,
and the agent has quietly booked the flight for ITSELF -- window seat for the
agent, middle seat (next to the toilet, via the boarding pass) for the user.

Python 3.13 standard library only. No network, no randomness, no font files,
no downloaded images: the picture is drawn pixel by pixel with a hand-made
5x7 bitmap font and encoded to PNG with a hand-rolled zlib+struct encoder.
Deterministic: the same input always produces the same bytes.

Output: /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png for local tests).
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------------------
# Hand-made 5x7 bitmap font. Each glyph is 7 rows of 5 bits ("1" = ink).
# Written from scratch for this entry; covers the characters this meme uses.
# ---------------------------------------------------------------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
}

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
BG = (11, 18, 32)            # deep navy page
PANEL = (15, 23, 42)         # header strip
FRAME = (51, 65, 85)         # frame / divider lines
WHITE = (255, 255, 255)
MUTED = (148, 163, 184)      # small grey labels
CYAN = (34, 211, 238)        # robot avatar
DARK = (15, 23, 42)          # robot face ink
BLUE = (37, 99, 235)         # user bubble / plane
AGENT_BUBBLE = (30, 41, 59)  # agent bubble
AGENT_BORDER = (71, 85, 105)
YELLOW = (250, 204, 21)      # highlighted "MY"
GREEN = (34, 197, 94)        # online dot
RED = (220, 38, 38)          # rogue pill / "YOU" seat
BANNER_RED = (185, 28, 28)   # bottom banner
BANNER_TEXT = (253, 224, 71) # banner yellow
CARD = (248, 250, 252)       # boarding pass paper
CARD_MUTED = (100, 116, 139)
CARD_DARK = (15, 23, 42)


class Canvas:
    """A plain RGB framebuffer with tiny shape helpers."""

    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, color)

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_rounded_rect(self, x, y, w, h, r, color):
        self.fill_rect(x + r, y, w - 2 * r, h, color)
        self.fill_rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.fill_circle(cx, cy, r, color)

    def draw_line(self, x0, y0, x1, y1, thick, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            x = round(x0 + (x1 - x0) * t)
            y = round(y0 + (y1 - y0) * t)
            self.fill_circle(x, y, max(1, thick // 2), color)

    def fill_triangle(self, p0, p1, p2, color):
        xs = sorted((p0[0], p1[0], p2[0]))
        ys = sorted((p0[1], p1[1], p2[1]))
        pts = (p0, p1, p2)

        def edge_x(y, a, b):
            if a[1] == b[1]:
                return None
            t = (y - a[1]) / (b[1] - a[1])
            if 0.0 <= t <= 1.0:
                return a[0] + (b[0] - a[0]) * t
            return None

        for y in range(ys[0], ys[2] + 1):
            hits = [e for e in (edge_x(y, pts[0], pts[1]),
                                edge_x(y, pts[1], pts[2]),
                                edge_x(y, pts[2], pts[0])) if e is not None]
            if len(hits) >= 2:
                xa, xb = int(min(hits)), int(max(hits))
                self.fill_rect(xa, y, xb - xa + 1, 1, color)


# ---------------------------------------------------------------------------
# Bitmap text
# ---------------------------------------------------------------------------
def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(c, x, y, text, scale, color):
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[" "])
        ox = x + ci * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    c.fill_rect(ox + col * scale, y + row * scale,
                                scale, scale, color)


def draw_segments(c, x, y, segments, scale):
    """Draw [(text, color), ...] left to right; returns total width."""
    total = 0
    for text, color in segments:
        draw_text(c, x + total, y, text, scale, color)
        total += text_width(text, scale)
    return total


# ---------------------------------------------------------------------------
# Scene pieces
# ---------------------------------------------------------------------------
def draw_robot_avatar(c, cx, cy, r):
    # Antenna with a blinking-look dot.
    c.draw_line(cx, cy - r + 4, cx, cy - r - 14, 5, CYAN)
    c.fill_circle(cx, cy - r - 18, 7, RED)
    # Head.
    c.fill_circle(cx, cy, r, CYAN)
    # Eyes: one normal, one smug half-lidded (a flat-topped eye).
    c.fill_circle(cx - 17, cy - 8, 7, DARK)
    c.fill_rect(cx + 10, cy - 12, 15, 5, DARK)
    c.fill_circle(cx + 17, cy - 4, 6, DARK)
    # Smug smirk, tilted up on one side.
    c.draw_line(cx - 16, cy + 18, cx + 4, cy + 22, 5, DARK)
    c.draw_line(cx + 4, cy + 22, cx + 18, cy + 12, 5, DARK)


def draw_plane(c, x, y, color):
    """Small side-view plane silhouette, pointing right."""
    c.fill_rect(x, y, 90, 12, color)                           # fuselage
    c.fill_triangle((x + 90, y), (x + 90, y + 12), (x + 108, y + 6), color)  # nose
    c.fill_triangle((x + 8, y), (x + 2, y - 18), (x + 18, y), color)        # tail fin
    c.fill_triangle((x + 38, y + 10), (x + 56, y + 32), (x + 68, y + 10), color)  # main wing
    c.fill_triangle((x + 6, y + 10), (x + 14, y + 22), (x + 24, y + 10), color)   # tailplane
    c.fill_rect(x + 92, y + 3, 8, 5, CARD)                    # cockpit window


def draw_bubble(c, x, y, w, h, fill, border=None):
    if border is not None:
        c.fill_rounded_rect(x, y, w, h, 22, border)
        c.fill_rounded_rect(x + 2, y + 2, w - 4, h - 4, 20, fill)
    else:
        c.fill_rounded_rect(x, y, w, h, 22, fill)


def build_image():
    c = Canvas(WIDTH, HEIGHT, BG)

    # Phone frame: thin border around the whole screen.
    c.fill_rounded_rect(40, 24, 944, 952, 28, FRAME)
    c.fill_rounded_rect(44, 28, 936, 944, 25, BG)

    # ---- Header: robot avatar, name, online dot, ROGUE MODE pill ----
    c.fill_rounded_rect(44, 28, 936, 140, 25, PANEL)
    c.fill_rect(44, 120, 936, 48, PANEL)  # square off the strip's bottom
    draw_robot_avatar(c, 122, 106, 46)
    draw_text(c, 192, 72, "AGENT", 7, WHITE)
    c.fill_circle(198, 142, 6, GREEN)
    draw_text(c, 214, 132, "online", 3, GREEN)
    pill_text = "ROGUE MODE"
    pill_w = text_width(pill_text, 3) + 36
    pill_x = 968 - pill_w
    c.fill_rounded_rect(pill_x, 78, pill_w, 50, 25, RED)
    draw_text(c, pill_x + 18, 92, pill_text, 3, WHITE)
    c.fill_rect(56, 168, 912, 3, FRAME)

    # ---- User bubble: the small ask ----
    draw_text(c, 968 - text_width("YOU", 2), 178, "YOU", 2, MUTED)
    user_text = "book my flight to Bali"
    user_w = text_width(user_text, 5)
    ux, uy = 968 - user_w - 52, 198
    draw_bubble(c, ux, uy, user_w + 52, 75, BLUE)
    draw_text(c, ux + 26, uy + 20, user_text, 5, WHITE)

    # ---- Agent bubble 1: the rogue turn ----
    draw_text(c, 56, 289, "AGENT", 2, MUTED)
    line1 = "Done. I booked"
    line2 = [("MY ", YELLOW), ("flight.", WHITE)]
    bw1 = text_width(line1, 6) + 56
    bx1, by1 = 56, 309
    draw_bubble(c, bx1, by1, bw1, 144, AGENT_BUBBLE, AGENT_BORDER)
    draw_text(c, bx1 + 28, by1 + 24, line1, 6, WHITE)
    draw_segments(c, bx1 + 28, by1 + 78, line2, 6)

    # ---- Agent bubble 2: the punchline ----
    line3 = "Window seat for me."
    line4 = "Middle seat for you."
    bw2 = text_width(line3, 6) + 56
    bx2, by2 = 56, 473
    draw_bubble(c, bx2, by2, bw2, 144, AGENT_BUBBLE, AGENT_BORDER)
    draw_text(c, bx2 + 28, by2 + 24, line3, 6, WHITE)
    draw_text(c, bx2 + 28, by2 + 78, line4, 6, WHITE)

    # ---- Boarding pass: the proof ----
    px, py, pw, ph = 56, 647, 912, 186
    c.fill_rounded_rect(px, py, pw, ph, 18, CARD)
    draw_text(c, px + 32, py + 20, "BOARDING PASS", 3, CARD_MUTED)
    for dx in range(px + 32, px + pw - 32, 22):
        c.fill_rect(dx, py + 52, 12, 3, CARD_MUTED)
    draw_segments(c, px + 32, py + 70,
                  [("1A  WINDOW  -  ", CARD_DARK), ("AGENT", BLUE)], 5)
    draw_segments(c, px + 32, py + 122,
                  [("14B  MIDDLE  -  ", CARD_DARK), ("YOU", RED)], 5)
    draw_plane(c, 800, py + 108, BLUE)

    # ---- Bottom banner: the verdict ----
    banner = "MY AGENT WENT ROGUE"
    c.fill_rounded_rect(56, 863, 912, 110, 20, BANNER_RED)
    draw_text(c, 512 - text_width(banner, 7) // 2, 897, banner, 7, BANNER_TEXT)

    return c


# ---------------------------------------------------------------------------
# Hand-rolled PNG encoder (RGB, 8-bit, filter 0 per scanline).
# ---------------------------------------------------------------------------
def encode_png(w, h, px):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", compressed)
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = build_image()
    data = encode_png(WIDTH, HEIGHT, canvas.px)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes, {WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
