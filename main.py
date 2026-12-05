#!/usr/bin/env python3
"""news-image-dec5: front-page poster of Saturday 5 December 2026 world news.

Pure standard library. Draws a 1024x1024 PNG by hand (zlib + struct, no Pillow,
no network, no randomness, no timestamps) so two runs are byte-identical.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   ->  out/entry.png
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 232)   # newsprint cream
INK = (22, 22, 22)        # near-black ink
RED = (168, 24, 24)       # kicker / accent red
GREY = (96, 90, 80)       # secondary text
LIGHT = (214, 206, 190)   # hairline rules

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank. Uppercase,
# digits and common punctuation only; all poster copy is set in capitals.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ":": ("00000", "01100", "00000", "00000", "01100", "00000", "00000"),
    ";": ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, c):
    s = s.upper()  # the bitmap font carries capitals only
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    cv.rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def draw_center(cv, cx, y, s, scale, c):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_w, scale):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, max_w, scale, c, leading, max_lines=None):
    lines = wrap(s, max_w, scale)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * leading, ln, scale, c)
    return y + len(lines) * leading


# ---------------------------------------------------------------- stories
# All six items were reported on Friday 5 December 2026 (Xinhua daily briefing,
# Reuters world summary, Al Jazeera, AP via The Manila Times).
LEAD = {
    "kicker": "INDONESIA  -  UNREST",
    "headline": "AT LEAST 62 KILLED IN UNREST ACROSS PAPUA",
    "summary": ("Police say at least 62 people have been killed in days of violent "
                "incidents across Indonesia's Papua region. Unrest erupted on Tuesday "
                "and order is slowly returning in some areas, police said."),
}

STORIES = [
    {
        "kicker": "RUSSIA  -  BLAST",
        "headline": "FIVE DIE IN FIRE AT RUSSIAN NUCLEAR CENTRE",
        "summary": ("Five staff died after a powder charge self-detonated at the "
                    "Sarov research centre. Officials say there was no radiation "
                    "threat."),
    },
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "US DESTROYS SECOND IRANIAN SEA DRONE",
        "summary": ("US forces destroyed another Iranian sea drone said to be laying "
                    "mines in the Strait of Hormuz, the second such strike in a week."),
    },
    {
        "kicker": "DAVOS  -  ECONOMY",
        "headline": "LAGARDE ELECTED TO CHAIR WORLD ECONOMIC FORUM",
        "summary": ("The WEF board unanimously chose the ECB president as its next "
                    "chair. She steps down from the ECB in February and starts in "
                    "March."),
    },
    {
        "kicker": "UNITED STATES",
        "headline": "BOLTON SENTENCED TO SIX MONTHS IN PRISON",
        "summary": ("Former national security adviser John Bolton was sentenced on "
                    "Friday to six months in federal prison for sending classified "
                    "information to relatives."),
    },
    {
        "kicker": "MEDITERRANEAN",
        "headline": "AT LEAST 23 MIGRANTS DIE AS BOAT SINKS OFF TUNISIA",
        "summary": ("At least 23 migrants from sub-Saharan Africa died when their "
                    "boat sank off the Tunisian coast, a migrant rights group said, "
                    "in the latest deadly Mediterranean crossing."),
    },
]


def draw_card(cv, x, y, w, story, head_scale=3, head_lead=30):
    # red kicker with a small square bullet
    cv.rect(x, y + 2, 10, 10, RED)
    draw_text(cv, x + 18, y, story["kicker"], 2, RED)
    y += 30
    y = draw_para(cv, x, y, story["headline"], w, head_scale, INK,
                  head_lead, max_lines=3)
    y += 8
    draw_para(cv, x, y, story["summary"], w, 2, GREY, 20, max_lines=5)


def draw():
    cv = Canvas(W, H, PAPER)
    m = 40                      # side margin
    cw = W - 2 * m              # content width = 944

    # ---- masthead ----
    y = 34
    draw_center(cv, W // 2, y, "THE WORLD TODAY", 7, INK)
    y += 7 * 7 + 16             # glyph height 49 + gap
    cv.hline(m, y, cw, INK, 4)
    y += 10
    cv.hline(m, y, cw, INK, 1)
    y += 16
    draw_center(cv, W // 2, y, "SATURDAY  5  DECEMBER  2026", 3, RED)
    y += 3 * 7 + 16
    cv.hline(m, y, cw, INK, 2)
    y += 22

    # ---- lead story, full width ----
    draw_card(cv, m, y, cw, LEAD, head_scale=4, head_lead=38)
    y += 30 + 38 * 2 + 8 + 20 * 3 + 26   # kicker + 2 headline lines + summary
    cv.hline(m, y, cw, INK, 2)
    y += 24

    # ---- grid: 2 columns x 2 rows ----
    gap = 32
    col_w = (cw - gap) // 2
    row_h = 218
    for i, st in enumerate(STORIES[:4]):
        cx = m + (i % 2) * (col_w + gap)
        cy = y + (i // 2) * row_h
        draw_card(cv, cx, cy, col_w, st)
        if i % 2 == 0:
            cv.vline(cx + col_w + gap // 2, cy, row_h - 24, LIGHT, 1)
    y += 2 * row_h
    cv.hline(m, y - 8, cw, INK, 2)

    # ---- fifth story, full width at the foot ----
    draw_card(cv, m, y + 6, cw, STORIES[4], head_scale=3, head_lead=30)
    y = y + 6 + 30 + 30 * 2 + 8 + 20 * 3

    # ---- footer ----
    fy = H - 52
    cv.hline(m, fy, cw, INK, 1)
    draw_center(cv, W // 2, fy + 12,
                "SOURCES: XINHUA  -  REUTERS  -  AL JAZEERA  -  AP", 2, GREY)
    return cv


# ---------------------------------------------------------------- PNG
def png_bytes(cv):
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * stride:(yy + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
