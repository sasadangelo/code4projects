"""
The scenes of "What AI Really Is", drawn with video_kit: one function per scene of script.md (long version, 16:9).

Sizes are written for 1920×1080 and multiplied by f.u. Each scene is cut in phases, one per group of spoken lines
(phase()), so a drawing appears with the words that name it.
"""

import math

import skia
from video_kit import Frame, clamp, ease_out, pop

GREEN = "#4ade80"
RED = "#f87171"
INK = "#1e1b4b"  # text on a white card
PAPER = "#f8fafc"


# ------------------------------------------------------------------------------------------------ helpers


def phase(f: Frame, first: int, after: int | None = None) -> float:
    """1 while lines first … after-1 are said (after: the line that starts the next phase), fading in and out."""
    start = -1.0 if first == 0 else f.cue(first).start - 0.25
    end = f.duration + 1 if after is None else f.cue(after).start - 0.05
    return f.during(start, end, 0.35)


def within(f: Frame, line: int, share: float) -> float:
    """The moment at share (0–1) of a spoken line, in seconds from the scene's start."""
    cue = f.cue(line)
    return cue.start + share * (cue.end - cue.start)


def title(f: Frame, value: str, alpha: float = 1.0, y: float = 120, colour: str = "text", size: float = 56):
    f.text(value, f.cx, y * f.u, size * f.u, colour, alpha=alpha)


def typed(f: Frame, value: str, x: float, y: float, size: float, progress: float, colour="text", weight="bold"):
    """Text typed letter by letter, centred on x as a whole (it does not move while it grows)."""
    shown = value[: round(len(value) * clamp(progress))]
    left = x - f.measure(value, size, weight) / 2
    if shown:
        f.text(shown, left, y, size, colour, weight, "left")


def year_x(year: float, left: float, right: float, first=1950, last=2025) -> float:
    return left + (right - left) * (year - first) / (last - first)


def axis(f: Frame, left, right, y, alpha=1.0, progress=1.0, first=1950, last=2025, size=26):
    """A line of years with a tick every decade from 1950 to 2020."""
    s = f.u
    f.line(left, y, right, y, "border", 4 * s, alpha, progress)
    for year in range(1950, 2021, 10):
        x = year_x(year, left, right, first, last)
        shown = alpha * clamp((progress - (x - left) / (right - left)) * 8)
        f.circle(x, y, 6 * s, fill="muted", alpha=shown)
        f.text(str(year), x, y + 36 * s, size * s, "muted", "regular", alpha=shown)


HYPE = [(1950, 0.22), (1958, 0.82), (1966, 0.62), (1974, 0.1), (1981, 0.55), (1986, 0.64), (1993, 0.1), (2003, 0.34),
        (2012, 0.72), (2020, 0.96)]  # fmt: skip  # illustrative: the shape of the enthusiasm, not a measure


def hype(year: float) -> float:
    """The curve of enthusiasm at a year: cosine interpolation between the points of HYPE."""
    for (y0, v0), (y1, v1) in zip(HYPE, HYPE[1:]):
        if y0 <= year <= y1:
            k = (1 - math.cos(math.pi * (year - y0) / (y1 - y0))) / 2
            return v0 + (v1 - v0) * k
    return HYPE[-1][1] if year > HYPE[-1][0] else HYPE[0][1]


def hype_curve(f: Frame, left, right, top, bottom, upto: float, alpha=1.0, colour="accent2", width=5.0):
    """The curve from 1950 up to the year upto; returns the point at upto."""
    points = []
    year = 1950.0
    while year <= upto:
        points.append((year_x(year, left, right), bottom - (bottom - top) * hype(year)))
        year += 0.5
    end = (year_x(upto, left, right), bottom - (bottom - top) * hype(upto))
    points.append(end)
    f.path(points, colour, width * f.u, alpha)
    return end


def snow(f: Frame, left, right, top, bottom, alpha=1.0, count=46):
    """Flakes falling slowly over a region (a winter)."""
    s = f.u
    for n in range(count):
        seed = math.sin(n * 12.9898) * 43758.5453
        fx = seed - math.floor(seed)
        speed = 30 + 40 * ((n * 7) % 5) / 5
        y = top + ((n * 97 + f.t * speed * s) % (bottom - top))
        x = left + fx * (right - left) + 10 * s * math.sin(f.t * 1.3 + n)
        f.circle(x, y, (3 + n % 3) * s, fill="#e2e8f0", alpha=alpha * 0.8)


def check(f: Frame, x, y, size, colour=GREEN, alpha=1.0, progress=1.0):
    pts = [(x - size * 0.5, y), (x - size * 0.15, y + size * 0.35), (x + size * 0.5, y - size * 0.4)]
    f.path(pts, colour, size * 0.16, alpha, progress)


def cross(f: Frame, x, y, size, colour=RED, alpha=1.0):
    h = size * 0.4
    f.line(x - h, y - h, x + h, y + h, colour, size * 0.15, alpha)
    f.line(x + h, y - h, x - h, y + h, colour, size * 0.15, alpha)


def robot(f: Frame, cx, cy, size, colour="accent", alpha=1.0):
    """A friendly machine: a head with an antenna, two eyes and a mouth, size tall."""
    s = size
    f.line(cx, cy - s * 0.38, cx, cy - s * 0.5, colour, s * 0.05, alpha)
    f.circle(cx, cy - s * 0.53, s * 0.06, fill=colour, alpha=alpha)
    f.rect(cx - s * 0.42, cy - s * 0.38, s * 0.84, s * 0.72, s * 0.16, fill=colour, alpha=alpha)
    for side in (-1, 1):
        f.circle(cx + side * s * 0.17, cy - s * 0.06, s * 0.08, fill="#0c1016", alpha=alpha)
    f.rect(cx - s * 0.16, cy + s * 0.14, s * 0.32, s * 0.06, s * 0.03, fill="#0c1016", alpha=alpha)


def keyhole(f: Frame, cx, cy, size, fill=None, stroke=None, width=4.0, alpha=1.0):
    """A keyhole: a round top and a flared foot, size tall, centred on (cx, cy)."""
    r = size * 0.27
    top = cy - size * 0.5 + r
    foot = skia.Path()
    foot.moveTo(cx - r * 0.45, top + r * 0.6)
    foot.lineTo(cx + r * 0.45, top + r * 0.6)
    foot.lineTo(cx + r * 0.95, cy + size * 0.5)
    foot.lineTo(cx - r * 0.95, cy + size * 0.5)
    foot.close()
    shape = skia.Path()
    shape.addCircle(cx, top, r)
    shape = skia.Op(shape, foot, skia.PathOp.kUnion_PathOp) or shape
    if fill:
        f.canvas.drawPath(shape, f._paint(fill, alpha))
    if stroke:
        f.canvas.drawPath(shape, f._paint(stroke, alpha, width))


_SYMBOLS = None


def glyph(f: Frame, char: str, x: float, y: float, size: float, colour: str, alpha=1.0):
    """A chess piece from Apple Symbols, or a disc where the font is missing."""
    global _SYMBOLS
    if _SYMBOLS is None:
        face = skia.Typeface("Apple Symbols")
        _SYMBOLS = face if face.getFamilyName() == "Apple Symbols" else False
    if _SYMBOLS:
        font = skia.Font(_SYMBOLS, size)
        width = font.measureText(char)
        f.canvas.drawString(char, x - width / 2, y + size * 0.35, font, f._paint(colour, alpha))
    else:
        f.circle(x, y, size * 0.3, fill=colour, alpha=alpha)


# ------------------------------------------------------------------------------------------------ 1


def born(f: Frame):
    s = f.u
    title(f, "When was AI born?", f.on(0), 130)
    left, right, y = 260 * s, 1660 * s, 720 * s
    axis(f, left, right, y, f.on(0, 0.8))
    switch = f.cue(2).start
    if f.t < f.cue(1).start:
        year = 2022.0
    elif f.t < switch:
        year = 2016 + 6 * math.sin((f.t - f.cue(1).start) * 1.7 + math.pi / 2)
    else:
        start = 2016 + 6 * math.sin((switch - f.cue(1).start) * 1.7 + math.pi / 2)
        year = f.lerp(start, 1950, f.on(2, 2.2))
    rolled = f.on(2, 2.2) >= 1
    # the band of the usual guesses
    band = f.on(1, 0.6)
    x0, x1 = year_x(2010, left, right), year_x(2022, left, right)
    f.rect(x0, y - 28 * s, x1 - x0, 56 * s, 28 * s, fill="accent2", alpha=0.22 * band)
    f.text("most guesses", (x0 + x1) / 2, y - 62 * s, 26 * s, "accent2", "semibold", alpha=band)
    # the Moon landing
    moon = f.on(3, 0.6, easing=pop)
    mx = year_x(1969, left, right)
    f.circle(mx, y, 11 * s * moon, fill="accent4")
    f.text("Moon landing, 1969", mx, y - 62 * s, 26 * s, "accent4", "semibold", alpha=f.on(3))
    f.text("“overnight?”", x1, y - 110 * s, 30 * s, "muted", "italic", alpha=f.on(4))
    # the cursor and the year
    x = year_x(year, left, right)
    f.glow(x, y, 46 * s, "accent", 0.7 * f.on(0))
    f.circle(x, y, 13 * s, fill="accent", alpha=f.on(0))
    colour = "accent" if rolled else "text"
    f.text(str(round(year)), f.cx, 400 * s, 210 * s, colour, alpha=f.on(0))
    if rolled:
        f.glow(f.cx, 400 * s, 260 * s, "accent", 0.18 * f.since(switch + 2.2, 0.8))


# ------------------------------------------------------------------------------------------------ 2


def promise(f: Frame):
    s = f.u
    a = phase(f, 0, 2)
    left, right, top, bottom = 260 * s, 1660 * s, 300 * s, 690 * s
    with f.group(alpha=a):
        title(f, "Seventy years of AI", 1)
        axis(f, left, right, 770 * s, 1, f.on(0, 1.2))
        drawn = f.since(f.cue(0).start + 0.4, f.cue(1).end - f.cue(0).start - 0.4)
        hype_curve(f, left, right, top, bottom, f.lerp(1950, 2020, drawn))
        marks = [(1958, "big ideas", "accent2"), (1974, "failures", RED), (1993, "failures", RED),
                 (2017, "one paper", "accent")]  # fmt: skip
        for n, (year, word, colour) in enumerate(marks):
            shown = f.on(1, 0.5, delay=0.5 + n * 0.7, easing=pop)
            x, yv = year_x(year, left, right), bottom - (bottom - top) * hype(year)
            f.circle(x, yv, 10 * s * shown, fill=colour)
            above = yv - 44 * s if hype(year) > 0.5 else yv + 44 * s
            f.text(word, x, above, 28 * s, colour, "semibold", alpha=shown)
    b = phase(f, 2)
    with f.group(alpha=b):
        big = f.on(2, 0.8, easing=ease_out)
        f.circle(f.cx, 560 * s, 340 * s * big, fill="accent2", alpha=0.1)
        f.circle(f.cx, 560 * s, 340 * s * big, stroke="accent2", width=4 * s)
        f.text("the whole field of AI", f.cx, 290 * s, 36 * s, "accent2", "semibold", alpha=big)
        small = f.on(2, 0.6, delay=1.6, easing=pop)
        f.circle(1130 * s, 730 * s, 64 * s * small, fill="accent")
        f.text("what we talk about", 1130 * s - 90 * s, 730 * s, 30 * s, "text", "semibold", "right", small)


# ------------------------------------------------------------------------------------------------ 3


def turing(f: Frame):
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        f.text("1950", f.cx, 190 * s, 104 * s, "accent", alpha=f.on(0))
        f.text("Alan Turing", f.cx, 275 * s, 40 * s, "muted", "semibold", alpha=f.on(1))
        typing = f.since(within(f, 1, 0.55), 1.3, easing=lambda x: x)
        vague = f.on(2)
        with f.group(alpha=1 - 0.55 * vague):
            typed(f, "Can machines think?", f.cx, 500 * s, 92 * s, typing)
        f.label("too vague", f.cx, 640 * s, 36 * s, RED, alpha=vague)
        f.label("what does “think” mean?", f.cx - 260 * s, 790 * s, 34 * s, "accent4", alpha=f.on(3))
        game = f.on(3, 0.6, delay=max(0.6, (f.cue(3).end - f.cue(3).start) * 0.55))
        f.arrow(f.cx + 50 * s, 790 * s, f.cx + 170 * s, 790 * s, "accent3", 5 * s, game, game)
        f.label("a game", f.cx + 290 * s, 790 * s, 36 * s, "accent3", alpha=game)

    b = phase(f, 4, 7)
    with f.group(alpha=b):
        title(f, "The imitation game", 1, 140)
        f.person(380 * s, 520 * s, 190 * s, "accent4")
        f.text("Judge", 380 * s, 680 * s, 32 * s, "text", "semibold")
        f.rect(860 * s, 340 * s, 40 * s, 420 * s, 20 * s, stroke="muted", width=3 * s)
        f.text("text only", 880 * s, 800 * s, 26 * s, "muted", "regular")
        swap = f.on(6, 1.0)
        tops = [f.lerp(330, 590, swap) * s, f.lerp(590, 330, swap) * s]
        reveal = f.during(f.cue(5).start, f.cue(6).start + 0.3, 0.3)
        for n, top in enumerate(tops):
            f.rect(1200 * s, top, 170 * s, 170 * s, 22 * s, fill="surface", stroke="border", width=3 * s)
            f.text("?", 1285 * s, top + 85 * s, 90 * s, "text", alpha=1 - reveal)
            if n == 0:
                f.person(1285 * s, top + 92 * s, 120 * s, "accent2", reveal)
            else:
                robot(f, 1285 * s, top + 92 * s, 120 * s, "accent", reveal)
        for k in range(3):  # notes going across the wall, both ways
            p = (f.t * 0.45 + k / 3) % 1
            to_box = k % 2 == 0
            x = f.lerp(500, 1180, p if to_box else 1 - p) * s
            yy = f.lerp(470, (420 if k == 0 else 680), p if to_box else 1 - p) * s
            colour = "muted" if to_box else "accent2"
            f.rect(x - 22 * s, yy - 11 * s, 44 * s, 22 * s, 5 * s, fill=colour, alpha=0.9 * f.on(4))
        passes = f.on(6, 0.6, delay=max(1.2, (f.cue(6).end - f.cue(6).start) * 0.7), easing=pop)
        f.label("the machine passes", 1285 * s, 860 * s, 30 * s, GREEN, alpha=passes)

    c = phase(f, 7)
    with f.group(alpha=c):
        title(f, "The Turing test", f.on(7), 170, "accent", 72)
        f.text("What is a machine?", f.cx, 470 * s, 70 * s, "text", alpha=f.on(8))
        width = f.measure("What is a machine?", 70 * s) + 40 * s
        f.line(f.cx - width / 2, 474 * s, f.cx + width / 2, 474 * s, RED, 7 * s, progress=f.on(9, 0.6))
        f.text("What can it do?", f.cx, 640 * s, 84 * s, "accent3", alpha=f.on(9, 0.6, delay=0.3))


# ------------------------------------------------------------------------------------------------ 4


def dartmouth(f: Frame):
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        f.text("Summer 1956", f.cx, 150 * s, 68 * s, "accent", alpha=f.on(0))
        f.text("Dartmouth College", f.cx, 222 * s, 34 * s, "muted", "semibold", alpha=f.on(1))
        for n in range(7):
            shown = f.on(1, 0.45, delay=0.15 * n, easing=pop)
            with f.group(alpha=shown, x=f.cx + (n - 3) * 140 * s, y=390 * s, scale=max(shown, 0.01)):
                f.person(0, 0, 120 * s, "accent2" if n % 2 == 0 else "accent3")
        typing = f.since(within(f, 2, 0.5), 1.4, easing=lambda x: x)
        typed(f, "Artificial Intelligence", f.cx, 590 * s, 96 * s, typing)
        quote = f.on(3, 0.7)
        with f.group(alpha=quote, y=(1 - quote) * 20 * s):
            f.rect(330 * s, 700 * s, 1260 * s, 190 * s, 22 * s, fill="surface", stroke="border", width=2 * s)
            f.text("“The science and engineering of making intelligent machines”", f.cx, 772 * s, 40 * s,
                   "text", "italic", max_width=1160 * s)  # fmt: skip
            f.text("John McCarthy", 1540 * s, 848 * s, 28 * s, "accent", "semibold", "right")

    b = phase(f, 4)
    with f.group(alpha=b):
        goal_x, goal_y = 1380 * s, 520 * s
        ring = f.on(4, 0.7, easing=pop)
        f.circle(goal_x, goal_y, 120 * s * ring, stroke="accent", width=30 * s)
        f.circle(goal_x, goal_y, 44 * s * ring, fill="accent")
        f.glow(goal_x, goal_y, 260 * s, "accent", 0.25 * f.on(6, 1.0))
        f.text("The goal", goal_x, goal_y + 200 * s, 44 * s, "accent", alpha=ring)
        f.text("Many possible methods", 560 * s, 200 * s, 40 * s, "muted", "semibold", alpha=f.on(5))
        methods = [("Hand-written rules", "accent2"), ("Search", "accent3"), ("Learning from data", "accent4"),
                   ("Like a brain?", "accent6")]  # fmt: skip
        for n, (name, colour) in enumerate(methods):
            shown = f.on(5, 0.5, delay=0.45 * n)
            y = (330 + 130 * n) * s
            width, _ = f.label(name, 560 * s, y, 34 * s, colour, alpha=shown)
            f.arrow(560 * s + width / 2 + 20 * s, y, goal_x - 150 * s, goal_y + (n - 1.5) * 40 * s, colour,
                    4 * s, shown, f.on(5, 0.7, delay=0.45 * n + 0.2))  # fmt: skip
        f.text("not required", 560 * s, 780 * s, 28 * s, "accent6", "italic", alpha=f.on(5, 0.5, delay=2.2))


# ------------------------------------------------------------------------------------------------ 5


def hype_view(f: Frame, upto: float, label: str = "", winters=(), alpha=1.0):
    s = f.u
    left, right, top, bottom = 200 * s, 1720 * s, 260 * s, 760 * s
    with f.group(alpha=alpha):
        title(f, "Hope and disappointment", 1, 130)
        axis(f, left, right, 850 * s)
        x, y = hype_curve(f, left, right, top, bottom, upto)
        f.glow(x, y, 40 * s, "accent", 0.8)
        f.circle(x, y, 12 * s, fill="accent")
        for year, strength in winters:
            wx = year_x(year, left, right)
            snow(f, wx - 150 * s, wx + 150 * s, 380 * s, 820 * s, strength)
        if label:
            f.label(label, x, y - 90 * s, 34 * s, "accent2", alpha=f.since(0.2, 0.6))


def winters(f: Frame):
    s = f.u
    # 0 — the roller coaster
    hype_view(f, f.lerp(1950, 2020, f.since(0.2, max(1.0, f.cue(1).start - 0.4))), alpha=phase(f, 0, 1))

    # 1–2 — the perceptron and the newspapers
    b = phase(f, 1, 3)
    with f.group(alpha=b):
        title(f, "1958: the perceptron", 1, 130)
        node = (960 * s, 420 * s)
        shapes = ["triangle", "square", "circle"]
        for n, shape in enumerate(shapes):
            y = (290 + 130 * n) * s
            shown = f.on(1, 0.5, delay=0.3 * n)
            f.line(660 * s, y, node[0] - 60 * s, node[1], "muted", 3 * s, shown, f.on(1, 0.6, delay=0.3 * n))
            f.circle(640 * s, y, 26 * s, stroke="accent2", width=4 * s, alpha=shown)
            sx = 540 * s
            if shape == "triangle":
                f.path([(sx, y - 24 * s), (sx + 26 * s, y + 20 * s), (sx - 26 * s, y + 20 * s)], "accent4",
                       4 * s, shown, close=True, fill="accent4")  # fmt: skip
            elif shape == "square":
                f.rect(sx - 22 * s, y - 22 * s, 44 * s, 44 * s, 4 * s, fill="accent3", alpha=shown)
            else:
                f.circle(sx, y, 24 * s, fill="accent6", alpha=shown)
        f.circle(*node, 62 * s, fill="accent", alpha=f.on(1))
        f.arrow(node[0] + 70 * s, node[1], 1260 * s, node[1], "accent", 5 * s, f.on(1), f.on(1, 0.8, delay=1.0))
        f.label("a shape", 1370 * s, node[1], 32 * s, "accent", alpha=f.on(1, 0.5, delay=1.6))
        paper = f.on(2, 0.7, easing=pop)
        with f.group(alpha=paper, x=f.cx, y=790 * s, rotate=-2 * paper):
            f.rect(-440 * s, -95 * s, 880 * s, 190 * s, 10 * s, fill=PAPER)
            f.text("THE NEWSPAPERS, 1958", 0, -50 * s, 22 * s, RED, "bold")
            f.text("Machines that will walk, talk and see!", 0, 10 * s, 48 * s, INK, "bold")
            f.line(-360 * s, 62 * s, 360 * s, 62 * s, "#cbd5e1", 4 * s)

    # 3–7 — the staircase light and the line that cannot split it
    c = phase(f, 3, 8)
    with f.group(alpha=c):
        title(f, "A very simple rule", 1, 130)
        bulb = (560 * s, 360 * s)
        switches = [(440 * s, 640 * s), (680 * s, 640 * s)]
        states = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if f.t >= f.cue(5).start:
            state = states[int((f.t - f.cue(5).start) / 1.3) % 4]
        else:
            state = (0, 0)
        lit = state[0] ^ state[1]
        f.text("a staircase light", 560 * s, 230 * s, 32 * s, "muted", "semibold")
        for (sx, sy), on in zip(switches, state):
            f.path([(bulb[0], bulb[1] + 70 * s), (bulb[0], 500 * s), (sx, 500 * s), (sx, sy - 70 * s)], "border",
                   4 * s)  # fmt: skip
            f.rect(sx - 45 * s, sy - 70 * s, 90 * s, 140 * s, 16 * s, fill="surface", stroke="border", width=3 * s)
            knob = sy - 28 * s if on else sy + 28 * s
            f.rect(sx - 26 * s, knob - 26 * s, 52 * s, 52 * s, 10 * s, fill=GREEN if on else "muted")
        if lit:
            f.glow(*bulb, 150 * s, "accent4", 0.6)
        f.circle(*bulb, 70 * s, fill="accent4" if lit else "surface", stroke="border", width=3 * s)
        f.text("flip either switch: the light changes", 560 * s, 790 * s, 28 * s, "accent4", "semibold",
               alpha=f.on(6))  # fmt: skip
        right = f.on(7, 0.6)
        with f.group(alpha=right):
            box = (1120 * s, 300 * s, 440 * s, 440 * s)
            f.text("One straight line?", box[0] + box[2] / 2, 230 * s, 40 * s, "text")
            f.line(box[0], box[1] + box[3], box[0] + box[2], box[1] + box[3], "muted", 3 * s)
            f.line(box[0], box[1], box[0], box[1] + box[3], "muted", 3 * s)
            pts = [(0, 0, "muted"), (1, 1, "muted"), (1, 0, "accent4"), (0, 1, "accent4")]
            for px, py, colour in pts:
                x = box[0] + (0.2 + 0.6 * px) * box[2]
                y = box[1] + (0.8 - 0.6 * py) * box[3]
                f.circle(x, y, 22 * s, fill=colour)
            angle = 0.9 * math.sin(f.t * 1.4)
            mx, my = box[0] + box[2] / 2, box[1] + box[3] / 2
            dx, dy = math.cos(angle + 1.1) * 260 * s, math.sin(angle + 1.1) * 260 * s
            f.line(mx - dx, my - dy, mx + dx, my + dy, "accent", 5 * s)
            f.text("no line splits the two colours", mx, 810 * s, 28 * s, RED, "semibold")

    # 8 — the first winter
    hype_view(f, 1975, "the first AI winter", [(1974, 1.0)], alpha=phase(f, 8, 9))

    # 9–10 — expert systems
    e = phase(f, 9, 11)
    with f.group(alpha=e):
        title(f, "1980s: expert systems", 1, 130)
        rules = ["IF fever AND cough THEN check for flu", "IF engine is cold THEN wait",
                 "IF balance < 0 THEN call the client", "IF temperature > 90 THEN stop",
                 "IF order is late THEN send an alert"]  # fmt: skip
        rows = round(f.lerp(1, 13, f.on(9, 3.2, easing=ease_out)))
        for n in range(rows):
            broken = f.t >= f.cue(10).start + 0.4 * (n % 4) and n % 3 == 1
            shake = 6 * s * math.sin(f.t * 30 + n) if broken else 0
            y = (210 + 52 * n) * s
            f.rect(560 * s + shake, y, 800 * s, 42 * s, 8 * s, fill="surface", stroke=RED if broken else "accent2",
                   width=2 * s)  # fmt: skip
            f.text(rules[n % len(rules)], 590 * s + shake, y + 21 * s, 24 * s, RED if broken else "text",
                   "regular", "left", mono=True)  # fmt: skip

    # 11 — the second winter
    hype_view(f, 1994, "a second winter", [(1974, 0.35), (1993, 1.0)], alpha=phase(f, 11))


# ------------------------------------------------------------------------------------------------ 6 (layers)


def network_nodes(f: Frame, layers, xs, cy=540, gap=120):
    s = f.u
    return [[(x, cy * s + (i - (n - 1) / 2) * gap * s) for i in range(n)] for x, n in zip(xs, layers)]


def draw_network(f: Frame, nodes, alpha=1.0, edge_alpha=0.35, colour="accent"):
    s = f.u
    for left, right in zip(nodes, nodes[1:]):
        for a_ in left:
            for b_ in right:
                f.line(*a_, *b_, "muted", 2 * s, edge_alpha * alpha)
    for layer in nodes:
        for x, y in layer:
            f.circle(x, y, 24 * s, fill="surface", stroke=colour, width=4 * s, alpha=alpha)


def layers(f: Frame):
    s = f.u
    # 0–5 — two lines instead of one: XOR with three neurons
    a = phase(f, 0, 6)
    with f.group(alpha=a):
        title(f, "More than one neuron", 1, 120)
        box = (200 * s, 260 * s, 520 * s, 520 * s)

        def at(px, py):
            return box[0] + (0.2 + 0.6 * px) * box[2], box[1] + (0.8 - 0.6 * py) * box[3]

        f.line(box[0], box[1] + box[3], box[0] + box[2], box[1] + box[3], "muted", 3 * s)
        f.line(box[0], box[1], box[0], box[1] + box[3], "muted", 3 * s)
        f.text("bottom switch", box[0] + box[2] / 2, box[1] + box[3] + 36 * s, 26 * s, "muted", "regular")
        f.text("top switch", box[0] - 20 * s, box[1] - 30 * s, 26 * s, "muted", "regular", "left")
        band = f.on(4, 0.8)
        lines = [(0.5, "accent2", 2), (1.5, "accent4", 3)]  # px + py = c: OR below 0.5, AND above 1.5
        f.canvas.save()
        f.canvas.clipRect(skia.Rect.MakeXYWH(*box))
        corners = [at(-0.3, 0.8), at(0.8, -0.3), at(1.8, -0.3), at(-0.3, 1.8)]
        f.path(corners, None, 0, 0.16 * band, close=True, fill="accent4")
        for c, colour, line in lines:
            drawn = f.on(line, 0.9)
            f.line(*at(-0.3, c + 0.3), *at(c + 0.3, -0.3), colour, 5 * s, progress=drawn)
        f.canvas.restore()
        lit = f.on(5, 0.4) >= 1
        for px, py in [(0, 0), (1, 1), (1, 0), (0, 1)]:
            on = px != py
            f.circle(*at(px, py), 24 * s, fill=("accent4" if on else "muted"))
        # the network: two switches, two neurons, one light
        inputs = [(1000 * s, 420 * s), (1000 * s, 660 * s)]
        hidden = [(1290 * s, 420 * s), (1290 * s, 660 * s)]
        out = (1580 * s, 540 * s)
        for n, (x, y) in enumerate(inputs):
            f.rect(x - 34 * s, y - 44 * s, 68 * s, 88 * s, 14 * s, fill="surface", stroke="border", width=3 * s)
            f.text(["bottom", "top"][n], x, y + 76 * s, 24 * s, "muted", "regular")
        names = [("at least one up", "accent2", 2), ("both up", "accent4", 3)]
        for n, ((x, y), (label, colour, line)) in enumerate(zip(hidden, names)):
            shown = f.on(1, 0.5, delay=0.3 * n)
            for ix, iy in inputs:
                f.line(ix + 40 * s, iy, x - 30 * s, y, "muted", 2 * s, 0.5 * shown)
            f.circle(x, y, 30 * s, fill="surface", stroke=colour, width=5 * s, alpha=shown)
            f.circle(x, y, 18 * s, fill=colour, alpha=f.on(line, 0.4))
            f.text(label, x, y - 62 * s, 28 * s, colour, "semibold", alpha=f.on(line, 0.5))
        third = f.on(4, 0.6, easing=pop)
        for x, y in hidden:
            f.line(x + 34 * s, y, out[0] - 34 * s, out[1], "muted", 2 * s, 0.6 * third)
        f.circle(*out, 34 * s, fill="surface", stroke="accent", width=5 * s, alpha=third)
        f.text("yes, and not yes", out[0], out[1] + 70 * s, 26 * s, "accent", "semibold", alpha=f.on(4, 0.5, delay=1.0))
        if lit:
            f.glow(out[0], out[1] - 150 * s, 120 * s, "accent4", 0.6)
        f.circle(out[0], out[1] - 150 * s, 50 * s, fill="accent4" if lit else "surface", stroke="border", width=3 * s,
                 alpha=third)  # fmt: skip
        f.line(out[0], out[1] - 100 * s, out[0], out[1] - 36 * s, "border", 3 * s, third)

    # 6–10 — layers, and how to train them
    b = phase(f, 6, 11)
    with f.group(alpha=b):
        title(f, "1986: backpropagation" if f.t >= f.cue(8).start else "Layers of neurons", 1, 120)
        xs = [560 * s, 820 * s, 1080 * s, 1340 * s]
        nodes = network_nodes(f, [3, 4, 4, 1], xs)
        for n, layer in enumerate(nodes):
            shown = f.on(6, 0.5, delay=0.35 * n)
            draw_network(f, [layer], shown)
            if n:
                for a_ in nodes[n - 1]:
                    for b_ in layer:
                        f.line(*a_, *b_, "muted", 2 * s, 0.35 * shown)
        blame = f.on(7, 0.5)
        ox, oy = nodes[-1][0]
        f.circle(ox, oy, 26 * s, fill=RED, alpha=blame)
        f.text("error", ox + 50 * s, oy, 30 * s, RED, "semibold", "left", blame)
        asking = blame * (1 - f.on(9, 0.5))
        for k, (a_, b_) in enumerate(
            [(nodes[0][0], nodes[1][1]), (nodes[1][2], nodes[2][0]), (nodes[2][3], nodes[3][0])]
        ):
            mx, my = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
            f.text("?", mx, my - 24 * s, 44 * s, "accent4", alpha=asking * f.on(7, 0.4, delay=0.5 + 0.3 * k))
        if f.t >= f.cue(9).start:
            p = ((f.t - f.cue(9).start) / 1.8) % 1
            k = p * 3
            idx = 3 - min(int(k), 2)
            q = k - (3 - idx)
            for a_ in nodes[idx]:
                for b_ in nodes[idx - 1]:
                    f.line(*a_, f.lerp(a_[0], b_[0], q), f.lerp(a_[1], b_[1], q), RED, 3 * s, 0.7)
            f.arrow(1300 * s, 860 * s, 600 * s, 860 * s, RED, 4 * s, f.on(9, 0.6), f.on(9, 1.2))
            f.text("from the last layer to the first", f.cx, 910 * s, 30 * s, RED, "semibold", alpha=f.on(9, 0.6))
        f.label("still used today", f.cx, 230 * s, 32 * s, GREEN, alpha=f.on(10, 0.5))

    # 11–13 — the limit: a few layers, too little data and computing power
    c = phase(f, 11)
    with f.group(alpha=c):
        title(f, "The 1980s: a few layers", f.on(11), 120)
        draw_network(f, network_nodes(f, [2, 3, 1], [300 * s, 520 * s, 740 * s], cy=480), f.on(11, 0.6))
        gauges = [("data", "accent3"), ("computing power", "accent2")]
        for n, (name, colour) in enumerate(gauges):
            shown = f.on(12, 0.5, delay=0.6 * n)
            y = (330 + 170 * n) * s
            f.text(name, 1000 * s, y, 34 * s, "text", "semibold", "left", shown)
            f.rect(1000 * s, y + 34 * s, 620 * s, 44 * s, 22 * s, fill="surface", stroke="border", width=2 * s,
                   alpha=shown)  # fmt: skip
            f.rect(1000 * s, y + 34 * s, 620 * s * 0.1 * shown, 44 * s, 22 * s, fill=RED, alpha=shown)
            f.text("far from enough", 1620 * s, y, 26 * s, RED, "semibold", "right", shown)
        wait = f.on(13, 0.8)
        f.arrow(300 * s, 820 * s, f.lerp(300, 1400, wait) * s, 820 * s, "accent", 6 * s, wait, wait, head=26 * s)
        f.text("1986", 300 * s, 870 * s, 30 * s, "muted", "semibold", alpha=wait)
        f.label("deep networks: the 2010s", 1560 * s, 820 * s, 34 * s, "accent", alpha=f.on(13, 0.5, delay=0.6))


# ------------------------------------------------------------------------------------------------ 7

BOARD = [(4, 0, "♜", 0), (6, 0, "♚", 0), (5, 1, "♟", 0), (6, 1, "♟", 0), (7, 1, "♟", 0), (5, 2, "♟", 0),
         (3, 3, "♛", 0), (4, 4, "♞", 1), (2, 5, "♕", 1), (6, 6, "♙", 1), (7, 6, "♙", 1), (5, 7, "♖", 1),
         (6, 7, "♔", 1)]  # fmt: skip  # illustrative position


def tile_icon(f: Frame, kind: str, cx, cy, size):
    s = size
    if kind == "cat":
        f.circle(cx, cy + s * 0.05, s * 0.28, fill="accent4")
        f.path([(cx - s * 0.26, cy - s * 0.05), (cx - s * 0.2, cy - s * 0.36), (cx - s * 0.04, cy - s * 0.2)],
               "accent4", 2, close=True, fill="accent4")  # fmt: skip
        f.path([(cx + s * 0.26, cy - s * 0.05), (cx + s * 0.2, cy - s * 0.36), (cx + s * 0.04, cy - s * 0.2)],
               "accent4", 2, close=True, fill="accent4")  # fmt: skip
    elif kind == "car":
        f.rect(cx - s * 0.36, cy - s * 0.06, s * 0.72, s * 0.22, s * 0.06, fill=RED)
        f.rect(cx - s * 0.2, cy - s * 0.22, s * 0.4, s * 0.2, s * 0.06, fill=RED)
        for side in (-1, 1):
            f.circle(cx + side * s * 0.2, cy + s * 0.18, s * 0.08, fill="#0c1016", stroke="muted", width=2)
    elif kind == "tree":
        f.rect(cx - s * 0.05, cy + s * 0.05, s * 0.1, s * 0.26, 2, fill="#a16207")
        f.circle(cx, cy - s * 0.06, s * 0.22, fill=GREEN)
    elif kind == "house":
        f.path([(cx - s * 0.3, cy - s * 0.02), (cx, cy - s * 0.3), (cx + s * 0.3, cy - s * 0.02)], RED, 2,
               close=True, fill=RED)  # fmt: skip
        f.rect(cx - s * 0.22, cy - s * 0.02, s * 0.44, s * 0.3, 2, fill="accent2")
    elif kind == "sun":
        for n in range(8):
            a = n * math.pi / 4
            f.line(cx + math.cos(a) * s * 0.2, cy + math.sin(a) * s * 0.2, cx + math.cos(a) * s * 0.32,
                   cy + math.sin(a) * s * 0.32, "accent4", s * 0.04)  # fmt: skip
        f.circle(cx, cy, s * 0.15, fill="accent4")
    elif kind == "fish":
        f.path([(cx + s * 0.1, cy), (cx + s * 0.34, cy - s * 0.16), (cx + s * 0.34, cy + s * 0.16)], "accent3", 2,
               close=True, fill="accent3")  # fmt: skip
        f.canvas.drawOval(skia.Rect.MakeXYWH(cx - s * 0.32, cy - s * 0.15, s * 0.5, s * 0.3), f._paint("accent3", 1))
        f.circle(cx - s * 0.18, cy - s * 0.03, s * 0.03, fill="#0c1016")


def comeback(f: Frame):
    s = f.u
    # 0–2 — Deep Blue
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        title(f, "1997: Deep Blue beats Garry Kasparov", 1, 130)
        left, top, cell = 260 * s, 300 * s, 56 * s
        for row in range(8):
            for col in range(8):
                light = (row + col) % 2 == 0
                f.rect(left + col * cell, top + row * cell, cell, cell, 0, fill="#ddd6fe" if light else "#7c6bc4")
        for col, row, char, white in BOARD:
            glyph(f, char, left + (col + 0.5) * cell, top + (row + 0.5) * cell, 46 * s, "#ffffff" if white else INK)
        tree = f.on(1, 2.4, easing=ease_out)
        root = (left + 8 * cell + 30 * s, top + 4 * cell)
        level = [root]
        spread = 200 * s
        for depth in range(4):
            nxt = []
            for px, py in level:
                for k in (-1, 0, 1):
                    child = (px + 120 * s, py + k * spread)
                    f.line(px, py, *child, "accent2", 2 * s, 0.6, clamp(tree * 4 - depth))
                    nxt.append(child)
            level = nxt
            spread /= 3
        count = round(f.lerp(0, 200_000_000, f.on(1, 1.6, delay=0.4, easing=ease_out)))
        shown = f.on(1, 0.5, delay=0.4)
        f.rect(1300 * s, 400 * s, 480 * s, 150 * s, 20 * s, fill="surface", stroke="accent", width=3 * s, alpha=shown)
        f.text(f"{count:,}", 1540 * s, 455 * s, 64 * s, "accent", alpha=shown)
        f.text("positions per second", 1540 * s, 515 * s, 28 * s, "muted", "semibold", alpha=shown)
        f.label("search + grandmasters' rules", 1540 * s, 660 * s, 34 * s, "accent4", alpha=f.on(2))
        never = f.on(3, 0.5)
        cross(f, 1330 * s, 770 * s, 34 * s, alpha=never)
        f.text("it does not learn on its own", 1370 * s, 770 * s, 30 * s, "text", "semibold", "left", never)

    # 3–6 — AlexNet
    b = phase(f, 4, 8)
    with f.group(alpha=b):
        title(f, "2012: AlexNet", 1, 130)
        kinds = ["cat", "car", "tree", "house", "sun", "fish"]
        for n, kind in enumerate(kinds):
            x = (300 + (n % 3) * 190) * s
            y = (290 + (n // 3) * 220) * s
            shown = f.on(4, 0.5, delay=0.12 * n)
            with f.group(alpha=shown):
                f.rect(x, y, 160 * s, 160 * s, 18 * s, fill="surface", stroke="border", width=2 * s)
                tile_icon(f, kind, x + 80 * s, y + 80 * s, 150 * s)
            f.text(kind, x + 80 * s, y + 186 * s, 26 * s, "accent3", "semibold", alpha=f.on(5, 0.4, delay=0.25 * n))
        bars = f.on(6, 1.0, easing=ease_out)
        base = 760 * s
        f.text("Error rate", 1440 * s, 300 * s, 34 * s, "muted", "semibold", alpha=bars)
        f.rect(1260 * s, base - 360 * s * bars, 140 * s, 360 * s * bars, 10 * s, fill="#94a3b8")
        f.rect(1480 * s, base - 216 * s * bars, 140 * s, 216 * s * bars, 10 * s, fill="accent")
        f.text("runner-up", 1330 * s, base + 36 * s, 28 * s, "text", "semibold", alpha=bars)
        f.text("AlexNet", 1550 * s, base + 36 * s, 28 * s, "text", "semibold", alpha=bars)
        f.text("about 40% lower", 1550 * s, base - 250 * s, 30 * s, "accent", "semibold", alpha=f.on(6, 0.5, delay=0.8))
        f.label("labeled images", 480 * s, 830 * s, 32 * s, "accent3", alpha=f.on(7, 0.5, delay=0.8))
        f.label("graphics cards", 820 * s, 830 * s, 32 * s, "accent2", alpha=f.on(7, 0.5, delay=1.6))

    # 7–8 — AlphaGo
    c = phase(f, 8, 10)
    with f.group(alpha=c):
        title(f, "2016: AlphaGo beats Lee Sedol", 1, 130)
        left, top, size = 760 * s, 260 * s, 400 * s
        f.rect(left - 30 * s, top - 30 * s, size + 60 * s, size + 60 * s, 14 * s, fill="#d6a85a")
        step = size / 8
        for n in range(9):
            f.line(left + n * step, top, left + n * step, top + size, "#5b4321", 2 * s)
            f.line(left, top + n * step, left + size, top + n * step, "#5b4321", 2 * s)
        stones = [(2, 2), (6, 6), (6, 2), (2, 6), (4, 4), (3, 2), (5, 6), (4, 2), (6, 4), (3, 6), (2, 4), (5, 3),
                  (4, 6), (3, 4), (5, 5), (4, 3), (3, 5), (6, 5), (2, 3), (5, 2)]  # fmt: skip  # illustrative
        placed = round(f.lerp(0, len(stones), f.since(f.cue(8).start, f.cue(9).end - f.cue(8).start)))
        for n, (gx, gy) in enumerate(stones[:placed]):
            f.circle(left + gx * step, top + gy * step, 20 * s, fill="#111827" if n % 2 == 0 else "#f8fafc")
        f.text("“too intuitive for a computer”", f.cx, 800 * s, 38 * s, "muted", "italic", alpha=f.on(9))

    # 9–12 — chess did not end
    d = phase(f, 10, 14)
    with f.group(alpha=d):
        title(f, "Did machines end chess?", f.on(10), 170)
        f.text("No.", f.cx, 340 * s, 120 * s, "accent", alpha=f.since(within(f, 10, 0.7), 0.4))
        cards = [("Engines", "beat any world champion", "accent2", 11),
                 ("Chess", "more popular than ever", "accent3", 12),
                 ("The best players", "train with the engines", "accent", 13)]  # fmt: skip
        for n, (head, body, colour, line) in enumerate(cards):
            shown = f.on(line, 0.6)
            with f.group(alpha=shown, y=(1 - shown) * 20 * s):
                f.card((200 + n * 520) * s, 520 * s, 480 * s, 200 * s, head, body, colour, size=44 * s)

    # 13–15 — the lesson
    e = phase(f, 14)
    with f.group(alpha=e):
        f.text("better than us at something", f.cx, 230 * s, 36 * s, "muted", "semibold", alpha=f.on(15))
        f.person(800 * s, 520 * s, 230 * s, "accent2", f.on(14, 0.6))
        robot(f, 1120 * s, 530 * s, 210 * s, "accent", f.on(14, 0.6, delay=0.3))
        link = f.on(16, 0.8)
        f.path([(870 * s, 680 * s), (960 * s, 740 * s), (1050 * s, 680 * s)], "accent3", 6 * s, link, link,
               smooth=True)  # fmt: skip
        f.text("work with it", f.cx, 830 * s, 64 * s, "accent3", alpha=f.on(16, 0.6, delay=0.5))


# ------------------------------------------------------------------------------------------------ 8

SENTENCE = "The cat could not cross the road because it was too tired".split()


def attention_row(f: Frame, alpha: float, arcs: float):
    """All the words of the sentence at once, with the links from "it" (illustrative weights)."""
    s = f.u
    size = 44 * s
    gap = 26 * s
    widths = [f.measure(w, size, "semibold") for w in SENTENCE]
    total = sum(widths) + gap * (len(SENTENCE) - 1)
    x = f.cx - total / 2
    centres = []
    for word, width in zip(SENTENCE, widths):
        centres.append(x + width / 2)
        x += width + gap
    y = 700 * s
    it = SENTENCE.index("it")
    weights = {1: 1.0, 11: 0.55, 6: 0.3, 4: 0.15, 0: 0.1}
    for n, w in weights.items():
        a, b = centres[it], centres[n]
        height = 80 * s + abs(b - a) * 0.35
        pts = [(a, y - 40 * s), ((a + b) / 2, y - 40 * s - height), (b, y - 40 * s)]
        f.path(pts, "accent", (2 + 7 * w) * s, alpha * (0.35 + 0.65 * w), arcs, smooth=True)
    for word, cx in zip(SENTENCE, centres):
        colour = "accent" if word in ("it", "cat") else "text"
        f.text(word, cx, y, size, colour, "semibold", alpha=alpha)


def transformer(f: Frame):
    s = f.u
    # 0–1 — what AI could not do in 2016
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        title(f, "AI in 2016", f.on(0), 170)
        rows = [("Recognize faces", True), ("Win at Go", True), ("Hold a conversation", False)]
        duration = f.cue(1).end - f.cue(1).start
        for n, (what, ok) in enumerate(rows):
            shown = f.on(1, 0.5, delay=[0.0, 0.3, 0.62][n] * duration)
            y = (330 + 130 * n) * s
            with f.group(alpha=shown):
                f.rect(620 * s, y, 680 * s, 96 * s, 18 * s, fill="surface", stroke=GREEN if ok else RED, width=3 * s)
                f.text(what, 660 * s, y + 48 * s, 40 * s, "text", "semibold", "left")
                if ok:
                    check(f, 1230 * s, y + 48 * s, 50 * s, progress=f.on(1, 0.4, delay=[0.0, 0.3, 0.62][n] * duration))
                else:
                    cross(f, 1230 * s, y + 48 * s, 50 * s)

    # 2–4 — through a keyhole
    b = phase(f, 2, 5)
    with f.group(alpha=b):
        title(f, "One word at a time", 1, 120)
        keyhole(f, f.cx, 450 * s, 470 * s, fill="#e9e5ff")
        span = max(0.1, f.cue(4).end - f.cue(2).start)
        count = min(len(SENTENCE), 1 + int(len(SENTENCE) * clamp((f.t - f.cue(2).start) / span)))
        f.text(SENTENCE[count - 1], f.cx, 395 * s, 64 * s, INK)
        size = 36 * s
        gap = 22 * s
        widths = [f.measure(w, size, "semibold") for w in SENTENCE]
        x = f.cx - (sum(widths) + gap * (len(SENTENCE) - 1)) / 2
        f.text("what it still remembers", x, 790 * s, 24 * s, "muted", "regular", "left")
        for n, (word, width) in enumerate(zip(SENTENCE, widths)):
            if n < count:
                age = count - 1 - n
                f.text(word, x, 850 * s, size, "text", "semibold", "left", max(0.06, 1 - 0.2 * age))
            x += width + gap

    # 5–7 — the paper
    c = phase(f, 5, 8)
    with f.group(alpha=c):
        card = f.on(5, 0.7, easing=pop)
        with f.group(alpha=card, x=f.cx, y=430 * s, scale=0.9 + 0.1 * card):
            f.rect(-240 * s, -230 * s, 480 * s, 440 * s, 14 * s, fill=PAPER)
            f.text("June 2017", 0, -180 * s, 28 * s, "accent", "semibold")
            f.text("Attention Is\nAll You Need", 0, -85 * s, 56 * s, INK, "bold")
            for n in range(8):
                shown = f.on(5, 0.3, delay=0.6 + 0.12 * n, easing=pop)
                f.person((-147 + 42 * n) * s, 25 * s, 34 * s * max(shown, 0.01), "accent", shown)
            for n in range(4):
                f.rect(-190 * s, (80 + 30 * n) * s, (380 if n < 3 else 240) * s, 10 * s, 5 * s, fill="#cbd5e1")
        f.label("The Transformer", f.cx, 760 * s, 48 * s, "accent", alpha=f.on(7, 0.6, easing=pop))

    # 8–9 — all the words at once
    d = phase(f, 8, 10)
    with f.group(alpha=d):
        title(f, "All the words at once", 1, 160)
        attention_row(f, f.on(8, 0.6), f.on(9, 1.4))

    # 10–11 — faster training
    e = phase(f, 10, 12)
    with f.group(alpha=e):
        title(f, "Faster training", 1, 170)
        f.text("one by one", 560 * s, 420 * s, 36 * s, "accent4", "semibold", "right")
        f.text("all at once", 560 * s, 600 * s, 36 * s, "accent", "semibold", "right")
        filled = int((f.t - f.cue(10).start) / 0.9) if f.t >= f.cue(10).start else 0
        together = f.on(11, 0.6)
        for n in range(8):
            x = (620 + n * 130) * s
            f.rect(x, 370 * s, 100 * s, 100 * s, 14 * s, fill="accent4" if n < filled else "surface", stroke="border",
                   width=2 * s)  # fmt: skip
            f.rect(x, 550 * s, 100 * s, 100 * s, 14 * s, fill="surface", stroke="border", width=2 * s)
            f.rect(x, 550 * s, 100 * s, 100 * s, 14 * s, fill="accent", alpha=together)
        f.text("more text, in less time", f.cx, 800 * s, 40 * s, "text", "semibold", alpha=f.on(11, 0.6, delay=1.0))

    # 12 — the keyhole thrown away
    g = phase(f, 12)
    with f.group(alpha=g):
        attention_row(f, 1, 1)
        gone = f.on(12, 1.6, easing=ease_out)
        with f.group(alpha=1 - gone, x=f.cx, y=450 * s, scale=1 + 2.5 * gone):
            keyhole(f, 0, 0, 300 * s, stroke="#e9e5ff", width=6 * s)


# ------------------------------------------------------------------------------------------------ 9


def acceleration(f: Frame):
    s = f.u
    # 0 — the pace
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        for n in range(34):
            seed = math.sin(n * 78.233) * 43758.5453
            r = seed - math.floor(seed)
            y = (120 + r * 840) * s
            length = (180 + 320 * ((n * 13) % 7) / 7) * s
            x = (r * 2600 - f.t * 2200) % (2600 * s) - 400 * s
            f.line(x, y, x + length, y, "accent", 3 * s, 0.35)
        shown = f.on(0, 0.4)
        f.text("2017", f.cx - 70 * s, f.cy, 150 * s, "text", alpha=shown)
        f.arrow(f.cx + 130 * s, f.cy, f.cx + 290 * s, f.cy, "text", 14 * s, shown, head=50 * s)

    # 1–3 — parameters
    b = phase(f, 1, 4)
    with f.group(alpha=b):
        f.text("circle area = number of parameters", f.cx, 120 * s, 30 * s, "muted", "semibold", alpha=f.on(2))
        f.label("GPT", 330 * s, 540 * s, 40 * s, "accent2", alpha=f.on(1))
        f.text("2018", 330 * s, 620 * s, 30 * s, "muted", "semibold", alpha=f.on(1))
        r2 = 30 * s
        g2 = f.on(2, 0.6, easing=pop)
        f.circle(640 * s, 540 * s, r2 * g2, fill="accent2")
        f.text("GPT-2", 640 * s, 620 * s, 36 * s, "text", alpha=g2)
        f.text("2019 · 1.5 billion", 640 * s, 670 * s, 28 * s, "muted", "semibold", alpha=g2)
        g3 = f.on(3, 1.4, easing=ease_out)
        r3 = r2 * math.sqrt(175 / 1.5)
        f.circle(1300 * s, 540 * s, r3 * g3, fill="accent", alpha=0.85)
        f.text("GPT-3", 1300 * s, 510 * s, 64 * s, "text", alpha=f.on(3, 0.5, delay=0.9))
        f.text("2020 · 175 billion", 1300 * s, 580 * s, 34 * s, "text", "semibold", alpha=f.on(3, 0.5, delay=0.9))

    # 4–5 — ChatGPT
    c = phase(f, 4, 6)
    with f.group(alpha=c):
        f.text("November 30, 2022", f.cx, 150 * s, 40 * s, "muted", "semibold", alpha=f.on(4))
        f.text("ChatGPT", f.cx, 290 * s, 120 * s, "accent3", alpha=f.on(4, 0.6, delay=0.5))
        grow = f.on(5, 1.8, easing=ease_out)
        left, right, base, top = 560 * s, 1360 * s, 840 * s, 470 * s
        f.line(left, base, right, base, "border", 3 * s, f.on(5))
        f.text("launch", left, base + 36 * s, 26 * s, "muted", "regular", alpha=f.on(5))
        f.text("2 months", right, base + 36 * s, 26 * s, "muted", "regular", alpha=f.on(5))
        pts = [(f.lerp(left, right, k / 40), base - (base - top) * (k / 40) ** 2.4) for k in range(41)]
        f.path(pts, "accent3", 6 * s, progress=grow)  # illustrative shape
        f.text(
            "~100 million users",
            right,
            top - 44 * s,
            36 * s,
            "accent3",
            "semibold",
            alpha=f.since(f.cue(5).start + 1.6),
        )

    # 6 — Llama
    d = phase(f, 6, 7)
    with f.group(alpha=d):
        f.text("2023", f.cx, 230 * s, 72 * s, "accent3", alpha=f.on(6))
        shown = f.on(6, 0.6, delay=0.4)
        with f.group(alpha=shown, y=(1 - shown) * 20 * s):
            f.rect(740 * s, 330 * s, 440 * s, 280 * s, 18 * s, fill="surface", stroke="accent3", width=4 * s)
            f.text("Llama", f.cx, 470 * s, 64 * s, "accent3")
            f.path([(700 * s, 625 * s), (1220 * s, 625 * s), (1260 * s, 665 * s), (660 * s, 665 * s)], "border",
                   2 * s, close=True, fill="border")  # fmt: skip
        f.text("open models on a laptop", f.cx, 750 * s, 38 * s, "text", "semibold", alpha=f.on(6, 0.6, delay=1.0))

    # 7–8 — DeepSeek, Nvidia
    e = phase(f, 7, 9)
    with f.group(alpha=e):
        f.text("2025", f.cx, 200 * s, 72 * s, "accent5", alpha=f.on(7))
        f.label("DeepSeek R1", f.cx, 340 * s, 52 * s, "accent5", alpha=f.on(7, 0.6, delay=0.6))
        f.text("Nvidia, in one day", f.cx, 520 * s, 40 * s, "muted", "semibold", alpha=f.on(8))
        value = round(f.lerp(0, 593, f.on(8, 1.6, delay=0.3, easing=ease_out)))
        f.text(f"−${value} billion", f.cx, 650 * s, 110 * s, RED, alpha=f.on(8, 0.4, delay=0.3))
        f.text("of market value", f.cx, 760 * s, 34 * s, "muted", "semibold", alpha=f.on(8, 0.4, delay=0.3))

    # 9–10 — the names change, the foundation stays
    g = phase(f, 9, 11)
    with f.group(alpha=g):
        f.text("the names keep changing", f.cx, 200 * s, 40 * s, "muted", "semibold", alpha=f.on(9))
        names = ["GPT", "GPT-2", "GPT-3", "ChatGPT", "Llama", "DeepSeek R1"]
        name = names[int(max(0, f.t - f.cue(9).start) * 2.2) % len(names)]
        f.label(name, f.cx, 420 * s, 60 * s, "accent2", alpha=f.on(9))
        base = f.on(10, 0.7, easing=pop)
        f.rect(f.cx - 360 * s, 600 * s, 720 * s, 110 * s, 20 * s, fill="accent", alpha=base)
        f.text("Transformer, 2017", f.cx, 655 * s, 52 * s, "#ffffff", alpha=base)
        f.line(f.cx, 470 * s, f.cx, 596 * s, "accent", 4 * s, base, base)

    # 11–12 — seventy-two years
    h = phase(f, 11)
    with f.group(alpha=h):
        left, right, y = 260 * s, 1660 * s, 640 * s
        axis(f, left, right, y, f.on(11))
        born_x, met_x = year_x(1950, left, right), year_x(2022, left, right)
        f.glow(born_x, y, 60 * s, "accent", 0.8 * f.on(11))
        f.circle(born_x, y, 16 * s, fill="accent", alpha=f.on(11))
        f.text("AI is born", born_x + 10 * s, y - 70 * s, 40 * s, "accent", alpha=f.on(11, 0.6, delay=0.4))
        met = f.on(12, 0.6)
        f.glow(met_x, y, 60 * s, GREEN, 0.8 * met)
        f.circle(met_x, y, 16 * s, fill=GREEN, alpha=met)
        f.text("most of us meet it", met_x - 40 * s, y - 70 * s, 40 * s, GREEN, alpha=met)
        span = f.on(12, 1.0, delay=0.6)
        f.line(born_x, 400 * s, f.lerp(born_x, met_x, span), 400 * s, "muted", 3 * s)
        f.text("72 years", f.cx, 320 * s, 80 * s, "text", alpha=f.on(12, 0.6, delay=1.2))


# ------------------------------------------------------------------------------------------------ 10


def vehicle(f: Frame, kind: str, cx, cy, size, colour, alpha=1.0):
    s = size
    if kind == "scooter":
        f.path([(cx - s * 0.35, cy + s * 0.3), (cx + s * 0.25, cy + s * 0.3), (cx + s * 0.32, cy - s * 0.4),
                (cx + s * 0.2, cy - s * 0.42)], colour, s * 0.06, alpha)  # fmt: skip
        for x in (cx - s * 0.35, cx + s * 0.27):
            f.circle(x, cy + s * 0.34, s * 0.09, fill="#0c1016", stroke="text", width=s * 0.03, alpha=alpha)
    elif kind == "car":
        f.rect(cx - s * 0.45, cy - s * 0.05, s * 0.9, s * 0.28, s * 0.08, fill=colour, alpha=alpha)
        f.rect(cx - s * 0.26, cy - s * 0.26, s * 0.52, s * 0.25, s * 0.08, fill=colour, alpha=alpha)
        for x in (cx - s * 0.25, cx + s * 0.25):
            f.circle(x, cy + s * 0.25, s * 0.1, fill="#0c1016", stroke="text", width=s * 0.03, alpha=alpha)
    elif kind == "train":
        f.rect(cx - s * 0.6, cy - s * 0.25, s * 1.2, s * 0.45, s * 0.1, fill=colour, alpha=alpha)
        for n in range(4):
            f.rect(
                cx - s * 0.5 + n * s * 0.27, cy - s * 0.17, s * 0.18, s * 0.14, s * 0.03, fill="#0c1016", alpha=alpha
            )
        f.line(cx - s * 0.7, cy + s * 0.28, cx + s * 0.7, cy + s * 0.28, "muted", s * 0.03, alpha)
    elif kind == "plane":
        f.path([(cx - s * 0.5, cy), (cx + s * 0.5, cy - s * 0.05)], colour, s * 0.12, alpha)
        f.path([(cx - s * 0.05, cy - s * 0.02), (cx - s * 0.25, cy - s * 0.38), (cx - s * 0.1, cy - s * 0.38),
                (cx + s * 0.15, cy - s * 0.03)], colour, 2, alpha, close=True, fill=colour)  # fmt: skip
        f.path([(cx - s * 0.05, cy + s * 0.0), (cx - s * 0.25, cy + s * 0.32), (cx - s * 0.1, cy + s * 0.32),
                (cx + s * 0.15, cy - s * 0.02)], colour, 2, alpha, close=True, fill=colour)  # fmt: skip


CIRCLES = [
    ("Artificial intelligence", "accent2", 380, "does what we link to human intelligence", "e.g. navigation app", 5, 7),
    ("Machine learning", "accent3", 295, "learns from examples, not written rules", "e.g. spam filter", 9, 10),
    ("Deep learning", "accent4", 212, "neural networks with many layers", "e.g. face recognition", 11, 12),
    ("Generative AI", "accent", 128, "creates text, images, audio, code", "e.g. ChatGPT", 13, 14),
]


def circles(f: Frame):
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        f.text("What do we mean by", f.cx, 420 * s, 60 * s, "muted", "semibold", alpha=f.on(0))
        f.text("AI?", f.cx, 590 * s, 180 * s, "accent", alpha=f.on(0, 0.6, delay=0.5))

    b = phase(f, 1, 4)
    with f.group(alpha=b):
        title(f, "“Vehicle”", f.on(1), 170, size=76)
        f.text("= electric scooters?", f.cx, 250 * s, 40 * s, "accent", "semibold", alpha=f.on(2))
        out = f.on(3, 1.0)
        size = f.lerp(420, 220, out) * s
        vehicle(f, "scooter", f.lerp(f.cx, 960 * s, out), f.lerp(560, 600, out) * s, size, "accent", f.on(2))
        others = [("car", 460, 620, "accent2"), ("train", 1450, 620, "accent3"), ("plane", 1350, 380, "accent4"),
                  ("car", 600, 400, "accent5")]  # fmt: skip
        for n, (kind, x, y, colour) in enumerate(others):
            shown = f.on(3, 0.5, delay=0.3 + 0.25 * n, easing=pop)
            vehicle(f, kind, x * s, y * s, 240 * s * max(shown, 0.01), colour, shown)
        f.text("a small part of transport", f.cx, 860 * s, 36 * s, "text", "semibold", alpha=f.on(3, 0.6, delay=1.6))

    c = phase(f, 4)
    with f.group(alpha=c):
        cx, bottom = 520 * s, 960 * s
        for n, (name, colour, r, definition, example, line, example_line) in enumerate(CIRCLES):
            outline = f.on(4, 0.6, delay=0.3 * n)
            lit = f.on(line, 0.6)
            cy = bottom - r * s
            f.circle(cx, cy, r * s, fill=colour, alpha=0.06 + 0.12 * lit)
            f.circle(cx, cy, r * s, stroke=colour, width=4 * s, alpha=outline * (0.45 + 0.55 * lit))
            f.text(name, cx, bottom - 2 * r * s + 34 * s, 26 * s, colour, "semibold", alpha=max(0.35 * outline, lit))
            y = (230 + 175 * n) * s
            f.rect(1040 * s, y - 30 * s, 6 * s, 130 * s, 3 * s, fill=colour, alpha=lit)
            f.text(name, 1070 * s, y, 44 * s, "text", "bold", "left", lit)
            definition_at = line + 1 if name == "Generative AI" else line
            f.text(definition, 1070 * s, y + 46 * s, 28 * s, "muted", "regular", "left", f.on(definition_at, 0.5))
            f.text(example, 1070 * s, y + 86 * s, 28 * s, colour, "semibold", "left",
                   f.on(example_line, 0.5, delay=0.6 if name == "Generative AI" else 0))  # fmt: skip
        gen = CIRCLES[-1]
        pulse = f.during(f.cue(15).start, f.cue(16).start + 0.3)
        f.glow(cx, bottom - gen[2] * s, gen[2] * s * 1.4, gen[1], 0.5 * pulse)
        quiet = f.on(16, 0.6)
        ai = CIRCLES[0]
        f.circle(cx, bottom - ai[2] * s, ai[2] * s, stroke=ai[1], width=10 * s, alpha=0.8 * quiet)
        f.text("most AI isn't generative", cx, 135 * s, 34 * s, "accent2", "semibold", alpha=quiet)


# ------------------------------------------------------------------------------------------------ 11


def dashed_card(f: Frame, x, y, w, h, head, body, colour, alpha=1.0):
    s = f.u
    f.rect(x, y, w, h, 18 * s, fill="surface", alpha=alpha * 0.6)
    f.rect(x, y, w, h, 18 * s, stroke=colour, width=3 * s, alpha=alpha, dash=(14 * s, 10 * s))
    f.text(head, x + w / 2, y + h * 0.38, 40 * s, "text", "bold", alpha=alpha)
    f.text(body, x + w / 2, y + h * 0.7, 26 * s, "muted", "regular", alpha=alpha)


def hype_check(f: Frame):
    s = f.u
    a = phase(f, 0, 10)
    with f.group(alpha=a):
        narrow = f.on(0, 0.6)
        f.rect(300 * s, 640 * s, 400 * s, 140 * s, 18 * s, fill="surface", stroke="accent2", width=4 * s, alpha=narrow)
        f.text("Narrow AI", 500 * s, 692 * s, 44 * s, "text", alpha=narrow)
        f.text("one kind of task", 500 * s, 742 * s, 26 * s, "muted", "regular", alpha=narrow)
        dashed_card(f, 780 * s, 460 * s, 400 * s, 140 * s, "General AI", "any intellectual task", "accent4", f.on(1))
        dashed_card(f, 1260 * s, 280 * s, 400 * s, 140 * s, "Super AI", "better than us at everything", "accent6",
                    f.on(3))  # fmt: skip
        gone = f.on(4, 0.5)
        f.text("exists today", 500 * s, 820 * s, 30 * s, GREEN, "semibold", alpha=gone)
        f.text("does not exist", 980 * s, 640 * s, 30 * s, RED, "semibold", alpha=gone)
        f.text("does not exist", 1460 * s, 460 * s, 30 * s, RED, "semibold", alpha=gone)
        chat = f.on(5, 0.6, easing=pop)
        robot(f, 500 * s, 560 * s, 90 * s, "accent", chat)
        f.text("ChatGPT", 500 * s, 480 * s, 34 * s, "accent", alpha=chat)
        f.text("unusually broad", 500 * s, 435 * s, 26 * s, "muted", "semibold", alpha=f.on(6))
        tasks = ["write an email", "summarize a contract", "explain code"]
        span = f.cue(7).end - f.cue(7).start
        for n, task in enumerate(tasks):
            shown = f.on(7, 0.4, delay=span * (0.2 + 0.28 * n))
            y = (170 + 64 * n) * s
            check(f, 170 * s, y, 34 * s, alpha=shown, progress=shown)
            f.text(task, 210 * s, y, 34 * s, "text", "semibold", "left", shown)
        for n, (text, line) in enumerate([("makes serious mistakes", 8), ("doesn't understand the world as we do", 9)]):
            shown = f.on(line, 0.5)
            y = (860 + 62 * n) * s
            cross(f, 1100 * s, y, 34 * s, alpha=shown)
            f.text(text, 1140 * s, y, 32 * s, "text", "semibold", "left", shown)

    b = phase(f, 10)
    with f.group(alpha=b):
        paper = f.on(10, 0.7, easing=pop)
        with f.group(alpha=paper, x=f.cx, y=300 * s, rotate=-2):
            f.rect(-420 * s, -100 * s, 840 * s, 200 * s, 10 * s, fill=PAPER)
            f.text("BREAKING NEWS", 0, -50 * s, 24 * s, RED, "bold")
            f.text("AI is about to become general", 0, 15 * s, 54 * s, INK, "bold")
            f.line(-340 * s, 70 * s, 340 * s, 70 * s, "#cbd5e1", 4 * s)
        f.text("Which one does it mean?", f.cx, 540 * s, 44 * s, "text", alpha=f.on(10, 0.5, delay=1.4))
        f.label("How it works", 690 * s, 680 * s, 40 * s, "accent2", alpha=f.on(11, 0.5))
        f.text("or", f.cx, 680 * s, 32 * s, "muted", "regular", alpha=f.on(11, 0.5, delay=0.4))
        f.label("How much it can do", 1260 * s, 680 * s, 40 * s, "accent4", alpha=f.on(11, 0.5, delay=0.8))
        f.text("Not a toy.", 700 * s, 870 * s, 56 * s, "accent", alpha=f.on(12, 0.5))
        f.text("Not a person.", 1220 * s, 870 * s, 56 * s, "accent6", alpha=f.on(13, 0.5))


# ------------------------------------------------------------------------------------------------ 12

APARTMENTS = [(1, 880), (2, 800), (5, 690), (10, 540), (15, 350), (20, 210)]  # the next episode's table


def recap_icon(f: Frame, n: int, cx, cy, colour):
    s = f.u
    if n == 0:
        f.line(cx - 90 * s, cy, cx + 90 * s, cy, colour, 4 * s)
        for k in range(5):
            f.circle(cx - 90 * s + k * 45 * s, cy, (10 if k == 0 else 6) * s, fill=colour)
    elif n == 1:
        for k in range(3):
            a = k * math.pi / 3
            f.line(cx - math.cos(a) * 60 * s, cy - math.sin(a) * 60 * s, cx + math.cos(a) * 60 * s,
                   cy + math.sin(a) * 60 * s, colour, 5 * s)  # fmt: skip
    elif n == 2:
        keyhole(f, cx, cy, 120 * s, stroke=colour, width=5 * s)
    else:
        for r in (70, 52, 34, 18):
            f.circle(cx, cy + (70 - r) * s, r * s, stroke=colour, width=4 * s)


def recap(f: Frame):
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        title(f, "What AI really is", 1, 180, size=64)
        cards = [("~70 years old", "accent2"), ("2 winters", "#e2e8f0"), ("2017: the Transformer", "accent"),
                 ("the smallest circle", "accent4")]  # fmt: skip
        for n, (text, colour) in enumerate(cards):
            shown = f.on(n, 0.6, delay=0.5 if n == 0 else 0)
            x = (230 + n * 375) * s
            with f.group(alpha=shown, y=(1 - shown) * 24 * s):
                f.rect(x, 330 * s, 335 * s, 360 * s, 22 * s, fill="surface", stroke=colour, width=3 * s)
                recap_icon(f, n, x + 167 * s, 470 * s, colour)
                f.text(text, x + 167 * s, 620 * s, 34 * s, "text", "semibold", max_width=300 * s)

    b = phase(f, 4, 7)
    with f.group(alpha=b):
        f.text("How does a machine learn from examples?", f.cx, 140 * s, 52 * s, "text", alpha=f.on(4))
        left, right, base, top = 560 * s, 1460 * s, 860 * s, 280 * s

        def at(km, price):
            return left + (right - left) * km / 22, base - (base - top) * price / 1000

        axes = f.on(5, 0.6)
        f.line(left, base, right, base, "muted", 3 * s, axes)
        f.line(left, base, left, top, "muted", 3 * s, axes)
        f.text("km from the center", right, base + 40 * s, 26 * s, "muted", "regular", "right", axes)
        f.text("price, thousands of euros", left, top - 30 * s, 26 * s, "muted", "regular", "left", axes)
        for n, (km, price) in enumerate(APARTMENTS):
            shown = f.on(5, 0.4, delay=0.25 * n, easing=pop)
            f.circle(*at(km, price), 14 * s * shown, fill="accent3")
        xs, ys = [k for k, _ in APARTMENTS], [p for _, p in APARTMENTS]
        mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
        slope = sum((x - mean_x) * (y - mean_y) for x, y in APARTMENTS) / sum((x - mean_x) ** 2 for x in xs)
        start = mean_y - slope * mean_x
        line = f.since(within(f, 6, 0.7), 1.4)
        f.line(*at(0, start), *at(22, start + slope * 22), "accent", 6 * s, progress=line)

    c = phase(f, 7)
    with f.group(alpha=c):
        f.text("Read the full article", f.cx, 430 * s, 44 * s, "muted", "semibold", alpha=f.on(7))
        f.text("code4projects.org", f.cx, 540 * s, 110 * s, "text", alpha=f.on(7, 0.6, delay=0.2))
        f.text("Next: How Machines Learn", f.cx, 670 * s, 48 * s, "accent", alpha=f.on(7, 0.6, delay=0.6))


# ------------------------------------------------------------------------------------------------ the short (9:16)
# Everything between 8% and 60% of the height: the captions sit below, the apps' buttons cover the bottom fifth.


def short_age(f: Frame):
    s = f.u
    f.text("How old is AI?", f.cx, 300 * s, 92 * s, alpha=f.on(0, 0.4))
    switch = f.cue(2).start
    if f.t < f.cue(1).start:
        year = 2016.0
    elif f.t < switch:
        year = 2016 + 6 * math.sin((f.t - f.cue(1).start) * 2.2)
    else:
        start = 2016 + 6 * math.sin((switch - f.cue(1).start) * 2.2)
        year = f.lerp(start, 1950, f.on(2, 1.8))
    rolled = f.on(2, 1.8) >= 1
    f.text(str(round(year)), f.cx, 640 * s, 300 * s, "accent" if rolled else "text", alpha=f.on(0, 0.4))
    left, right, y = 120 * s, 960 * s, 930 * s
    f.line(left, y, right, y, "border", 5 * s)
    for decade in range(1950, 2021, 10):
        x = year_x(decade, left, right)
        f.circle(x, y, 7 * s, fill="muted")
        if decade in (1950, 1980, 2010):
            f.text(str(decade), x, y + 50 * s, 34 * s, "muted", "semibold")
    band = f.on(1, 0.5)
    x0, x1 = year_x(2010, left, right), year_x(2022, left, right)
    f.rect(x0, y - 30 * s, x1 - x0, 60 * s, 30 * s, fill="accent2", alpha=0.25 * band)
    f.text("most guesses", (x0 + x1) / 2, y - 70 * s, 36 * s, "accent2", "semibold", alpha=band * (0 if rolled else 1))
    x = year_x(year, left, right)
    f.glow(x, y, 60 * s, "accent", 0.7)
    f.circle(x, y, 16 * s, fill="accent")
    if rolled:
        f.text("half a century earlier", f.cx, 1060 * s, 48 * s, "accent", "semibold", alpha=f.since(switch + 1.2, 0.5))


def short_question(f: Frame):
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        f.text("1950", f.cx, 250 * s, 64 * s, "muted", "semibold", alpha=f.on(0, 0.4))
        f.text("Alan Turing", f.cx, 330 * s, 40 * s, "accent2", "semibold", alpha=f.on(0, 0.4, delay=0.3))
        robot(f, f.cx, 640 * s, 320 * s, "accent", f.on(0, 0.6, delay=0.4, easing=pop))
        typed(f, "Can machines think?", f.cx, 960 * s, 76 * s, f.on(0, 1.4, delay=0.8))
    b = phase(f, 1)
    with f.group(alpha=b):
        f.text("1956", f.cx, 300 * s, 64 * s, "muted", "semibold", alpha=f.on(1, 0.4))
        f.text("Dartmouth College", f.cx, 380 * s, 40 * s, "accent2", "semibold", alpha=f.on(1, 0.4, delay=0.3))
        named = f.on(1, 0.7, delay=1.2, easing=pop)
        f.glow(f.cx, 680 * s, 320 * s, "accent", 0.3 * named)
        f.text("artificial\nintelligence", f.cx, 680 * s, 112 * s, "accent", alpha=named)


def short_neuron(f: Frame):
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "1958: one neuron", 1, 220, size=64)
        node = (600 * s, 420 * s)
        for n in range(3):
            y = (340 + 80 * n) * s
            shown = f.on(0, 0.5, delay=0.2 * n)
            f.line(330 * s, y, node[0] - 50 * s, node[1], "muted", 3 * s, shown, f.on(0, 0.6, delay=0.2 * n))
            f.circle(310 * s, y, 22 * s, stroke="accent2", width=4 * s, alpha=shown)
        f.circle(*node, 50 * s, fill="accent3", alpha=f.on(0, 0.5, delay=0.6, easing=pop))
        f.arrow(node[0] + 60 * s, node[1], 800 * s, node[1], "accent3", 5 * s, f.on(0), f.on(0, 0.6, delay=0.9))
        f.text("learns from examples", f.cx, 540 * s, 38 * s, "accent3", "semibold", alpha=f.on(0, 0.5, delay=1.4))
        box = (240 * s, 620 * s, 600 * s, 440 * s)
        plot = f.on(1, 0.5)
        f.line(box[0], box[1] + box[3], box[0] + box[2], box[1] + box[3], "muted", 3 * s, plot)
        f.line(box[0], box[1], box[0], box[1] + box[3], "muted", 3 * s, plot)

        def at(px, py):
            return box[0] + (0.1 + 0.8 * px) * box[2], box[1] + (0.9 - 0.8 * py) * box[3]

        groups = plot * (1 - f.on(2, 0.5))
        dots = [(0.10, 0.15), (0.25, 0.30), (0.15, 0.45), (0.35, 0.10), (0.65, 0.85), (0.80, 0.60), (0.90, 0.90),
                (0.60, 0.65)]  # fmt: skip  # illustrative
        for n, (px, py) in enumerate(dots):
            f.circle(*at(px, py), 16 * s, fill="accent2" if n < 4 else "accent4", alpha=groups)
        drawn = f.on(1, 0.8, delay=0.6)
        f.line(*at(0.05, 0.95), *at(0.95, 0.05), "accent3", 5 * s, groups, drawn)
        check(f, box[0] + box[2] - 40 * s, box[1] + 40 * s, 50 * s, alpha=groups, progress=f.on(1, 0.4, delay=1.4))
        xor = f.on(2, 0.5)
        for px, py in [(0, 0), (1, 1), (1, 0), (0, 1)]:
            f.circle(*at(0.1 + 0.8 * px, 0.1 + 0.8 * py), 22 * s, fill="accent4" if px != py else "muted", alpha=xor)
        angle = 0.9 * math.sin(f.t * 1.4)
        mx, my = box[0] + box[2] / 2, box[1] + box[3] / 2
        dx, dy = math.cos(angle + 1.1) * 220 * s, math.sin(angle + 1.1) * 220 * s
        f.line(mx - dx, my - dy, mx + dx, my + dy, "accent3", 5 * s, xor)
        cross(f, box[0] + box[2] - 40 * s, box[1] + 40 * s, 50 * s, alpha=f.on(2, 0.4, delay=1.2))
        f.text("no straight line splits them", f.cx, 1110 * s, 36 * s, RED, "semibold", alpha=f.on(2, 0.5, delay=1.2))
    b = phase(f, 3)
    with f.group(alpha=b):
        snow(f, 80 * s, 1000 * s, 160 * s, 1140 * s, f.on(3, 0.8), 60)
        f.text("1970s", f.cx, 520 * s, 56 * s, "muted", "semibold", alpha=f.on(3, 0.5))
        f.text("the first\nAI winter", f.cx, 700 * s, 104 * s, "#e2e8f0", alpha=f.on(3, 0.6, delay=0.3))


def short_layers(f: Frame):
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        title(f, "1986: backpropagation" if f.t >= f.cue(1).start else "Neurons in layers", 1, 220, size=64)
        nodes = network_nodes(f, [3, 4, 4, 1], [200 * s, 420 * s, 660 * s, 880 * s], cy=560, gap=130)
        for n, layer in enumerate(nodes):
            shown = f.on(0, 0.5, delay=0.35 * n)
            draw_network(f, [layer], shown, colour="accent6")
            if n:
                for a_ in nodes[n - 1]:
                    for b_ in layer:
                        f.line(*a_, *b_, "muted", 2 * s, 0.35 * shown)
        blame = f.on(1, 0.5)
        ox, oy = nodes[-1][0]
        f.circle(ox, oy, 26 * s, fill=RED, alpha=blame)
        f.text("error", ox, oy - 60 * s, 34 * s, RED, "semibold", alpha=blame)
        if f.t >= f.cue(1).start + 0.6:
            p = ((f.t - f.cue(1).start - 0.6) / 1.8) % 1
            k = p * 3
            idx = 3 - min(int(k), 2)
            q = k - (3 - idx)
            for a_ in nodes[idx]:
                for b_ in nodes[idx - 1]:
                    f.line(*a_, f.lerp(a_[0], b_[0], q), f.lerp(a_[1], b_[1], q), RED, 3 * s, 0.7)
        back = f.on(1, 1.2, delay=0.6)
        f.arrow(880 * s, 900 * s, 200 * s, 900 * s, RED, 5 * s, back, back, head=22 * s)
        f.text(
            "from the last layer to the first", f.cx, 970 * s, 36 * s, RED, "semibold", alpha=f.on(1, 0.5, delay=1.2)
        )
    b = phase(f, 2)
    with f.group(alpha=b):
        title(f, "Too little of both", f.on(2), 220, size=64)
        for n, (name, colour) in enumerate([("data", "accent3"), ("computing power", "accent2")]):
            shown = f.on(2, 0.5, delay=0.6 * n)
            y = (340 + 180 * n) * s
            f.text(name, 120 * s, y, 44 * s, colour, "semibold", "left", shown)
            f.rect(120 * s, y + 40 * s, 840 * s, 50 * s, 25 * s, fill="surface", stroke="border", width=2 * s,
                   alpha=shown)  # fmt: skip
            f.rect(120 * s, y + 40 * s, 840 * s * 0.1 * shown, 50 * s, 25 * s, fill=RED, alpha=shown)
            f.text("far from enough", 960 * s, y, 32 * s, RED, "semibold", "right", shown)
        cold = f.on(3, 0.8)
        snow(f, 80 * s, 1000 * s, 160 * s, 1140 * s, cold, 60)
        f.text("late 1980s", f.cx, 800 * s, 48 * s, "muted", "semibold", alpha=cold)
        f.text("a second AI winter", f.cx, 900 * s, 80 * s, "#e2e8f0", alpha=f.on(3, 0.6, delay=0.3))


def short_chess(f: Frame):
    s = f.u
    title(f, "1997: Deep Blue", f.on(0, 0.4), 200, size=64)
    f.text("beats Garry Kasparov", f.cx, 270 * s, 40 * s, "muted", "semibold", alpha=f.on(0, 0.4, delay=0.4))
    board = f.on(0, 0.6, delay=0.3)
    left, top, cell = 280 * s, 330 * s, 65 * s
    with f.group(alpha=board):
        for row in range(8):
            for col in range(8):
                light = (row + col) % 2 == 0
                f.rect(left + col * cell, top + row * cell, cell, cell, 0, fill="#ddd6fe" if light else "#7c6bc4")
        for col, row, char, white in BOARD:
            glyph(f, char, left + (col + 0.5) * cell, top + (row + 0.5) * cell, 54 * s, "#ffffff" if white else INK)
    count = round(f.lerp(0, 200_000_000, f.on(1, 1.6, delay=1.0, easing=ease_out)))
    shown = f.on(1, 0.5, delay=1.0)
    f.text(f"{count:,}", f.cx, 925 * s, 76 * s, "accent", alpha=shown)
    f.text("positions per second", f.cx, 985 * s, 32 * s, "muted", "semibold", alpha=shown)
    f.label("search + grandmasters' rules", f.cx, 1050 * s, 36 * s, "accent4", alpha=f.on(1, 0.5, delay=2.6))
    never = f.on(1, 0.5)
    cross(f, 380 * s, 1115 * s, 36 * s, alpha=never)
    f.text("it does not learn", 420 * s, 1115 * s, 34 * s, "text", "semibold", "left", never)


def short_wake(f: Frame):
    s = f.u
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        title(f, "2012: the networks wake up", f.on(0), 210, size=60)
        for n, kind in enumerate(["cat", "car", "tree", "house", "sun", "fish"]):
            x = (180 + (n % 3) * 250) * s
            y = (300 + (n // 3) * 290) * s
            shown = f.on(0, 0.5, delay=0.12 * n)
            with f.group(alpha=shown):
                f.rect(x, y, 220 * s, 220 * s, 22 * s, fill="surface", stroke="border", width=2 * s)
                tile_icon(f, kind, x + 110 * s, y + 110 * s, 200 * s)
            f.text(
                kind, x + 110 * s, y + 250 * s, 32 * s, "accent3", "semibold", alpha=f.on(0, 0.4, delay=1.0 + 0.2 * n)
            )
        f.label("millions of images", 330 * s, 1000 * s, 36 * s, "accent3", alpha=f.on(0, 0.5, delay=2.0))
        f.label("graphics cards", 780 * s, 1000 * s, 36 * s, "accent2", alpha=f.on(0, 0.5, delay=2.8))
    b = phase(f, 1)
    with f.group(alpha=b):
        title(f, "2016: AlphaGo", 1, 210, size=64)
        f.text("beats Lee Sedol at Go", f.cx, 280 * s, 40 * s, "muted", "semibold")
        left, top, size = 260 * s, 360 * s, 560 * s
        f.rect(left - 30 * s, top - 30 * s, size + 60 * s, size + 60 * s, 14 * s, fill="#d6a85a")
        step = size / 8
        for n in range(9):
            f.line(left + n * step, top, left + n * step, top + size, "#5b4321", 2 * s)
            f.line(left, top + n * step, left + size, top + n * step, "#5b4321", 2 * s)
        stones = [(2, 2), (6, 6), (6, 2), (2, 6), (4, 4), (3, 2), (5, 6), (4, 2), (6, 4), (3, 6), (2, 4), (5, 3),
                  (4, 6), (3, 4), (5, 5), (4, 3), (3, 5), (6, 5), (2, 3), (5, 2)]  # fmt: skip  # illustrative
        placed = round(f.lerp(0, len(stones), f.since(f.cue(1).start, f.cue(1).end - f.cue(1).start)))
        for n, (gx, gy) in enumerate(stones[:placed]):
            f.circle(left + gx * step, top + gy * step, 28 * s, fill="#111827" if n % 2 == 0 else "#f8fafc")
        f.text("\u201ctoo intuitive for a computer\u201d", f.cx, 1080 * s, 40 * s, "muted", "italic",
               alpha=f.on(1, 0.5, delay=1.5))  # fmt: skip


SHORT_SENTENCE = "The cat was tired, so it slept".split()


def short_turn(f: Frame):
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        card = f.on(0, 0.7, easing=pop)
        with f.group(alpha=card, x=f.cx, y=420 * s, scale=0.9 + 0.1 * card):
            f.rect(-300 * s, -230 * s, 600 * s, 420 * s, 16 * s, fill=PAPER)
            f.text("June 2017", 0, -175 * s, 36 * s, "accent", "semibold")
            f.text("Attention Is\nAll You Need", 0, -70 * s, 66 * s, INK, "bold")
            for n in range(4):
                f.rect(-230 * s, (40 + 34 * n) * s, (460 if n < 3 else 300) * s, 12 * s, 6 * s, fill="#cbd5e1")
        f.label("The Transformer", f.cx, 700 * s, 56 * s, "accent", alpha=f.on(0, 0.6, delay=1.4, easing=pop))
        # every word at once, and "it" looking back at the words that explain it (illustrative weights)
        words = f.on(1, 0.5)
        size, gap = 50 * s, 24 * s
        widths = [f.measure(w, size, "semibold") for w in SHORT_SENTENCE]
        x = f.cx - (sum(widths) + gap * (len(widths) - 1)) / 2
        centres = []
        for width in widths:
            centres.append(x + width / 2)
            x += width + gap
        y = 1000 * s
        it = SHORT_SENTENCE.index("it")
        arcs = f.on(1, 1.0, delay=1.0)
        for n, w in {1: 1.0, 3: 0.5, 6: 0.3, 0: 0.1}.items():
            p, q = centres[it], centres[n]
            height = 40 * s + abs(q - p) * 0.22
            f.path([(p, y - 40 * s), ((p + q) / 2, y - 40 * s - height), (q, y - 40 * s)], "accent", (2 + 7 * w) * s,
                   words * (0.35 + 0.65 * w), arcs, smooth=True)  # fmt: skip
        for word, cx in zip(SHORT_SENTENCE, centres):
            f.text(word, cx, y, size, "accent" if word in ("it", "cat") else "text", "semibold", alpha=words)
        f.text("all the words at once", f.cx, 1090 * s, 34 * s, "muted", "semibold", alpha=f.on(1, 0.5, delay=0.4))
    b = phase(f, 2)
    with f.group(alpha=b):
        f.text("2017", f.cx, 300 * s, 48 * s, "muted", "semibold")
        f.text("The Transformer", f.cx, 380 * s, 64 * s, "accent")
        down = f.on(2, 0.8)
        f.arrow(f.cx, 460 * s, f.cx, 620 * s, "muted", 6 * s, down, down, head=26 * s)
        f.text("2022", f.cx, 700 * s, 48 * s, "muted", "semibold", alpha=f.on(2, 0.5, delay=0.5))
        big = f.on(2, 0.6, delay=1.0, easing=pop)
        f.glow(f.cx, 840 * s, 300 * s, "accent3", 0.3 * big)
        f.text("ChatGPT", f.cx, 840 * s, 140 * s, "accent3", alpha=big)


def short_viral(f: Frame):
    s = f.u
    word = f.on(0, 0.5)
    f.text("overnight", f.cx, 380 * s, 110 * s, "text", alpha=word * (1 - 0.5 * f.on(1)))
    width = f.measure("overnight", 110 * s) + 40 * s
    f.line(f.cx - width / 2, 386 * s, f.cx + width / 2, 386 * s, RED, 10 * s, progress=f.on(0, 0.6, delay=1.0))
    big = f.on(1, 0.8, easing=pop)
    f.glow(f.cx, 720 * s, 360 * s, "accent", 0.35 * big)
    f.text("70 years", f.cx, 700 * s, 170 * s, "accent", alpha=big)
    f.text("to go viral", f.cx, 870 * s, 90 * s, "text", alpha=f.on(1, 0.6, delay=0.6))
    f.text("code4projects.org", f.cx, 1060 * s, 44 * s, "muted", "semibold", alpha=f.on(1, 0.6, delay=1.4))


# ------------------------------------------------------------------------------------------------ thumbnail


def thumbnail(f: Frame):
    """The long video: the audience's guess (2010–2022) struck through, the year the counter stops at, the promise."""
    s = f.u
    f.text("2010 \u2013 2022", 560 * s, 290 * s, 140 * s, "muted")
    width = f.measure("2010 \u2013 2022", 140 * s) + 50 * s
    f.line(560 * s - width / 2, 318 * s, 560 * s + width / 2, 318 * s, RED, 14 * s)
    f.glow(560 * s, 640 * s, 330 * s, "accent", 0.45)
    f.text("1950", 560 * s, 640 * s, 330 * s, "accent")
    robot(f, 1430 * s, 250 * s, 190 * s, "accent2")
    f.text("AI is", 1430 * s, 520 * s, 120 * s, "text")
    f.text("older", 1430 * s, 680 * s, 190 * s, "accent4")
    f.text("than you think", 1430 * s, 850 * s, 96 * s, "text")


def short_thumbnail(f: Frame):
    """The short, vertical: the usual guesses (2010–2022, as in its first scene) struck, 1950, the promise."""
    s = f.u
    f.text("2010 \u2013 2022", f.cx, 360 * s, 130 * s, "muted")
    width = f.measure("2010 \u2013 2022", 130 * s) + 50 * s
    f.line(f.cx - width / 2, 386 * s, f.cx + width / 2, 386 * s, RED, 14 * s)
    f.glow(f.cx, 700 * s, 360 * s, "accent", 0.45)
    f.text("1950", f.cx, 700 * s, 330 * s, "accent")
    f.text("AI is", f.cx, 1040 * s, 130 * s, "text")
    f.text("older", f.cx, 1230 * s, 210 * s, "accent4")
    f.text("than you think", f.cx, 1420 * s, 100 * s, "text")


THUMBNAIL = {"long": thumbnail, "short": short_thumbnail}

# version → scene number (as numbered in script.md) → the function that draws it
SCENES = {
    "long": {
        1: born,
        2: promise,
        3: turing,
        4: dartmouth,
        5: winters,
        6: layers,
        7: comeback,
        8: transformer,
        9: acceleration,
        10: circles,
        11: hype_check,
        12: recap,
    },
    "short": {
        1: short_age,
        2: short_question,
        3: short_neuron,
        4: short_layers,
        5: short_chess,
        6: short_wake,
        7: short_turn,
        8: short_viral,
    },
}
