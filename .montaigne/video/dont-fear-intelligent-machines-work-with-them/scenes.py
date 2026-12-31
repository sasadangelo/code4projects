"""
The scenes of "Don't Fear Intelligent Machines", drawn with video_kit: one function per scene of script.md.

The long version's sizes are written for 1920×1080, the short's for 1080×1920, and multiplied by f.u. Each scene is cut
in phases, one per group of spoken lines (phase()). The tokens, their numbers and the sizes of the matrices are Llama 3.1's,
from the post; the vectors with three numbers, the scores and the points in space are examples, and the sums are exact.
"""

import math
from functools import lru_cache

from video_kit import Frame, clamp, ease, ease_out, pop

GREEN = "#4ade80"
RED = "#f87171"
ORANGE = "#fb923c"
PINK = "#f472b6"
INK = "#0c1016"
IMG = "assets/img/what-you-call-ai-isnt-that-intelligent-"

WORDS = ["Who", "is", "bigger", ",", "a", "dog", "or", "a", "cat", "?"]
SWAPPED = ["Who", "is", "bigger", ",", "a", "cat", "or", "a", "dog", "?"]
IDS = [15546, 374, 11493, 11, 264, 5679, 477, 264, 8415, 30]
STOPS = ["tokenizer", "embedding", "position", "decoder", "unembedding", "softmax", "sampling"]
COLOURS = ["accent2", "accent3", "accent4", "accent", ORANGE, PINK, GREEN]
CANDIDATES = [("A", 4.0, (1, 1, 1)), ("The", 2.5, (1, 0.5, 0)), ("Dog", 1.5, (0.5, 0, 0.5))]
ANSWER = ["A", "dog", "is", "usually", "bigger", "than", "a", "cat", "."]
DOG, CAT = (0.8, 0.3, 0.5), (0.7, 0.4, 0.6)
P5, P8 = (0.1, 0.2, 0.0), (0.0, -0.1, 0.3)


# ------------------------------------------------------------------------------------------------ helpers


def phase(f: Frame, first: int, after: int | None = None) -> float:
    """1 while lines first … after-1 are said (after: the line that starts the next phase), fading in and out."""
    start = -1.0 if first == 0 else f.cue(first).start - 0.25
    end = f.duration + 1 if after is None else f.cue(after).start - 0.05
    return f.during(start, end, 0.35)


def title(f: Frame, value, alpha=1.0, y=165, colour="text", size=58):
    f.text(value, f.cx, y * f.u, size * f.u, colour, alpha=alpha)


def linear(x):
    return clamp(x)


def noise(k):
    v = math.sin(k * 12.9898 + 4.1) * 43758.5453
    return v - math.floor(v)


def value(k):
    """A number of a matrix, the same in every frame (illustrative)."""
    return f"{(noise(k) * 2 - 1) * 0.09:+.3f}".replace("-", "−").replace("+", " ")


def triple(v):
    return "(" + ", ".join(f"{x:g}".replace("-", "−") for x in v) + ")"


def tenths(v):
    return "(" + ", ".join(f"{x:.1f}".replace("-", "−") for x in v) + ")"


def add(a, b):
    return tuple(round(x + y, 1) for x, y in zip(a, b))


def softmax(t):
    e = [math.exp(score / t) for _, score, _ in CANDIDATES]
    return [x / sum(e) for x in e]


def percent(p):
    if p > 0.9995 or p <= 0.0005:
        return "≈100%" if p > 0.5 else "≈0%"
    return "<1%" if p < 0.0095 else f"{100 * p:.0f}%"


def stops(f: Frame, current, alpha=1.0):
    """The seven steps along the top: the ones done, the current one, the ones to come."""
    s = f.u
    for k, name in enumerate(STOPS):
        x = (400 + 230 * k) * s
        on = k == current
        if k:
            f.line(x - 205 * s, 88 * s, x - 25 * s, 88 * s, COLOURS[k] if k <= current else "border", 4 * s, alpha)
        f.circle(x, 88 * s, (13 if on else 8) * s, fill=COLOURS[k] if k <= current else "border", alpha=alpha)
        f.text(name, x, 48 * s, (30 if on else 25) * s, COLOURS[k] if on else "muted", "bold" if on else "semibold", alpha=alpha * (1 if on else 0.75))


def token_row(f: Frame, y, words=WORDS, shown=None, ids=None, word_alpha=1.0, lit=(), colour="accent2", w=150, gap=20, h=92, size=40, places=None):
    """The tokens of a question, each in its box; ids and places (functions of k) are the numbers under them. Returns the centres."""
    s = f.u
    n = len(words)
    x0 = f.cx - (n * w + (n - 1) * gap) * s / 2
    centres = []
    for k, word in enumerate(words):
        a = shown(k) if shown else 1.0
        cx = x0 + (k * (w + gap) + w / 2) * s
        centres.append(cx)
        c = "accent4" if k in lit else colour
        f.rect(cx - w * s / 2, y * s - h * s / 2, w * s, h * s, 16 * s, fill="surface", stroke=c, width=(6 if k in lit else 3) * s, alpha=a)
        f.text(word, cx, y * s, size * s, "accent4" if k in lit else "text", alpha=a * word_alpha)
        if ids:
            f.text(str(IDS[k]), cx, (y + h * 0.5 + 40) * s, 38 * s, "accent4" if k in lit else colour, "bold", alpha=ids(k), mono=True)
        if places:
            f.text(str(k), cx, (y + h * 0.5 + 32) * s, 34 * s, "accent4" if k in lit else "muted", "bold", alpha=places(k), mono=True)
    return centres


def matrix(f: Frame, x, y, w, rows, alpha=1.0, colour="accent3", lit=None, lit_on=0.0, size=30, step=58, cols=5, seed=0, fill=1.0, names=None):
    """A huge matrix, a few rows of it: rows are the token numbers (None for …); the row lit stands out."""
    s = f.u
    h = (len(rows) * step + 24) * s
    f.rect(x, y, w, h, 14 * s, fill="surface", stroke=colour, width=4 * s, alpha=alpha)
    cell = w / (cols + 1)
    for r, row in enumerate(rows):
        yy = y + (12 + step * (r + 0.5)) * s
        a = alpha * clamp(fill * len(rows) - r)
        on = row is not None and row == lit
        if on:
            f.rect(x + 6 * s, yy - step * 0.46 * s, w - 12 * s, step * 0.92 * s, 10 * s, fill="accent4", alpha=0.25 * lit_on * a)
            f.rect(x + 6 * s, yy - step * 0.46 * s, w - 12 * s, step * 0.92 * s, 10 * s, stroke="accent4", width=4 * s, alpha=lit_on * a)
        name = "…" if row is None else (names[row] if names and row in names else f"{row:,}" if row > 99999 else str(row))
        f.text(name, x - 24 * s, yy, size * s, "accent4" if on and lit_on > 0.5 else "muted", "bold", "right", a, mono=True)
        dim = 1 - 0.65 * (lit_on if not on else 0)
        for c in range(cols + 1):
            if row is None:
                shown = "…" if c % 2 == 0 else ""
            elif c == cols - 1:
                shown = "…"
            elif row == 5679 and seed == 0:
                shown = [" 0.012", "−0.080", " 0.033", " 0.007", "…", " 0.051"][c] if cols == 5 else ([" 0.012", "−0.080"] + ["…", " 0.051"])[c]
            else:
                shown = value(seed + row * 7 + c)
            f.text(shown, x + (c + 0.5) * cell, yy, size * s, "accent4" if on and lit_on > 0.5 else "text", "semibold", alpha=a * dim * 0.9, mono=True)
    return h


class Space:
    """Three dimensions, turning slowly: at(x, y, z) gives the point on the screen."""

    def __init__(self, f: Frame, cx, cy, scale, turn=0.0, swing=0.35, base=0.6):
        self.f, self.cx, self.cy, self.scale = f, cx, cy, scale
        self.a = base + swing * math.sin(f.t * 0.35 + turn)

    def at(self, p):
        x, y, z = p
        c, d = math.cos(self.a), math.sin(self.a)
        u, v = x * c - z * d, x * d + z * c
        return self.cx + u * self.scale, self.cy - (y * 0.94 - v * 0.34) * self.scale

    def axes(self, alpha=1.0, size=1.0, origin=(0, 0, 0)):
        s = self.f.u
        ox, oy, oz = origin
        for p in ((ox + size, oy, oz), (ox, oy + size, oz), (ox, oy, oz + size)):
            self.f.arrow(*self.at(origin), *self.at(p), "muted", 4 * s, alpha, head=22 * s)
        for k in range(1, 5):  # the floor
            q = k / 4 * size
            self.f.line(*self.at((ox + q, oy, oz)), *self.at((ox + q, oy, oz + size)), "border", 2 * s, alpha * 0.7)
            self.f.line(*self.at((ox, oy, oz + q)), *self.at((ox + size, oy, oz + q)), "border", 2 * s, alpha * 0.7)

    def dot(self, p, r, colour, alpha=1.0, name="", size=36, dx=0, dy=-38, align="center"):
        s = self.f.u
        x, y = self.at(p)
        self.f.circle(x, y, r * s, fill=colour, alpha=alpha)
        if name:
            self.f.text(name, x + dx * s, y + dy * s, size * s, colour, "bold", align, alpha)
        return x, y


CLUSTERS = [("animals", (0.72, 0.62, 0.25), "accent4"), ("vehicles", (0.15, 0.12, 0.75), "accent2"),
            ("history", (0.10, 0.80, 0.15), ORANGE), ("music", (0.60, 0.95, 0.55), GREEN), ("science", (0.95, 0.15, 0.55), PINK)]  # fmt: skip


@lru_cache(maxsize=1)
def cloud():
    points = []
    for k, (_, centre, colour) in enumerate(CLUSTERS):
        for n in range(42):
            i = k * 200 + n * 3
            spread = [(noise(i + j) + noise(i + j + 77) - 1) * 0.20 for j in range(3)]
            points.append((tuple(c + d for c, d in zip(centre, spread)), colour))
    return points


def power(f: Frame, x, y, size, exponent, colour="text", alpha=1.0):
    """e to a power, its left edge at x; returns the width."""
    f.text("e", x, y, size, colour, "bold", "left", alpha)
    w = f.measure("e", size)
    f.text(exponent, x + w + size * 0.04, y - size * 0.38, size * 0.6, colour, "bold", "left", alpha)
    return w + size * 0.04 + f.measure(exponent, size * 0.6)


def bar(f: Frame, x, y, w, h, share, colour, alpha=1.0):
    f.rect(x, y - h / 2, w, h, h / 2, fill="surface", alpha=alpha)
    if share > 0:
        f.rect(x, y - h / 2, max(h * 0.4, w * share), h, min(h / 2, max(h * 0.2, w * share / 2)), fill=colour, alpha=alpha)


def cross(f: Frame, x, y, size, alpha=1.0, colour=RED):
    h = size * 0.4
    f.line(x - h, y - h, x + h, y + h, colour, size * 0.13, alpha)
    f.line(x + h, y - h, x - h, y + h, colour, size * 0.13, alpha)


def dog(f: Frame, cx, cy, size, colour="#d6a46c", alpha=1.0):
    """A sitting dog, from the side."""
    if alpha <= 0:
        return
    k = size / 100
    at = lambda pts: [(cx + x * k, cy + y * k) for x, y in pts]  # noqa: E731
    with f.group(alpha=alpha):
        f.path(at([(22, 40), (44, 34), (54, 12)]), colour, 8 * k, smooth=True)  # the tail
        f.path(at([(-22, -14), (4, -14), (26, 12), (33, 30), (30, 49), (-20, 49)]), None, 0, close=True, fill=colour, smooth=False)
        f.circle(cx + 14 * k, cy + 30 * k, 19 * k, fill=colour)
        f.rect(cx - 24 * k, cy - 6 * k, 13 * k, 54 * k, 6 * k, fill=colour)
        f.rect(cx - 32 * k, cy + 40 * k, 20 * k, 9 * k, 4 * k, fill=colour)
        f.circle(cx - 14 * k, cy - 30 * k, 21 * k, fill=colour)
        f.rect(cx - 50 * k, cy - 34 * k, 34 * k, 20 * k, 9 * k, fill=colour)
        f.circle(cx - 48 * k, cy - 30 * k, 5 * k, fill="#5b3a1e")
        f.circle(cx - 21 * k, cy - 36 * k, 3.4 * k, fill=INK)
        f.path(at([(-8, -50), (8, -44), (10, -18), (0, -12), (-6, -28)]), None, 0, close=True, fill="#a87745")


def chat(f: Frame, x, y, w, h, alpha=1.0):
    s = f.u
    f.rect(x, y, w, h, 28 * s, fill="surface", stroke="border", width=3 * s, alpha=alpha)
    for k, colour in enumerate((RED, "accent4", GREEN)):
        f.circle(x + (36 + 32 * k) * s, y + 34 * s, 9 * s, fill=colour, alpha=alpha)


def bubble(f: Frame, words, x, y, size, side="left", fill="border", colour="text", alpha=1.0, shown=99, full=""):
    """A message from its top corner; the first words of it, in a bubble as wide as the full text."""
    w = f.measure(full or words, size, "semibold")
    pad = size * 0.7
    bx = x if side == "left" else x - w - 2 * pad
    f.rect(bx, y, w + 2 * pad, size * 2.1, size * 0.9, fill=fill, alpha=alpha)
    f.text(" ".join(words.split()[:shown]), bx + pad, y + size * 1.05, size, colour, "semibold", "left", alpha)


def slabs(f: Frame, x, y, w, h, n, alpha=1.0, done=0.0, colour="accent"):
    """The decoder's layers, side by side; done (0 to 1) is how far the vectors have gone."""
    step = w / n
    for k in range(n):
        on = done * n > k
        f.rect(x + k * step, y, step * 0.62, h, step * 0.2, fill=colour, alpha=alpha * (0.95 if on else 0.3))


def rows_table(f: Frame, x, y, w, step, words, alpha=1.0, lit=None, lit_on=0.0, colour="accent3", size=30, mix=0.0):
    """One vector per token: the token on the left, its numbers in the row."""
    s = f.u
    for r, word in enumerate(words):
        yy = y + r * step * s
        a = alpha * (1 if lit is None or r == lit else 1 - 0.78 * lit_on)
        c = "accent4" if r == lit and lit_on > 0.5 else colour
        f.text(word, x - 20 * s, yy, size * s, "accent4" if r == lit and lit_on > 0.5 else "text", "bold", "right", a)
        f.rect(x, yy - step * 0.41 * s, w, step * 0.82 * s, 8 * s, fill="surface", stroke=c, width=3 * s, alpha=a)
        cols = 4 if w < 600 * s else 5
        for c_ in range(cols):
            shown = "…" if c_ == cols - 2 else value(900 + r * 11 + c_ + int(mix) * 37)
            f.text(shown, x + w * (c_ + 0.5) / cols, yy, size * 0.88 * s, "text", "semibold", alpha=a * 0.85, mono=True)


def wheel(f: Frame, cx, cy, r, shares, angle, alpha=1.0, size=60):
    """A wheel with one slice per token, as wide as its probability; the pointer is at the top."""
    import skia

    if alpha <= 0:
        return
    start = angle - 90
    box = skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r)
    for name, share, colour in shares:
        sweep = 360 * share
        path = skia.Path()
        path.moveTo(cx, cy)
        path.arcTo(box, start, sweep, False)
        path.close()
        f.canvas.drawPath(path, f._paint(colour, alpha))
        f.canvas.drawPath(path, f._paint(INK, alpha, 5 * f.u))
        middle = math.radians(start + sweep / 2)
        far, big = (0.80, 0.55) if share < 0.1 else (0.62, 1.0)
        f.text(name, cx + math.cos(middle) * r * far, cy + math.sin(middle) * r * far, size * big, INK, alpha=alpha)
        start += sweep
    f.circle(cx, cy, r * 0.1, fill=INK, alpha=alpha)
    f.path([(cx - 26 * f.u, cy - r - 44 * f.u), (cx + 26 * f.u, cy - r - 44 * f.u), (cx, cy - r + 14 * f.u)], None, 0, alpha, close=True, fill="text")


# ------------------------------------------------------------------------------------------- the long video


def question(f: Frame):
    """1. A chat, then its inside: only numbers; the real model and the seven steps of the journey."""
    s = f.u
    a = phase(f, 0, 5)
    with f.group(alpha=a):
        inside = f.on(2, 0.8)
        chat(f, 360 * s, 170 * s, 1200 * s, 720 * s)
        for r in range(9):  # the numbers behind the chat
            for c in range(9):
                f.text(value(r * 9 + c + int(f.t * 2) * (1 if (r + c) % 5 == 0 else 0)), (442 + 129 * c) * s, (280 + 66 * r) * s, 30 * s, "accent",
                       "regular", alpha=0.75 * inside * clamp(inside * 14 - r), mono=True)  # fmt: skip
        front = 1 - inside
        bubble(f, "Who is bigger, a dog or a cat?", 1510 * s, 300 * s, 46 * s, "right", "accent2", INK, f.since(0, 0.3) * front)
        full = "A dog is usually bigger than a cat."
        bubble(f, full, 410 * s, 480 * s, 46 * s, alpha=f.on(1, 0.3) * front, shown=int(1 + 3.2 * max(0, f.t - f.cue(1).start)), full=full)
        what = f.on(3)
        f.rect(660 * s, 330 * s, 600 * s, 400 * s, 30 * s, fill=INK, stroke="border", width=3 * s, alpha=what)
        dog(f, 860 * s, 540 * s, 230 * s, alpha=what)
        f.text("?", 1100 * s, 530 * s, 230 * s, "accent4", alpha=f.on(3, delay=0.5, easing=pop))
        f.text("where does the answer come from?", f.cx, 975 * s, 56 * s, "accent4", alpha=f.on(4))

    b = phase(f, 5)
    with f.group(alpha=b):
        f.text("Who is bigger, a dog or a cat?", f.cx, 250 * s, 64 * s, alpha=f.on(5))
        for k, name in enumerate(STOPS):
            x, shown = (240 + 240 * k) * s, f.on(5, 0.4, delay=1.0 + 0.25 * k)
            if k:
                f.line(x - 180 * s, 540 * s, x - 60 * s, 540 * s, "border", 6 * s, shown)
            f.circle(x, 540 * s, 48 * s, fill="surface", stroke=COLOURS[k], width=6 * s, alpha=shown)
            f.text(str(k + 1), x, 540 * s, 46 * s, COLOURS[k], alpha=shown)
            f.text(name, x, 635 * s, 34 * s, "muted", "semibold", alpha=shown)
        f.text("Llama 3.1 8B", f.cx, 840 * s, 84 * s, "accent", alpha=f.on(6))
        f.text("an open model from Meta, its files are on Hugging Face", f.cx, 930 * s, 40 * s, "muted", "semibold", alpha=f.on(6, delay=1.6))


def tokenizer(f: Frame):
    """2. The question becomes ten tokens, and the tokens ten numbers of the vocabulary."""
    s = f.u
    stops(f, 0)
    first = 1 - f.on(1, 0.4)
    f.text("Who is bigger, a dog or a cat?", f.cx, 330 * s, 80 * s, alpha=first)
    f.text("only numbers", f.cx, 560 * s, 72 * s, "accent2", alpha=f.on(0, delay=1.8) * first)
    if f.t < f.cue(1).start:
        return
    a = f.on(1)
    title(f, "The tokenizer", a)
    away = f.on(8, 0.8, delay=0.4)  # the words go, the numbers stay
    lit = (5, 8) if f.current == 5 else (4, 7) if f.current == 6 else ()
    token_row(f, 340, shown=lambda k: f.on(1, 0.4, delay=0.5 + 0.12 * k) * (1 - 0.7 * away), ids=lambda k: f.on(4, 0.4, delay=1.0 + 0.15 * k),
              word_alpha=1 - away, lit=lit)  # fmt: skip
    f.text("10 tokens", f.cx, 560 * s, 90 * s, "accent2", alpha=f.on(2, delay=2.6) * (1 - f.on(3, 0.3)))

    b = phase(f, 3, 4)
    split = f.on(3, 0.6, delay=2.0)
    f.text("tokenization", f.cx, 660 * s, 84 * s, alpha=b * (1 - split))
    f.label("token", f.cx - (150 + 50 * split) * s, 660 * s, 80 * s, "accent2", alpha=b * split)
    f.label("ization", f.cx + (150 + 50 * split) * s, 660 * s, 80 * s, "accent2", alpha=b * split)
    f.text("a rarer word: two tokens", f.cx, 820 * s, 44 * s, "muted", "semibold", alpha=b * split)

    c = phase(f, 4, 8)
    f.rect(460 * s, 590 * s, 1000 * s, 400 * s, 22 * s, fill="surface", stroke="border", width=3 * s, alpha=c)
    f.text("the vocabulary", f.cx, 640 * s, 42 * s, "muted", "semibold", alpha=c)
    entries = sorted({(i, w) for i, w in zip(IDS, WORDS)})
    for k, (number, word) in enumerate(entries):
        x, y = (560 + 480 * (k // 5)) * s, (705 + 58 * (k % 5)) * s
        on = (f.current == 5 and word in ("dog", "cat")) or (f.current == 6 and word == "a")
        f.text(str(number), x + 130 * s, y, 40 * s, "accent4" if on else "accent2", "bold", "right", c, mono=True)
        f.text(word, x + 175 * s, y, 42 * s, "accent4" if on else "text", "bold", "left", c)
    full = f.on(7, delay=1.6) * c
    f.rect(1030 * s, 922 * s, 400 * s, 60 * s, 10 * s, fill="surface", alpha=full)
    f.text("… 128,256 entries", 1235 * s, 940 * s, 42 * s, "accent4", alpha=full)
    f.text("this is all the model sees", f.cx, 640 * s, 64 * s, "accent2", alpha=f.on(8, delay=1.6))


ROWS = [0, 1, 2, None, 5678, 5679, 5680, None, 128254, 128255]


def embedding(f: Frame):
    """3. The embedding matrix: a row per token; row 5679 comes out, a vector; ten vectors for ten tokens."""
    s = f.u
    stops(f, 1)
    a = phase(f, 0, 1)
    f.text("dog", 600 * s, 500 * s, 150 * s, "text", alpha=a)
    f.arrow(780 * s, 500 * s, 980 * s, 500 * s, "muted", 10 * s, a, f.on(0), head=40 * s)
    f.text("5679", 1260 * s, 500 * s, 190 * s, "accent2", alpha=a * f.on(0), mono=True)
    f.text("just a label", 1260 * s, 670 * s, 60 * s, "muted", "semibold", alpha=a * f.on(0, delay=1.8))

    b = phase(f, 1, 7)
    with f.group(alpha=b):
        title(f, "The embedding matrix", f.on(1))
        out = f.on(4, 0.8, delay=0.8)
        matrix(f, 640 * s, 285 * s, 1000 * s, ROWS, 1.0, lit=5679, lit_on=out, step=52, size=30, fill=f.on(1, 1.6, delay=0.4))
        f.text("128,256", 200 * s, 520 * s, 72 * s, "accent3", alpha=f.on(2, delay=3.0))
        f.text("rows", 200 * s, 590 * s, 48 * s, "accent3", alpha=f.on(2, delay=3.0))
        f.text("one per token", 200 * s, 650 * s, 36 * s, "muted", "semibold", alpha=f.on(2, delay=0.8))
        f.arrow(400 * s, 560 * s, 400 * s, 310 * s, "accent3", 6 * s, f.on(2, delay=0.8), head=24 * s)
        f.arrow(400 * s, 560 * s, 400 * s, 810 * s, "accent3", 6 * s, f.on(2, delay=0.8), head=24 * s)
        f.text("4,096 columns", 1140 * s, 245 * s, 48 * s, "accent3", alpha=f.on(3))
        f.arrow(920 * s, 245 * s, 660 * s, 245 * s, "accent3", 6 * s, f.on(3), head=24 * s)
        f.arrow(1360 * s, 245 * s, 1620 * s, 245 * s, "accent3", 6 * s, f.on(3), head=24 * s)
        f.text("dog  =", 640 * s, 920 * s, 56 * s, "accent4", "bold", "right", f.on(4, delay=1.8))
        f.text("( 0.012, −0.080, 0.033, …, 0.051 )", 680 * s, 920 * s, 50 * s, "accent4", "bold", "left", f.on(4, delay=1.8), mono=True)
        low = 1 - f.on(6, 0.3)
        f.text("a vector: 4,096 numbers", f.cx, 1005 * s, 46 * s, "text", alpha=f.on(5) * low)
        f.text("example values", 1780 * s, 830 * s, 28 * s, "muted", "semibold", alpha=f.on(1))
        f.text("128,256 × 4,096 = 525 million numbers", f.cx, 1005 * s, 54 * s, "accent3", alpha=f.on(6, delay=0.3))

    c = phase(f, 7)
    with f.group(alpha=c):
        title(f, "Ten tokens, ten vectors")
        rows_table(f, 560 * s, 300 * s, 1000 * s, 66, WORDS, size=36)
        f.text("10 rows", 250 * s, 560 * s, 60 * s, "accent3", alpha=f.on(7, delay=2.0))
        f.text("4,096 columns", 1060 * s, 985 * s, 60 * s, "accent3", alpha=f.on(7, delay=3.4))


def space(f: Frame):
    """4. Coordinates: a map, a room, a space with 4,096 dimensions; then 3D, where similar tokens are close."""
    s = f.u
    stops(f, 1)
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "Numbers as coordinates")
        m = f.on(1)
        f.rect(130 * s, 320 * s, 460 * s, 460 * s, 16 * s, fill="surface", stroke="accent2", width=4 * s, alpha=m)
        for k in range(1, 5):
            f.line((130 + 92 * k) * s, 320 * s, (130 + 92 * k) * s, 780 * s, "border", 2 * s, m)
            f.line(130 * s, (320 + 92 * k) * s, 590 * s, (320 + 92 * k) * s, "border", 2 * s, m)
        f.line(406 * s, 780 * s, 406 * s, 458 * s, "accent4", 5 * s, m, f.on(1, delay=0.5), dash=(14 * s, 10 * s))
        f.line(130 * s, 458 * s, 406 * s, 458 * s, "accent4", 5 * s, m, f.on(1, delay=0.5), dash=(14 * s, 10 * s))
        f.circle(406 * s, 458 * s, 18 * s, fill="accent4", alpha=f.on(1, 0.4, delay=1.0, easing=pop))
        f.text("(3, 3.5)", 360 * s, 850 * s, 56 * s, "accent4", alpha=m, mono=True)
        f.text("2 numbers: a map", 360 * s, 930 * s, 44 * s, "text", alpha=m)
        r = f.on(1, delay=2.3)
        room = Space(f, 850 * s, 680 * s, 360 * s, swing=0.2, base=0.5)
        room.axes(r, 1.0)
        p = (0.75, 0.6, 0.5)
        f.line(*room.at((0.75, 0, 0.5)), *room.at(p), "accent4", 5 * s, r, dash=(14 * s, 10 * s))
        room.dot(p, 18, "accent4", r)
        f.text("(3, 2.4, 2)", 960 * s, 850 * s, 56 * s, "accent4", alpha=r, mono=True)
        f.text("3 numbers: a room", 960 * s, 930 * s, 44 * s, "text", alpha=r)
        q = f.on(2)
        f.rect(1330 * s, 320 * s, 460 * s, 460 * s, 16 * s, stroke="accent", width=4 * s, alpha=q, dash=(18 * s, 14 * s))
        f.text("?", 1560 * s, 550 * s, 260 * s, "accent", alpha=q)
        f.text("(…, …, …)", 1560 * s, 850 * s, 56 * s, "accent4", alpha=q, mono=True)
        f.text("4,096 numbers", 1560 * s, 930 * s, 44 * s, "accent", alpha=q)

    b = phase(f, 3)
    with f.group(alpha=b):
        title(f, "4,096 dimensions, drawn in 3D", colour="accent")
        room = Space(f, 780 * s, 850 * s, 620 * s, swing=0.28, base=0.45)
        room.axes(f.on(3, delay=1.6), 1.0)
        focus = f.on(5)
        many = f.on(4, 2.0)
        points = cloud()
        for k, (p, colour) in enumerate(points):
            x, y = room.at(p)
            f.circle(x, y, 8 * s, fill=colour, alpha=(0.75 - 0.45 * focus) * clamp(many * len(points) - k))
        for k, (name, centre, colour) in enumerate(CLUSTERS):
            x, y = room.at((centre[0], centre[1] + 0.2, centre[2]))
            f.text(name, x, y - 14 * s, 40 * s, colour, alpha=f.on(4, 0.4, delay=0.4 + 0.4 * k) * (1 - 0.5 * focus))
        near = f.on(5)
        d, c, v = (0.70, 0.60, 0.22), (0.80, 0.64, 0.30), (0.14, 0.10, 0.76)
        f.line(*room.at(d), *room.at(c), "text", 5 * s, near)
        f.line(*room.at(d), *room.at(v), "muted", 4 * s, f.on(5, delay=1.2), f.on(5, 0.8, delay=1.2), dash=(14 * s, 12 * s))
        room.dot(d, 17, "accent4", near, "dog", 48, -28, 4, "right")
        room.dot(c, 17, "accent4", near, "cat", 48, 28, 4, "left")
        room.dot(v, 17, "accent2", f.on(5, delay=1.0), "bicycle", 48, 0, 52)
        queen = f.on(6)
        z = (0.34, 0.66, 0.36)
        f.line(*room.at(z), *room.at((0.12, 0.76, 0.18)), ORANGE, 6 * s, f.on(6, delay=0.9), dash=(16 * s, 12 * s))
        f.line(*room.at(z), *room.at((0.57, 0.90, 0.53)), GREEN, 6 * s, f.on(6, delay=1.8), dash=(16 * s, 12 * s))
        room.dot(z, 21, "text", queen, "Queen", 56, 0, 62)
        f.text("the monarch?", 1640 * s, 420 * s, 50 * s, ORANGE, alpha=f.on(6, delay=0.9))
        f.text("the band?", 1640 * s, 500 * s, 50 * s, GREEN, alpha=f.on(6, delay=1.8))
        f.text("the other words", 1640 * s, 640 * s, 44 * s, "text", alpha=f.on(7, delay=1.8))
        f.text("will tell", 1640 * s, 696 * s, 44 * s, "text", alpha=f.on(7, delay=1.8))


def position(f: Frame):
    """5. The same words in another order: the position's vector makes the difference, for dog and for cat."""
    s = f.u
    stops(f, 2)
    a = phase(f, 0, 8)
    with f.group(alpha=a):
        title(f, "The order matters", alpha=1 - f.on(3, 0.3))
        title(f, "A vector for each position", alpha=f.on(3, delay=0.3), colour="accent4")
        up = f.on(3, 0.6)  # the questions move up to leave room for the sums
        y1, y2 = f.lerp(380, 275, up), f.lerp(620, 430, up)
        place = lambda k: f.on(3, 0.3, delay=0.8 + 0.06 * k)  # noqa: E731
        token_row(f, y1, WORDS, lambda k: f.on(1, 0.3, delay=0.2 + 0.03 * k), lit=(5,) if f.current >= 4 else (), h=80, places=place)
        token_row(f, y2, SWAPPED, lambda k: f.on(1, 0.3, delay=2.0 + 0.03 * k), lit=(8,) if f.current >= 6 else (), h=80, places=place)
        same = f.on(2, delay=1.0) * (1 - f.on(3, 0.3))
        f.text("same words, same rows of the table, same vectors", f.cx, 800 * s, 56 * s, "accent3", alpha=same)
        f.text("the same question?", f.cx, 900 * s, 56 * s, RED, alpha=same * f.on(2, delay=3.0))
        heads = f.on(3, delay=1.4)
        f.text("the token", 560 * s, 600 * s, 42 * s, "accent3", alpha=heads)
        f.text("its position", 1060 * s, 600 * s, 42 * s, "accent4", alpha=heads)
        f.text("the result", 1590 * s, 600 * s, 42 * s, GREEN, alpha=heads)
        for name, where, pos, y, lines in (("dog", "position 5", P5, 710, (4, 5)), ("dog", "position 8", P8, 860, (6, 6))):
            first, then = f.on(lines[0]), f.on(lines[1], delay=0.6 if lines[1] == 5 else 2.4)
            f.text(name, 220 * s, (y - 18) * s, 54 * s, "text", alpha=first)
            f.text("in " + where, 220 * s, (y + 32) * s, 34 * s, "accent4", "semibold", alpha=first)
            f.text(tenths(DOG), 560 * s, y * s, 42 * s, "accent3", alpha=then, mono=True)
            f.text("+", 805 * s, y * s, 60 * s, alpha=then)
            f.text(tenths(pos), 1060 * s, y * s, 42 * s, "accent4", alpha=then, mono=True)
            f.text("=", 1318 * s, y * s, 60 * s, alpha=then)
            done = f.on(lines[1], delay=(2.6 if lines[1] == 5 else 3.4))
            f.text(tenths(add(DOG, pos)), 1590 * s, y * s, 46 * s, GREEN, alpha=done, mono=True)
        f.rect(1362 * s, 650 * s, 456 * s, 270 * s, 20 * s, stroke=GREEN, width=5 * s, alpha=f.on(7))
        f.text("same word, different vector", f.cx, 990 * s, 56 * s, GREEN, alpha=f.on(7))
        f.text("simplified: 3 numbers", 220 * s, 600 * s, 30 * s, "muted", "semibold", alpha=heads)

    b = phase(f, 8)
    with f.group(alpha=b):
        title(f, "One word, two points")
        room = Space(f, 600 * s, 850 * s, 640 * s, swing=0.2, base=0.3)
        room.axes(1.0, 0.98)
        for name, v, colour, d in (("dog", DOG, "accent4", 0.4), ("cat", CAT, "accent2", 2.8)):
            on = f.on(8, delay=d)
            f.circle(*room.at(v), 13 * s, stroke=colour, width=4 * s, alpha=on)
            for k, (pos, n) in enumerate(((P5, 5), (P8, 8))):
                go = f.on(8, 0.8, delay=d + 0.5 + 0.4 * k)
                x, y = room.at(v)
                tx, ty = room.at(add(v, pos))
                f.arrow(x, y, tx, ty, colour, 5 * s, go, go, head=20 * s)
                f.circle(tx, ty, 17 * s, fill=colour, alpha=go)
                right = name == "dog"
                f.text(f"{name}, position {n}", tx + (30 if right else -30) * s, ty, 40 * s, colour, "bold", "left" if right else "right", go)
        f.label("what it is", 1650 * s, 480 * s, 60 * s, "accent3", alpha=f.on(9, delay=1.6))
        f.text("+", 1650 * s, 575 * s, 60 * s, alpha=f.on(9, delay=2.6))
        f.label("where it is", 1650 * s, 670 * s, 60 * s, "accent4", alpha=f.on(9, delay=2.6))


def decoder(f: Frame):
    """6. Thirty-two layers, each with attention and a small network; the driver; the last vector."""
    s = f.u
    stops(f, 3)
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        title(f, "The decoder")
        rows_table(f, 230 * s, 330 * s, 480 * s, 58, WORDS, size=28)
        f.arrow(750 * s, 590 * s, 850 * s, 590 * s, "muted", 10 * s, f.on(0, delay=1.0), f.on(0, delay=1.0), head=36 * s)
        slabs(f, 890 * s, 300 * s, 860 * s, 580 * s, 32, f.on(0, delay=1.4), f.on(1, 2.0, delay=0.2))
        f.text("32 layers", 1320 * s, 960 * s, 72 * s, "accent", alpha=f.on(1))

    b = phase(f, 2, 5)
    with f.group(alpha=b):
        title(f, "1. Attention", colour="accent")
        low = 1 - f.on(4, 0.4)
        with f.group(alpha=low):
            xs = token_row(f, 640, lit=(8,))
            # what each token before "cat" gives it: illustrative
            for k, weight in enumerate((0.25, 0.15, 0.95, 0.1, 0.15, 0.9, 0.35, 0.2)):
                p = f.on(2, 0.8, delay=0.8 + 0.08 * k)
                strong = weight > 0.8
                height = (70 + 32 * (8 - k)) * s
                pts = [(f.lerp(xs[8], xs[k], q / 24), 590 * s - height * math.sin(math.pi * q / 24)) for q in range(25)]
                f.path(pts, "accent4" if strong else "muted", (3 + (9 * f.on(3) if strong else 0)) * s, p * (1 if strong else 0.55), p)
            f.text("each token looks at the ones before it", f.cx, 800 * s, 50 * s, "text", alpha=f.on(2, delay=0.8))
            f.text("and takes more from the ones that matter", f.cx, 880 * s, 50 * s, "accent4", alpha=f.on(3))
        queen = f.on(4)
        for k, (words, other, colour, meaning) in enumerate(((("The", "crown", "of", "the", "Queen"), 1, ORANGE, "the monarch"),
                                                             (("The", "guitar", "of", "Queen"), 1, GREEN, "the band"))):  # fmt: skip
            y, on = (400 + 330 * k) * s, f.on(4, delay=1.0 + 1.4 * k) * queen
            x = 330 * s
            places = []
            for word in words:
                w = f.measure(word, 72 * s, "bold")
                f.text(word, x, y, 72 * s, colour if word in ("Queen", words[other]) else "text", "bold", "left", on)
                places.append(x + w / 2)
                x += w + 30 * s
            pts = [(f.lerp(places[-1], places[other], q / 24), y - 48 * s - 80 * s * math.sin(math.pi * q / 24)) for q in range(25)]
            f.path(pts, colour, 7 * s, on, on)
            f.arrow(1240 * s, y, 1350 * s, y, colour, 8 * s, on, on, head=32 * s)
            f.text(meaning, 1390 * s, y, 64 * s, colour, "bold", "left", on)

    c = phase(f, 5, 7)
    with f.group(alpha=c):
        title(f, "2. A small neural network", alpha=1 - f.on(6, 0.3), colour="accent")
        title(f, "The same two things, 32 times", alpha=f.on(6, delay=0.3), colour="accent")
        again = f.on(6, 0.5)
        layers = int(1 + 31 * clamp((f.t - f.cue(6).start - 1.6) / 2.8)) if f.t > f.cue(6).start else 1
        rows_table(f, 230 * s, 320 * s, 480 * s, 58, WORDS, size=28, mix=0)
        one = [[(x * s, (560 + (i - (n - 1) / 2) * g) * s) for i in range(n)] for x, n, g in ((840, 4, 100), (960, 6, 80), (1080, 4, 100))]
        for left, right in zip(one, one[1:]):
            for p in left:
                for q in right:
                    f.line(*p, *q, "muted", 2 * s, 0.4)
        for col in one:
            for p in col:
                f.circle(*p, 17 * s, fill="surface", stroke="accent", width=4 * s)
        f.arrow(730 * s, 560 * s, 800 * s, 560 * s, "muted", 8 * s, head=28 * s)
        f.arrow(1120 * s, 560 * s, 1190 * s, 560 * s, "muted", 8 * s, head=28 * s)
        rows_table(f, 1330 * s, 320 * s, 480 * s, 58, WORDS, size=28, mix=layers)
        f.text("each vector on its own", 960 * s, 860 * s, 40 * s, "muted", "semibold", alpha=1 - again)
        f.text(f"layer {layers}", 960 * s, 860 * s, 80 * s, "accent", alpha=again)
        slabs(f, 530 * s, 935 * s, 860 * s, 80 * s, 32, again, layers / 32)

    d = phase(f, 7, 10)
    with f.group(alpha=d):
        f.image(IMG + "driver.webp", 410 * s, 170 * s, 1100 * s, 733 * s, 1.0, radius=24 * s)
        for k, word in enumerate(("bigger", "dog", "cat")):
            f.label(word, (720 + 240 * k) * s, 975 * s, 54 * s, "accent4", alpha=f.on(8, 0.3, delay=0.45 * k) * (1 - f.on(9, 0.3)))
        f.text("it follows the map, it doesn't know the city", f.cx, 975 * s, 54 * s, "text", alpha=f.on(9, delay=0.3))

    e = phase(f, 10)
    with f.group(alpha=e):
        title(f, "Only the last vector")
        rows_table(f, 560 * s, 300 * s, 900 * s, 62, WORDS, lit=9, lit_on=f.on(10, delay=1.6), size=36, mix=32)
        f.text("the destination", f.cx, 960 * s, 72 * s, "accent4", alpha=f.on(11, delay=2.6))
        f.arrow(1640 * s, 330 * s, 1640 * s, 840 * s, "muted", 8 * s, f.on(11), f.on(11, 1.0), head=36 * s)
        f.text("it has seen", 1750 * s, 560 * s, 34 * s, "muted", "semibold", alpha=f.on(11))
        f.text("them all", 1750 * s, 605 * s, 34 * s, "muted", "semibold", alpha=f.on(11))


def product(v):
    return " + ".join(f"{a} × {b:g}" for a, b in zip((2, 1, 1), v))


def unembedding(f: Frame):
    """7. The destination is compared with every token: the product by hand, then 128,256 logits."""
    s = f.u
    stops(f, 4)
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        title(f, "Which token fits best?")
        room = Space(f, 700 * s, 850 * s, 640 * s, swing=0.25, base=0.45)
        room.axes(1.0, 0.98)
        here = (0.62, 0.55, 0.45)
        x, y = room.at(here)
        r = (30 + 8 * math.sin(f.t * 4)) * s
        for name, p in (("A", (0.78, 0.68, 0.40)), ("The", (0.35, 0.72, 0.50)), ("Dog", (0.75, 0.22, 0.75))):
            go = f.on(1, 0.6, delay=1.0)
            tx, ty = room.at(p)
            f.line(x, y, tx, ty, "muted", 4 * s, go, go, dash=(12 * s, 10 * s))
            room.dot(p, 16, "accent2", 1.0, name, 48, 0, -46)
        f.circle(x, y, r, stroke="accent4", width=7 * s)
        f.circle(x, y, 9 * s, fill="accent4")
        f.text("the destination", 1530 * s, 500 * s, 60 * s, "accent4")
        f.text("no word is exactly here", 1530 * s, 580 * s, 42 * s, "muted", "semibold", alpha=f.on(0, delay=2.2))

    b = phase(f, 2, 3)
    with f.group(alpha=b):
        title(f, "The unembedding matrix", colour=ORANGE)
        rows = [0, 1, None, 5679, None, 128254, 128255]
        matrix(f, 640 * s, 340 * s, 1000 * s, rows, 1.0, ORANGE, step=66, size=32, seed=500)
        f.text("128,256", 200 * s, 530 * s, 72 * s, ORANGE, alpha=f.on(2, delay=3.6))
        f.text("rows, again", 200 * s, 600 * s, 44 * s, ORANGE, alpha=f.on(2, delay=3.6))
        f.text("4,096 columns", 1140 * s, 280 * s, 46 * s, ORANGE, alpha=f.on(2))
        f.text("one row for each token", 1140 * s, 910 * s, 50 * s, "text", alpha=f.on(2, delay=3.6))

    c = phase(f, 3)
    with f.group(alpha=c):
        title(f, "By hand", alpha=1 - f.on(8, 0.3))
        title(f, "The logits", alpha=f.on(8, delay=0.3), colour=ORANGE)
        f.text("simplified: 3 numbers instead of 4,096", f.cx, 235 * s, 34 * s, "muted", "semibold")
        f.text("destination", 270 * s, 340 * s, 46 * s, "accent4", alpha=f.on(4))
        f.text("(2, 1, 1)", 600 * s, 340 * s, 60 * s, "accent4", alpha=f.on(4), mono=True)
        for k, (name, score, v) in enumerate(CANDIDATES):
            y = (500 + 135 * k) * s
            head = f.on(4, delay=2.0) if k == 0 else f.on(6, delay=0.8 if k == 1 else 3.0)
            work = f.on(5) if k == 0 else f.on(6, delay=1.2 if k == 1 else 3.4)
            done = f.on(5, delay=3.0) if k == 0 else f.on(6, delay=2.0 if k == 1 else 4.2)
            f.text(name, 270 * s, y, 66 * s, "accent2", alpha=head)
            f.text(triple(v), 600 * s, y, 46 * s, "accent2", alpha=head, mono=True)
            f.text(product(v), 1150 * s, y, 42 * s, "text", alpha=work, mono=True)
            f.text("=", 1505 * s, y, 56 * s, alpha=done)
            f.text(f"{score:g}", 1640 * s, y, 84 * s, ORANGE, alpha=done, mono=True)
        f.rect(160 * s, 432 * s, 1600 * s, 136 * s, 22 * s, stroke=GREEN, width=5 * s, alpha=f.on(7))
        f.text("the best fit", 1640 * s, 395 * s, 40 * s, GREEN, alpha=f.on(7) * (1 - f.on(8, 0.3)))
        f.text("logits", 1640 * s, 395 * s, 50 * s, ORANGE, alpha=f.on(8, delay=0.3))
        count = round(128256 * f.on(8, 2.4, delay=3.0, easing=ease_out))
        f.text(f"{count:,} scores, one for each token", f.cx, 950 * s, 64 * s, ORANGE, alpha=f.on(8, delay=2.8))


def softmax_scene(f: Frame):
    """8. Softmax in two steps, by hand: e to the score, then divided by the total."""
    s = f.u
    stops(f, 5)
    title(f, "Softmax", f.on(1), colour=PINK)
    xs = (230, 480, 850, 1230)
    y0, step = 400, 125
    f.text("logit", xs[1] * s, 290 * s, 40 * s, ORANGE)
    f.text("1. e to the logit", xs[2] * s, 290 * s, 40 * s, "accent2", alpha=f.on(2))
    f.text("2. divided by the total", (xs[3] + 60) * s, 290 * s, 40 * s, PINK, alpha=f.on(5))
    values = [54.6, 12.2, 4.5]
    for k, (name, score, _) in enumerate(CANDIDATES):
        y = (y0 + step * k) * s
        f.text(name, xs[0] * s, y, 70 * s, "accent2" if k else GREEN)
        f.text(f"{score:g}", xs[1] * s, y, 70 * s, ORANGE, mono=True)
        power(f, (xs[2] - 175) * s, y, 64 * s, f"{score:g}", "text", f.on(2, delay=0.8 + 0.3 * k))
        e = f.on(3, 0.5, delay=(1.0, 4.0, 7.0)[k])
        f.text("=", (xs[2] - 15) * s, y, 52 * s, "muted", alpha=e)
        f.text(f"{values[k]}", (xs[2] + 105) * s, y, 64 * s, "accent2", alpha=e, mono=True)
        d = f.on(5, 0.5, delay=1.2 + 0.3 * k)
        f.text(f"{values[k]} / 71.3", (xs[3] + 60) * s, y, 50 * s, "text", alpha=d, mono=True)
        p = f.on(6, 0.8, delay=(0.3, 2.0, 3.4)[k])
        share = (0.77, 0.17, 0.06)[k]
        bar(f, 1480 * s, y, 230 * s, 54 * s, share * p, GREEN if k == 0 else PINK, p)
        f.text(f"{round(100 * share)}%", 1805 * s, y, 58 * s, GREEN if k == 0 else "text", alpha=p)
    total = f.on(5)
    y = (y0 + step * 3 - 10) * s
    f.line(860 * s, y - 55 * s, 1050 * s, y - 55 * s, "accent2", 4 * s, total)
    f.text("total", 760 * s, y, 44 * s, "muted", "semibold", alpha=total)
    f.text("71.3", (xs[2] + 105) * s, y, 64 * s, "accent2", alpha=total, mono=True)
    f.text("100%", 1805 * s, y, 58 * s, "text", alpha=f.on(6, delay=4.8))
    f.text("e ≈ 2.718", 850 * s, 900 * s, 54 * s, "accent2", alpha=f.on(2, delay=1.4) * (1 - f.on(4, 0.3)))
    f.text("4 is less than 3 times 1.5", 850 * s, 880 * s, 44 * s, "muted", "semibold", alpha=f.on(4) * (1 - f.on(5, 0.3)))
    f.text("54.6 is about 12 times 4.5", 850 * s, 945 * s, 50 * s, "accent2", alpha=f.on(4, delay=0.6) * (1 - f.on(5, 0.3)))
    # the formula, once the sum is clear
    g = f.on(7) * (1 - f.on(8, 0.3))
    y = 910 * s
    f.text("probability of A  =", 760 * s, y, 50 * s, "text", "bold", "right", g)
    w = 620 * s
    f.line(800 * s, y, 800 * s + w, y, "text", 4 * s, g)
    power(f, 1070 * s, y - 40 * s, 56 * s, "4", "accent2", g)
    x = 830 * s
    for k, exponent in enumerate(("4", "2.5", "1.5")):
        if k:
            f.text("+", x + 24 * s, y + 52 * s, 46 * s, "accent2", alpha=g)
            x += 56 * s
        x += power(f, x, y + 52 * s, 56 * s, exponent, "accent2", g) + 14 * s
    f.text("how likely, not how true", f.cx, 910 * s, 76 * s, "accent4", alpha=f.on(8, delay=0.2))
    f.text("only 3 tokens, for simplicity", 1700 * s, 1020 * s, 30 * s, "muted", "semibold")


def temperature(f: Frame):
    """9. The scores divided by the temperature: from 1 to 0.5, to almost 0, and back."""
    s = f.u
    stops(f, 5)
    title(f, "The temperature", colour="accent4")
    t = 1.0
    t = f.lerp(t, 0.5, f.on(4, 1.2))
    t = f.lerp(t, 0.1, f.on(5, 1.4))
    t = f.lerp(t, 1.0, f.on(7, 1.6))
    left, right = 460 * s, 1160 * s
    end = right + (right - left)
    f.line(left, 330 * s, right, 330 * s, "accent4", 14 * s, f.on(0))
    f.line(right + 14 * s, 330 * s, end * 0.985, 330 * s, "muted", 7 * s, f.on(1, delay=2.4), dash=(18 * s, 16 * s))
    for value_, x, a in ((0, left, f.on(1)), (1, right, f.on(1)), (2, end * 0.985, f.on(1, delay=2.4))):
        f.text(str(value_), x, 400 * s, 54 * s, "accent4" if value_ < 2 else "muted", alpha=a, mono=True)
    f.text("some tools", end * 0.94, 268 * s, 34 * s, "muted", "semibold", alpha=f.on(1, delay=2.4))
    f.text("predictable", left, 262 * s, 44 * s, "accent2", alpha=f.on(6))
    f.text("creative", right, 262 * s, 44 * s, ORANGE, alpha=f.on(7, delay=2.6))
    knob = f.lerp(left, right, t)
    f.circle(knob, 330 * s, 28 * s, fill="accent4", stroke=INK, width=6 * s, alpha=f.on(0))
    table = f.on(2)
    f.text("logit", 480 * s, 510 * s, 40 * s, ORANGE, alpha=table)
    f.text("divided by 1" if t > 0.95 else f"divided by {t:.1f}", 830 * s, 510 * s, 40 * s, "accent4", alpha=table)
    f.text("after softmax", 1390 * s, 510 * s, 40 * s, PINK, alpha=f.on(3))
    for k, ((name, score, _), p) in enumerate(zip(CANDIDATES, softmax(t))):
        y = (610 + 120 * k) * s
        f.text(name, 270 * s, y, 70 * s, GREEN if k == 0 else "accent2", alpha=table)
        f.text(f"{score:g}", 480 * s, y, 64 * s, ORANGE, alpha=table, mono=True)
        f.arrow(580 * s, y, 680 * s, y, "muted", 6 * s, table, head=24 * s)
        shown = score / t
        f.text(f"{shown:.1f}".removesuffix(".0"), 830 * s, y, 64 * s, "accent4", alpha=f.on(3), mono=True)
        bar(f, 1080 * s, y, 560 * s, 64 * s, p, GREEN if k == 0 else PINK, f.on(3))
        f.text(percent(p), 1765 * s, y, 64 * s, GREEN if k == 0 else "text", alpha=f.on(3))
    f.text("almost always the same answer", f.cx, 985 * s, 58 * s, "accent2", alpha=f.on(5, delay=2.6) * (1 - f.on(7, 0.3)))
    f.text("the other words have a chance", f.cx, 985 * s, 58 * s, ORANGE, alpha=f.on(7, delay=1.2))


def sampling(f: Frame):
    """10. Greedy, then sampling: top-k and top-p cut the tail, a wheel draws the token."""
    s = f.u
    stops(f, 6)
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "Greedy: always the most likely", f.on(1) * (1 - f.on(2, 0.3, delay=2.2)))
        title(f, "Sampling: draw one at random", f.on(2, delay=2.5), colour=GREEN)
        for k, ((name, _, _), share) in enumerate(zip(CANDIDATES, (0.77, 0.17, 0.06))):
            y = (400 + 170 * k) * s
            f.text(name, 420 * s, y, 90 * s, GREEN if k == 0 else "accent2")
            bar(f, 560 * s, y, 900 * s, 90 * s, share, GREEN if k == 0 else PINK)
            f.text(f"{round(100 * share)}%", 1600 * s, y, 76 * s)
        pick = f.on(1, delay=1.2) * (1 - f.on(2, 0.3, delay=2.4))
        f.rect(300 * s, 320 * s, 1440 * s, 160 * s, 26 * s, stroke="accent4", width=7 * s, alpha=pick)
        turn = int(max(0, f.t - f.cue(2).start - 2.6) * 7)
        chosen = (0, 0, 1, 0, 2, 0, 0, 1)[turn % 8]
        f.rect(300 * s, (320 + 170 * chosen) * s, 1440 * s, 160 * s, 26 * s, stroke=GREEN, width=7 * s, alpha=f.on(2, 0.2, delay=2.6))

    b = phase(f, 3, 5)
    with f.group(alpha=b):
        title(f, "Throw away the unlikely ones", 1 - f.on(4, 0.3))
        title(f, "Top-k: a fixed number", f.on(4, delay=0.3), colour="accent2")
        for k in range(75):  # the probabilities, from the likeliest: an illustrative curve
            h = 560 * (k + 1.0) ** -0.62
            out = k >= 50
            alpha = clamp(f.on(3, 1.2) * 90 - k) * (1 - 0.8 * f.on(4, 0.5, delay=1.0) if out else 1)
            f.rect((150 + 21.6 * k) * s, (860 - h) * s, 15 * s, h * s, 4 * s, fill="muted" if out else "accent2", alpha=alpha)
        cut = f.on(4, 0.5, delay=0.8)
        f.line((150 + 21.6 * 50 - 4) * s, 300 * s, (150 + 21.6 * 50 - 4) * s, 900 * s, "accent4", 6 * s, cut, cut, dash=(18 * s, 12 * s))
        f.text("the first 50", 690 * s, 940 * s, 58 * s, "accent2", alpha=f.on(4, delay=2.4))
        f.text("… out", 1500 * s, 940 * s, 58 * s, "muted", alpha=f.on(4, delay=1.4))
        f.text("an example curve", 1600 * s, 330 * s, 30 * s, "muted", "semibold")

    c = phase(f, 5, 6)
    with f.group(alpha=c):
        title(f, "Top-p: enough to reach a total", colour="accent")
        x0, w = 260 * s, 1400 * s
        f.rect(x0, 460 * s, w, 170 * s, 20 * s, fill="surface")
        x = x0
        for k, ((name, _, _), share, colour) in enumerate(zip(CANDIDATES, (0.77, 0.17, 0.06), (GREEN, "accent2", "muted"))):
            p = f.on(5, 0.5, delay=0.3 + 0.7 * k)
            f.rect(x, 460 * s, w * share - 6 * s, 170 * s, 14 * s, fill=colour, alpha=p * (0.35 if k == 2 else 1))
            f.text(name, x + w * share * (0.36 if k == 1 else 0.5), 545 * s, (90 if k == 0 else 70 if k == 1 else 38) * s, INK if k < 2 else "text", alpha=p)
            x += w * share
        line = f.on(5, 0.5, delay=2.0)
        f.line(x0 + w * 0.9, 400 * s, x0 + w * 0.9, 690 * s, "accent4", 7 * s, line, line, dash=(18 * s, 12 * s))
        f.text("90%", x0 + w * 0.9, 360 * s, 64 * s, "accent4", alpha=line)
        f.text("A + The = 77 + 17 = 94%: enough. Dog is out.", f.cx, 830 * s, 58 * s, "text", alpha=f.on(5, delay=2.4))

    d = phase(f, 6)
    with f.group(alpha=d):
        title(f, "The draw", colour=GREEN)
        shares = [("A", 0.82, GREEN), ("The", 0.18, "accent2")]
        for k, (x, line, delay, stop, name) in enumerate(((620, 6, 0.2, 1080 + 200, "A"), (1300, 7, 0.0, 1080 + 30, "The"))):
            shown = f.on(line, 0.4) if k else 1.0
            spin = stop * f.on(line, 2.6 if k == 0 else 2.0, delay=delay, easing=ease_out)
            wheel(f, x * s, 560 * s, 270 * s, shares, spin, shown, 80 * s)
            f.text(f"answer {k + 1}", x * s, 868 * s, 40 * s, "muted", "semibold", alpha=shown)
            f.text(name, x * s, 965 * s, 96 * s, GREEN if k == 0 else "accent2", alpha=f.on(line, 0.3, delay=delay + (2.6 if k == 0 else 2.0), easing=pop))
        f.circle(620 * s, 965 * s, 66 * s, stroke="accent4", width=8 * s, alpha=f.on(8))


def again(f: Frame):
    """11. The token joins the question and the journey starts again, about 130 times for a hundred words."""
    s = f.u
    a = phase(f, 0, 4)
    lap = 1.25
    with f.group(alpha=a):
        count = 0
        if f.t > f.cue(1).start + 1.2:
            count = 1
        if f.t > f.cue(2).start + 1.4:
            count = 2
        if f.t > f.cue(2).start + 2.4:
            count = 3
        if f.t > f.cue(3).start:
            count = min(len(ANSWER), 3 + int((f.t - f.cue(3).start) / 0.3))
        f.text("Who is bigger, a dog or a cat?", f.cx, 230 * s, 62 * s, "text")
        start = f.cx - f.measure("A dog is usually bigger than a cat.", 62 * s) / 2
        x = start
        for word in ANSWER[:count]:
            w = f.measure(word, 62 * s)
            if word == ".":
                x -= 16 * s
            f.text(word, x, 330 * s, 62 * s, GREEN, "bold", "left")
            x += w + 18 * s
        f.label("end", x + 80 * s, 330 * s, 48 * s, RED, alpha=f.on(3, 0.3, delay=2.4) if count >= len(ANSWER) else 0)
        first = 1 - f.on(1, 0.8, delay=0.4)
        f.text("A", f.lerp(start + 22 * s, f.cx, first), f.lerp(330, 480, first) * s, f.lerp(62, 170, first) * s, GREEN, alpha=1 if count == 0 else 0)
        f.text("one token", f.cx, 610 * s, 46 * s, "muted", "semibold", alpha=f.on(0) * first)
        cy, r = 730, 205
        run = f.on(1, 0.5, delay=1.0)
        turn = (f.t / lap) * 7 % 7
        for k, name in enumerate(STOPS):
            angle = -math.pi / 2 + 2 * math.pi * k / 7
            px, py = f.cx + math.cos(angle) * r * 1.9 * s, (cy + math.sin(angle) * r) * s
            on = int(turn) == k
            f.circle(px, py, (30 if on else 20) * s, fill=COLOURS[k], alpha=run * (1 if on else 0.4))
            f.text(name, px, py + 52 * s, 32 * s, COLOURS[k] if on else "muted", "semibold", alpha=run)
        tokens = 10 + count
        f.text(f"{tokens}", f.cx, 705 * s, 130 * s, "text", alpha=run)
        f.text("tokens", f.cx, 795 * s, 46 * s, "muted", "semibold", alpha=run)

    b = phase(f, 4)
    with f.group(alpha=b):
        f.text("100 words", f.cx, 240 * s, 90 * s, GREEN, alpha=f.on(4))
        trips = round(130 * f.on(4, 2.6, delay=1.6, easing=ease_out))
        f.text(f"about {trips} trips", f.cx, 400 * s, 130 * s, "accent", alpha=f.on(4, delay=1.4))
        go = (f.t * 0.9) % 1
        slabs(f, 530 * s, 520 * s, 860 * s, 130 * s, 32, f.on(4, delay=1.4), go)
        what = f.on(5, delay=2.0)
        f.text("billions of multiplications each", f.cx, 720 * s, 54 * s, "muted", "semibold", alpha=f.on(5))
        dog(f, 880 * s, 895 * s, 190 * s, alpha=what)
        f.text("?", 1060 * s, 895 * s, 190 * s, "accent4", alpha=what)


def struck(f: Frame, word, cx, y, size, shown, strike):
    """A word that appears and is then crossed out."""
    f.text(word, cx, y, size, "muted", alpha=shown)
    half = f.measure(word, size) / 2 + size * 0.2
    f.line(cx - half, y + size * 0.06, cx + half, y + size * 0.06, RED, size * 0.11, strike, strike)


def algebra(f: Frame, cx, cy, size, alpha=1.0, done=1.0):
    """A small product of matrices, exact: (2 1 / 0 1) by (1, 3) is (5, 3)."""

    def block(x, rows, colour, shown):
        w, h = size * (1.0 * len(rows[0]) + 0.5), size * 2.6
        f.rect(x - w / 2, cy - h / 2, w, h, size * 0.2, fill="surface", stroke=colour, width=size * 0.07, alpha=shown)
        for r, row in enumerate(rows):
            for c, number in enumerate(row):
                f.text(str(number), x + (c - (len(row) - 1) / 2) * size, cy + (r - 0.5) * size * 1.15, size * 0.8, colour, alpha=shown, mono=True)

    block(cx - 2.9 * size, ((2, 1), (0, 1)), "accent", alpha)
    f.text("×", cx - 1.05 * size, cy, size, alpha=alpha)
    block(cx + 0.3 * size, ((1,), (3,)), "accent4", alpha)
    f.text("=", cx + 1.65 * size, cy, size, alpha=alpha)
    block(cx + 3.1 * size, ((5,), (3,)), GREEN, alpha * done)


def hammer(f: Frame, cx, cy, size, alpha=1.0):
    """A hammer, leaning to the right."""
    k, a = size / 100, math.radians(35)

    def turned(points):
        return [(cx + (x * math.cos(a) - y * math.sin(a)) * k, cy + (x * math.sin(a) + y * math.cos(a)) * k) for x, y in points]

    f.path(turned([(-5, -28), (5, -28), (7, 52), (-7, 52)]), None, 0, alpha, close=True, fill="#a87745")
    f.path(turned([(-30, -46), (14, -46), (34, -34), (34, -30), (14, -24), (-30, -24)]), None, 0, alpha, close=True, fill="#94a3b8")
    f.path(turned([(-36, -49), (-26, -49), (-26, -21), (-36, -21)]), None, 0, alpha, close=True, fill="#cbd5e1")


def board(f: Frame, x, y, size, alpha=1.0):
    """A chessboard with a few pieces."""
    for r in range(8):
        for q in range(8):
            f.rect(x + q * size, y + r * size, size, size, fill="#8fa1b8" if (r + q) % 2 == 0 else "#475569", alpha=alpha)
    for q, r, piece, white in ((4, 0, "♜", 0), (6, 0, "♚", 0), (5, 1, "♟", 0), (6, 1, "♟", 0), (3, 3, "♛", 0), (2, 5, "♞", 1), (5, 6, "♟", 1),
                               (6, 6, "♟", 1), (6, 7, "♚", 1), (3, 7, "♜", 1)):  # fmt: skip
        glyph(f, piece, x + (q + 0.5) * size, y + (r + 0.5) * size, size * 0.8, "#f8fafc" if white else INK, alpha)


def team(f: Frame, cx, cy, size, alpha=1.0):
    """A person and a computer, together."""
    k = size / 190
    f.person(cx - 160 * k, cy, size, "accent2", alpha)
    f.text("+", cx, cy + 10 * k, 110 * k, alpha=alpha)
    f.rect(cx + 80 * k, cy - 80 * k, 190 * k, 130 * k, 14 * k, stroke="accent3", width=9 * k, alpha=alpha)
    f.rect(cx + 145 * k, cy + 62 * k, 60 * k, 14 * k, 5 * k, fill="accent3", alpha=alpha)


def tool(f: Frame):
    """12. It predicts the next token: no sentience, no intelligence, no will; algebra, and a tool in our hands."""
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        f.text("A Large Language Model", f.cx, 240 * s, 84 * s)
        for k, name in enumerate(STOPS):
            x, shown = (240 + 240 * k) * s, f.on(0, 0.3, delay=0.5 + 0.22 * k)
            if k:
                f.line(x - 180 * s, 500 * s, x - 60 * s, 500 * s, COLOURS[k], 6 * s, shown)
            f.circle(x, 500 * s, 48 * s, fill=COLOURS[k], alpha=shown)
            f.text(str(k + 1), x, 500 * s, 46 * s, INK, alpha=shown)
            f.text(name, x, 595 * s, 34 * s, "text", "semibold", alpha=shown)
        f.text("predicts the next token", f.cx, 820 * s, 110 * s, GREEN, alpha=f.on(0, delay=2.6))

    b = phase(f, 1, 2)
    with f.group(alpha=b):
        struck(f, "a mind", f.cx, 300 * s, 120 * s, f.on(1, 0.3), f.on(1, 0.4, delay=0.8))
        struck(f, "sentient", f.cx, 540 * s, 120 * s, f.on(1, 0.3, delay=1.3), f.on(1, 0.4, delay=1.8))
        struck(f, "intelligent", f.cx, 780 * s, 120 * s, f.on(1, 0.3, delay=2.4), f.on(1, 0.4, delay=3.0))

    c = phase(f, 2, 3)
    with f.group(alpha=c):
        f.text("applied algebra", f.cx, 250 * s, 120 * s, "accent")
        algebra(f, f.cx, 570 * s, 130 * s, f.on(2, delay=0.6), f.on(2, delay=1.8))
        f.text("again and again", f.cx, 880 * s, 64 * s, "muted", "semibold", alpha=f.on(2, delay=2.4))

    d = phase(f, 3, 4)
    with f.group(alpha=d):
        f.text("It can't decide to…", f.cx, 230 * s, 70 * s, "muted", "semibold")
        struck(f, "kill us", f.cx, 420 * s, 130 * s, f.on(3, 0.3, delay=0.6), f.on(3, 0.4, delay=1.1))
        struck(f, "steal our jobs", f.cx, 640 * s, 130 * s, f.on(3, 0.3, delay=1.7), f.on(3, 0.4, delay=2.4))
        f.text("it doesn't decide anything", f.cx, 880 * s, 76 * s, "text", alpha=f.on(3, delay=3.4))

    e = phase(f, 4, 5)
    with f.group(alpha=e):
        for k in range(5):
            f.person((560 + 200 * k) * s, 400 * s, 210 * s, ("accent2", "accent3", "accent4", PINK, GREEN)[k], f.on(4, 0.3, delay=0.1 * k))
        f.text("people decide", f.cx, 640 * s, 110 * s, GREEN)
        f.text("some jobs will change, or disappear", f.cx, 800 * s, 60 * s, "text", "semibold", alpha=f.on(4, delay=1.2))
        f.text("because of how we use it", f.cx, 895 * s, 60 * s, "accent4", "semibold", alpha=f.on(4, delay=3.2))

    g = phase(f, 5)
    with f.group(alpha=g):
        hammer(f, 560 * s, 540 * s, 600 * s)
        f.text("a tool", 1280 * s, 440 * s, 190 * s, GREEN)
        f.text("it depends on who holds it", 1280 * s, 640 * s, 66 * s, "text", alpha=f.on(5, delay=1.6))


def together(f: Frame):
    """13. The lesson of the first episode; chess after 1997; Kasparov's sentence; the end card."""
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        f.rect(260 * s, 220 * s, 1400 * s, 640 * s, 40 * s, fill="surface", stroke="accent2", width=6 * s)
        f.text("Episode 1", f.cx, 320 * s, 50 * s, "muted", "semibold")
        f.text("What AI Really Is", f.cx, 410 * s, 92 * s, "accent2")
        f.text("Who gains the most from AI?", f.cx, 580 * s, 64 * s, alpha=f.on(0, delay=1.6))
        f.text("those who can work with it", f.cx, 720 * s, 88 * s, GREEN, alpha=f.on(1, delay=1.6))

    c = phase(f, 2, 5)
    with f.group(alpha=c):
        board(f, 200 * s, 260 * s, 70 * s)
        f.text("chess, for decades", 1290 * s, 530 * s, 100 * s, "accent4", alpha=f.on(2) * (1 - f.on(3, 0.3)))
        f.text("1997", 1290 * s, 330 * s, 150 * s, "accent4", alpha=f.on(3))
        f.text("Deep Blue   3½ – 2½   Kasparov", 1290 * s, 480 * s, 54 * s, "text", alpha=f.on(3, delay=1.4))
        team(f, 1290 * s, 710 * s, 190 * s, f.on(4, 0.5))
        f.text("better players", 1290 * s, 890 * s, 72 * s, GREEN, alpha=f.on(4, delay=2.8))

    d = phase(f, 5, 7)
    with f.group(alpha=d):
        f.text("“Don't fear intelligent machines", f.cx, 440 * s, 104 * s, "text", alpha=f.on(6, 0.5))
        f.text("— work with them.”", f.cx, 590 * s, 124 * s, GREEN, alpha=f.on(6, 0.5, delay=1.7))
        f.text("Garry Kasparov, TED talk", f.cx, 780 * s, 60 * s, "accent4", "semibold")

    e = phase(f, 7)
    with f.group(alpha=e):  # the end card: the two dashed places are for YouTube's end screen
        f.text("Next episode", f.cx, 130 * s, 48 * s, "muted", "semibold")
        f.text("Inside the Decoder: How Attention Works", f.cx, 220 * s, 76 * s, "accent")
        f.rect(200 * s, 350 * s, 800 * s, 450 * s, 20 * s, stroke="border", width=4 * s, dash=(20 * s, 16 * s))
        f.text("watch the next one", 600 * s, 860 * s, 44 * s, "text", "semibold")
        f.circle(1450 * s, 575 * s, 165 * s, stroke="border", width=4 * s, dash=(20 * s, 16 * s))
        f.text("subscribe", 1450 * s, 860 * s, 44 * s, "text", "semibold")
        f.text("the full article: code4projects.org", f.cx, 990 * s, 48 * s, "accent4", alpha=f.on(8))


_SYMBOLS = {}


def glyph(f: Frame, char, x, y, size, colour, alpha=1.0):
    """A chess piece, from the system font that has it."""
    import skia

    if char not in _SYMBOLS:
        _SYMBOLS[char] = skia.FontMgr().matchFamilyStyleCharacter("Apple Symbols", skia.FontStyle.Normal(), ["en"], ord(char))
    font = skia.Font(_SYMBOLS[char], size)
    box = font.measureText(char)
    f.canvas.drawString(char, x - box / 2, y + size * 0.34, font, f._paint(colour, alpha))


# ------------------------------------------------------------------------------------------- the short (9:16)


def short_dog(f: Frame):
    """1. Does ChatGPT know what a dog is? No; and yet it answers."""
    s = f.u
    a = 1 - f.on(1, 0.4, delay=0.9)
    f.text("Does ChatGPT know", f.cx, 230 * s, 92 * s, alpha=a)
    f.text("what a dog is?", f.cx, 345 * s, 104 * s, "accent4", alpha=a)
    dog(f, f.cx + 10 * s, 730 * s, 480 * s, alpha=a)
    f.text("No.", f.cx, 1080 * s, 170 * s, RED, alpha=f.on(1, 0.2, easing=pop) * a)
    b = f.on(1, 0.4, delay=1.1)
    bubble(f, "Who is bigger,", 1000 * s, 260 * s, 72 * s, "right", "accent2", INK, b)
    bubble(f, "a dog or a cat?", 1000 * s, 430 * s, 72 * s, "right", "accent2", INK, b)
    bubble(f, "A dog is usually", 80 * s, 670 * s, 72 * s, alpha=f.on(1, 0.3, delay=1.8))
    bubble(f, "bigger than a cat.", 80 * s, 840 * s, 72 * s, alpha=f.on(1, 0.3, delay=2.2))
    f.text("How?", f.cx, 1090 * s, 130 * s, "accent4", alpha=f.on(2))


def short_tokens(f: Frame):
    """2. Every piece of the question becomes a number."""
    s = f.u
    away = f.on(2, 0.7)
    f.text("Your question", f.cx, 210 * s, 88 * s, alpha=1 - f.on(1, 0.3))
    f.text("Llama 3.1", f.cx, 210 * s, 88 * s, "accent", alpha=f.on(1, delay=0.3) * (1 - f.on(2, 0.3)))
    f.text("only numbers", f.cx, 210 * s, 96 * s, "accent2", alpha=f.on(2, delay=0.3))
    for k, (word, number) in enumerate(zip(WORDS, IDS)):
        x, y = (290 + 500 * (k // 5)) * s, (390 + 165 * (k % 5)) * s
        shown = f.on(0, 0.3, delay=0.8 + 0.1 * k)
        lit = f.current >= 1 and ((word == "dog" and f.t > f.cue(1).start + 2.2) or (word == "cat" and f.t > f.cue(1).start + 5.0))
        colour = "accent4" if lit else "accent2"
        f.rect(x - 225 * s, y - 62 * s, 450 * s, 124 * s, 22 * s, fill="surface", stroke=colour, width=(8 if lit else 4) * s, alpha=shown)
        f.text(word, x - 115 * s, y, 58 * s, "text", alpha=shown * (1 - away))
        f.text(str(number), x + f.lerp(105, 0, away) * s, y, f.lerp(52, 70, away) * s, colour, alpha=f.on(0, 0.3, delay=2.8 + 0.1 * k), mono=True)


def short_space(f: Frame):
    """3. The number is a row of a giant table, the row a point in space."""
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        f.text("a giant table", f.cx, 200 * s, 92 * s, "accent3")
        matrix(f, 300 * s, 320 * s, 700 * s, [0, 1, None, 5679, None, 128254, 128255], lit=5679, lit_on=f.on(0, 0.6, delay=1.2), step=92, size=42, cols=3,
               names={128254: "…254", 128255: "…255"})  # fmt: skip
        f.text("128,256 rows, one per word", f.cx, 1050 * s, 60 * s, "accent3", alpha=f.on(0, delay=2.0))
        f.text("4,096 numbers in each", f.cx, 1130 * s, 60 * s, "accent4", alpha=f.on(0, delay=3.8))
    b = phase(f, 1)
    with f.group(alpha=b):
        f.text("a point in space", f.cx, 200 * s, 92 * s, "accent4", alpha=1 - f.on(2, 0.3))
        f.text("here in 3D", f.cx, 200 * s, 92 * s, "accent4", alpha=f.on(2, delay=0.3))
        room = Space(f, 440 * s, 960 * s, 560 * s, swing=0.25, base=0.5)
        room.axes(1.0, 1.0)
        for k, (p, colour) in enumerate(cloud()):
            f.circle(*room.at(p), 10 * s, fill=colour, alpha=0.45 * f.on(2, 0.8))
        d, c, v = (0.70, 0.60, 0.22), (0.86, 0.66, 0.34), (0.14, 0.10, 0.76)
        f.line(*room.at(d), *room.at(c), "text", 6 * s, f.on(2, delay=0.8))
        room.dot(d, 24, "accent4", f.on(1), "dog", 70, -36, 6, "right")
        room.dot(c, 24, "accent4", f.on(2, delay=0.8), "cat", 70, 20, -58)
        room.dot(v, 24, "accent2", f.on(2, delay=1.6), "bicycle", 70, 30, 74)
        f.text("4,096 dimensions", f.cx, 310 * s, 60 * s, "muted", "semibold", alpha=f.on(1, delay=2.6))


def short_trip(f: Frame):
    """4. The words look at each other; the landmarks lead to a new point."""
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        f.text("32 layers", f.cx, 200 * s, 110 * s, "accent", alpha=f.on(0, delay=1.4))
        names = ("bigger", "dog", "cat", "?")
        ys = (360, 520, 680, 840)
        for k, (name, y) in enumerate(zip(names, ys)):
            f.label(name, 330 * s, y * s, 76 * s, "accent4" if k < 3 else "accent2")
        for k, y in enumerate(ys[:3]):
            p = f.on(0, 0.7, delay=0.3 + 0.2 * k)
            pts = [(f.lerp(405, (500, 455, 440)[k], q / 24) * s + (120 + 70 * (3 - k)) * s * math.sin(math.pi * q / 24), f.lerp(840, y, q / 24) * s) for q in range(25)]
            f.path(pts, "accent4", 9 * s, p, p)
        slabs(f, 110 * s, 980 * s, 860 * s, 130 * s, 32, f.on(0, delay=1.4), f.on(0, 1.8, delay=1.6))
    b = phase(f, 1)
    with f.group(alpha=b):
        f.text("a new point", f.cx, 200 * s, 100 * s, "accent4", alpha=f.on(1, delay=2.8))
        room = Space(f, 420 * s, 960 * s, 610 * s, swing=0.2, base=0.5)
        room.axes(1.0, 1.0)
        marks = [("bigger", (0.15, 0.25, 0.8)), ("dog", (0.45, 0.62, 0.45)), ("cat", (0.62, 0.35, 0.20))]
        end = (0.95, 0.72, 0.42)
        way = [room.at(p) for _, p in marks] + [room.at(end)]
        go = f.on(1, 3.2, delay=0.3, easing=linear)
        f.path(way, "text", 8 * s, 1.0, go)
        for k, (name, p) in enumerate(marks):
            room.dot(p, 24, "accent2", f.on(1, 0.3, delay=0.4 * k), name, 68, 0, -64 if k == 1 else 70)
        x, y = way[-1]
        f.circle(x, y, (44 + 10 * math.sin(f.t * 4)) * s, stroke="accent4", width=9 * s, alpha=f.on(1, 0.3, delay=3.3))
        f.circle(x, y, 13 * s, fill="accent4", alpha=f.on(1, 0.3, delay=3.3))


def short_choice(f: Frame):
    """5. A percentage for every token, then the draw."""
    s = f.u
    a = 1 - f.on(2, 0.4)
    with f.group(alpha=a):
        f.text("Which word fits best?", f.cx, 220 * s, 88 * s)
        for k, ((name, _, _), share) in enumerate(zip(CANDIDATES, (0.77, 0.17, 0.06))):
            y, p = (450 + 230 * k) * s, f.on(1, 0.6, delay=(0.0, 1.6, 2.8)[k])
            f.text(name, 90 * s, y - 85 * s, 84 * s, GREEN if k == 0 else "accent2", "bold", "left")
            f.text(f"{round(100 * share)}%", 990 * s, y - 85 * s, 84 * s, "text", "bold", "right", p)
            bar(f, 90 * s, y, 900 * s, 70 * s, share * p, GREEN if k == 0 else PINK)
        f.text("example values, 3 of 128,256 tokens", f.cx, 1090 * s, 42 * s, "muted", "semibold")
    b = f.on(2, 0.4)
    if b > 0:
        f.text("the draw", f.cx, 220 * s, 100 * s, GREEN, alpha=b)
        shares = [("A", 0.77, GREEN), ("The", 0.17, "accent2"), ("Dog", 0.06, PINK)]
        wheel(f, f.cx, 730 * s, 360 * s, shares, (720 + 230) * f.on(2, 2.4, easing=ease_out), b, 72 * s)


def short_again(f: Frame):
    """6. The token joins the text, and everything starts again."""
    s = f.u
    f.text("Who is bigger,", f.cx, 230 * s, 80 * s)
    f.text("a dog or a cat?", f.cx, 330 * s, 80 * s)
    n = 0 if f.t < f.cue(0).start + 0.6 else 1 if f.t < f.cue(0).start + 3.4 else min(9, 1 + int((f.t - f.cue(0).start - 3.4) / 0.42))
    x, y = 90 * s, 500 * s
    for k, word in enumerate(ANSWER[:n]):
        w = f.measure(word, 96 * s)
        if word == ".":
            x -= 24 * s
        elif x + w > 1000 * s:
            x, y = 90 * s, y + 125 * s
        f.text(word, x, y, 96 * s, "accent4" if k == n - 1 else GREEN, "bold", "left")
        x += w + 26 * s
    turn = f.t * 5.5 % 7
    for k in range(7):
        angle = -math.pi / 2 + 2 * math.pi * k / 7
        on = int(turn) == k
        f.circle(f.cx + math.cos(angle) * 170 * s, (950 + math.sin(angle) * 170) * s, (34 if on else 22) * s, fill=COLOURS[k], alpha=1 if on else 0.45)
    f.text("again", f.cx, 950 * s, 84 * s, "text")


def short_tool(f: Frame):
    """7. It predicts the next token; what it is not; a tool."""
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        f.text("an LLM", f.cx, 330 * s, 130 * s)
        f.text("predicts", f.cx, 570 * s, 130 * s, "accent4", alpha=f.on(0, delay=2.0))
        f.text("the next token", f.cx, 740 * s, 130 * s, GREEN, alpha=f.on(0, delay=2.4))
    b = phase(f, 1, 2)
    with f.group(alpha=b):
        struck(f, "sentient", f.cx, 270 * s, 120 * s, f.on(1, 0.3), f.on(1, 0.4, delay=0.9))
        struck(f, "intelligent", f.cx, 450 * s, 120 * s, f.on(1, 0.3, delay=1.3), f.on(1, 0.4, delay=1.9))
        f.text("applied algebra", f.cx, 680 * s, 110 * s, "accent", alpha=f.on(1, 0.4, delay=2.7))
        algebra(f, f.cx, 920 * s, 105 * s, f.on(1, 0.4, delay=2.7), f.on(1, 0.3, delay=3.1))
    c = phase(f, 2, 3)
    with f.group(alpha=c):
        f.text("It can't decide to…", f.cx, 330 * s, 72 * s, "muted", "semibold")
        struck(f, "kill us", f.cx, 560 * s, 130 * s, f.on(2, 0.3, delay=0.6), f.on(2, 0.4, delay=1.1))
        struck(f, "steal our jobs", f.cx, 790 * s, 124 * s, f.on(2, 0.3, delay=1.7), f.on(2, 0.4, delay=2.4))
    d = phase(f, 3)
    with f.group(alpha=d):
        f.text("a tool", f.cx, 260 * s, 190 * s, GREEN)
        hammer(f, f.cx, 640 * s, 480 * s)
        f.text("it depends on how we use it", f.cx, 1050 * s, 68 * s, "text", alpha=f.on(3, delay=1.2))


def short_together(f: Frame):
    """8. The lesson; chess; Kasparov; the full video."""
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        f.text("the winners:", f.cx, 280 * s, 100 * s)
        team(f, f.cx, 580 * s, 300 * s)
        f.text("who can work", f.cx, 880 * s, 120 * s, GREEN, alpha=f.on(0, delay=2.6))
        f.text("with AI", f.cx, 1020 * s, 120 * s, GREEN, alpha=f.on(0, delay=2.6))
    b = phase(f, 1, 2)
    with f.group(alpha=b):
        f.text("chess, for decades", f.cx, 230 * s, 96 * s, "accent4")
        board(f, 180 * s, 350 * s, 90 * s)
    c = phase(f, 2, 3)
    with f.group(alpha=c):
        f.text("“Don't fear", f.cx, 330 * s, 130 * s)
        f.text("intelligent", f.cx, 480 * s, 130 * s)
        f.text("machines", f.cx, 630 * s, 130 * s)
        f.text("— work with them.”", f.cx, 810 * s, 98 * s, GREEN, alpha=f.on(2, delay=4.6))
        f.text("Garry Kasparov, TED talk", f.cx, 1010 * s, 66 * s, "accent4", "semibold")
    d = phase(f, 3)
    with f.group(alpha=d):
        f.text("Follow the numbers,", f.cx, 480 * s, 100 * s)
        f.text("step by step", f.cx, 620 * s, 120 * s, "accent")
        f.label("Full video on the channel", f.cx, 860 * s, 64 * s, "accent3", alpha=f.on(3, delay=0.4))


SCENES = {
    "long": {1: question, 2: tokenizer, 3: embedding, 4: space, 5: position, 6: decoder, 7: unembedding, 8: softmax_scene,
             9: temperature, 10: sampling, 11: again, 12: tool, 13: together},
    "short": {1: short_dog, 2: short_tokens, 3: short_space, 4: short_trip, 5: short_choice, 6: short_again, 7: short_tool, 8: short_together},
}  # fmt: skip


# ------------------------------------------------------------------------------------------------ thumbnails


def thumbnail(f: Frame):
    """The long video: what a dog is, for the model."""
    s = f.u
    dog(f, 480 * s, 500 * s, 640 * s)
    f.text("=", 960 * s, 440 * s, 220 * s, "muted")
    f.text("5679", 1440 * s, 440 * s, 330 * s, "accent4")
    f.text("How AI sees a dog", f.cx, 930 * s, 170 * s)


def short_thumbnail(f: Frame):
    """The short: does ChatGPT know what a dog is?"""
    s = f.u
    f.text("Does ChatGPT", f.cx, 270 * s, 132 * s, "accent")
    f.text("know dogs?", f.cx, 430 * s, 150 * s)
    dog(f, f.cx + 10 * s, 880 * s, 620 * s)
    f.text("No.", f.cx, 1360 * s, 300 * s, RED)


THUMBNAIL = {"long": thumbnail, "short": short_thumbnail}
