"""
The scenes of "How Machines Learn", drawn with video_kit: one function per scene of script.md.

The long version's sizes are written for 1920×1080, the short's for 1080×1920, and multiplied by f.u. Each scene
is cut in phases, one per group of spoken lines (phase()), so a drawing appears with the words that name it.
Figures from the post: the six apartments, the steps of gradient descent, the chihuahua at 9 cm, 1632 and York.
"""

import math

import skia
from video_kit import Frame, clamp, ease, ease_out, pop

GREEN = "#4ade80"
RED = "#f87171"
ORANGE = "#fb923c"
PHOTO = "assets/img/how-machines-learn-chihuahua-or-muffin.webp"  # a 4×4 grid of muffins and chihuahuas

APARTMENTS = [(1, 880), (2, 800), (5, 690), (10, 540), (15, 350), (20, 210)]  # km from the center, k€
STEPS = [(0, 10.0, 300.0, 320), (100, -4.1, 452.0, 229), (500, -25.4, 754.0, 68), (1000, -32.4, 854.0, 17)]
FINAL = (-34.4, 882.0, 17)  # the settled line: 8 km → about 607 thousand euros
SENTENCE = ["The", "animal", "didn't", "cross", "the", "street", "because", "it", "was", "too", "tired."]


# ------------------------------------------------------------------------------------------------ helpers


def phase(f: Frame, first: int, after: int | None = None) -> float:
    """1 while lines first … after-1 are said (after: the line that starts the next phase), fading in and out."""
    start = -1.0 if first == 0 else f.cue(first).start - 0.25
    end = f.duration + 1 if after is None else f.cue(after).start - 0.05
    return f.during(start, end, 0.35)


def title(f: Frame, value: str, alpha: float = 1.0, y: float = 120, colour: str = "text", size: float = 56):
    f.text(value, f.cx, y * f.u, size * f.u, colour, alpha=alpha)


def check(f: Frame, x, y, size, colour=GREEN, alpha=1.0, progress=1.0):
    pts = [(x - size * 0.5, y), (x - size * 0.15, y + size * 0.35), (x + size * 0.5, y - size * 0.4)]
    f.path(pts, colour, size * 0.16, alpha, progress)


def cross(f: Frame, x, y, size, colour=RED, alpha=1.0):
    h = size * 0.4
    f.line(x - h, y - h, x + h, y + h, colour, size * 0.15, alpha)
    f.line(x + h, y - h, x - h, y + h, colour, size * 0.15, alpha)


def network_nodes(f: Frame, layers, xs, cy=540, gap=120):
    s = f.u
    return [[(x, cy * s + (i - (n - 1) / 2) * gap * s) for i in range(n)] for x, n in zip(xs, layers)]


def draw_network(f: Frame, nodes, alpha=1.0, edge_alpha=0.35, colour="accent", r=24, lit=None):
    """Nodes in layers joined by every edge; lit (layer → 0..1) fills a layer with its colour."""
    s = f.u
    for left, right in zip(nodes, nodes[1:]):
        for a_ in left:
            for b_ in right:
                f.line(*a_, *b_, "muted", 2 * s, edge_alpha * alpha)
    for n, layer in enumerate(nodes):
        glow = (lit or {}).get(n, 0)
        for x, y in layer:
            f.circle(x, y, r * s, fill="surface", stroke=colour, width=4 * s, alpha=alpha)
            if glow:
                f.circle(x, y, r * 0.62 * s, fill=colour, alpha=alpha * glow)


def tile(f: Frame, row: int, col: int, x, y, size, alpha=1.0, radius=0.0):
    """One picture of the post's 4×4 grid of muffins and chihuahuas, in a square at (x, y)."""
    if alpha <= 0:
        return
    f.canvas.save()
    f.canvas.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, size, size), radius, radius), True)
    f.image(PHOTO, x - col * size, y - row * size, 4 * size, 4 * size, alpha)
    f.canvas.restore()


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


def envelope(f: Frame, x, y, w, h, colour="muted", fill="surface", alpha=1.0):
    s = f.u
    f.rect(x, y, w, h, 6 * s, fill=fill, stroke=colour, width=3 * s, alpha=alpha)
    f.path([(x + 4 * s, y + 6 * s), (x + w / 2, y + h * 0.55), (x + w - 4 * s, y + 6 * s)], colour, 3 * s, alpha)


def dog(f: Frame, cx, cy, size, colour="#d6a46c", alpha=1.0):
    """A small dog's face: a round head, two pointed ears, eyes and a nose."""
    if alpha <= 0:
        return
    r = size * 0.38
    for side in (-1, 1):
        ear = [(cx + side * r * 0.35, cy - r * 0.7), (cx + side * r * 1.05, cy - r * 1.25), (cx + side * r, cy - r * 0.1)]
        f.path(ear, None, 0, alpha, fill=colour, close=True)
    f.circle(cx, cy, r, fill=colour, alpha=alpha)
    for side in (-1, 1):
        f.circle(cx + side * r * 0.38, cy - r * 0.12, r * 0.13, fill="#0c1016", alpha=alpha)
    f.circle(cx, cy + r * 0.35, r * 0.16, fill="#0c1016", alpha=alpha)


def house(f: Frame, cx, bottom, size, colour="accent", alpha=1.0):
    """A house standing on (cx, bottom), size tall."""
    w = size * 0.8
    f.rect(cx - w / 2, bottom - size * 0.55, w, size * 0.55, 3 * f.u, fill=colour, alpha=alpha)
    roof = [(cx - w * 0.62, bottom - size * 0.52), (cx, bottom - size), (cx + w * 0.62, bottom - size * 0.52)]
    f.path(roof, None, 0, alpha, fill=colour, close=True)
    f.rect(cx - w * 0.12, bottom - size * 0.28, w * 0.24, size * 0.28, 2 * f.u, fill="#0c1016", alpha=alpha)


def book(f: Frame, x, y, w, h, colour="accent2", alpha=1.0):
    s = f.u
    f.rect(x, y, w, h, 6 * s, fill=colour, alpha=alpha)
    f.rect(x + w * 0.12, y, w * 0.06, h, 0, fill="#0c1016", alpha=alpha * 0.35)


def arc(f: Frame, x1, x2, y, height, colour="accent4", width=5.0, alpha=1.0, progress=1.0):
    """An arc above a line of words, from x1 to x2."""
    points = [(f.lerp(x1, x2, k / 30), y - height * math.sin(math.pi * k / 30)) for k in range(31)]
    f.path(points, colour, width, alpha, progress)


def word_row(f: Frame, words, cy, size, gap=None, cx=None):
    """The centres and widths of words laid out in one line, centred on cx."""
    gap = gap if gap is not None else size * 0.42
    widths = [f.measure(w, size, "semibold") for w in words]
    total = sum(widths) + gap * (len(words) - 1)
    x = (cx if cx is not None else f.cx) - total / 2
    out = []
    for width in widths:
        out.append((x + width / 2, cy, width))
        x += width + gap
    return out


def loop(f: Frame, cx, cy, radius, labels, size, alpha=1.0, spin=0.0, colours=("accent", RED, "accent3")):
    """Three steps on a circle joined by curved arrows; spin (in turns) lights the step being done."""
    s = f.u
    angles = [-90, 30, 150]
    lit = int(spin * 3) % 3 if spin > 0 else -1
    for n, angle in enumerate(angles):
        start, end = math.radians(angle + 22), math.radians(angle + 98)
        pts = [(cx + radius * math.cos(f.lerp(start, end, k / 24)), cy + radius * math.sin(f.lerp(start, end, k / 24)))
               for k in range(25)]  # fmt: skip
        f.path(pts[:-2], "muted", 5 * s, alpha)
        f.arrow(*pts[-4], *pts[-1], "muted", 5 * s, alpha, head=18 * s)
    for n, (angle, label) in enumerate(zip(angles, labels)):
        x = cx + radius * math.cos(math.radians(angle))
        y = cy + radius * math.sin(math.radians(angle))
        colour = colours[n]
        if n == lit:
            f.glow(x, y, size * 3, colour, 0.35 * alpha)
        f.label(label, x, y, size, colour, alpha=alpha)


def stepped(p: float) -> tuple[float, float, float, int]:
    """The line's slope, start, error and step at p (0 → 1) across STEPS, easing between them."""
    p = clamp(p) * (len(STEPS) - 1)
    k = min(int(p), len(STEPS) - 2)
    e = ease(p - k)
    (s0, a0, b0, r0), (s1, a1, b1, r1) = STEPS[k], STEPS[k + 1]
    return a0 + (a1 - a0) * e, b0 + (b1 - b0) * e, r0 + (r1 - r0) * e, round(s0 + (s1 - s0) * e)


class Chart:
    """The post's price chart: km from the center (0–22) against price in thousands of euros (0–1000)."""

    def __init__(self, f: Frame, left, top, w, h, size=26):
        self.f, self.left, self.top, self.w, self.h, self.size = f, left, top, w, h, size

    def at(self, km, price):
        return self.left + self.w * km / 22, self.top + self.h * (1 - price / 1000)

    def axes(self, alpha=1.0, progress=1.0):
        f, s = self.f, self.f.u
        bottom = self.top + self.h
        f.line(self.left, bottom, self.left + self.w, bottom, "muted", 3 * s, alpha, progress)
        f.line(self.left, bottom, self.left, self.top, "muted", 3 * s, alpha, progress)
        for km in (0, 5, 10, 15, 20):
            x, _ = self.at(km, 0)
            f.text(str(km), x, bottom + 30 * s, self.size * s, "muted", "regular", alpha=alpha * progress)
        for price in (0, 500, 1000):
            _, y = self.at(0, price)
            f.text(str(price), self.left - 16 * s, y, self.size * s, "muted", "regular", "right", alpha * progress)
        f.text("km from the center", self.left + self.w / 2, bottom + 72 * s, self.size * s, "muted", "semibold",
               alpha=alpha * progress)  # fmt: skip
        f.text("price, thousand €", self.left, self.top - 40 * s, self.size * s, "muted", "semibold", "left",
               alpha * progress)  # fmt: skip

    def points(self, alpha=1.0, appear=None, r=13):
        f = self.f
        for n, (km, price) in enumerate(APARTMENTS):
            shown = alpha * (appear(n) if appear else 1)
            x, y = self.at(km, price)
            f.circle(x, y, r * f.u * clamp(shown * 1.2), fill="accent2", alpha=clamp(shown))

    def fit(self, a, b, colour="accent", alpha=1.0, progress=1.0, width=6):
        x1, y1 = self.at(0, b)
        x2, y2 = self.at(22, a * 22 + b)
        self.f.line(x1, y1, x2, y2, colour, width * self.f.u, alpha, progress)

    def errors(self, a, b, alpha=1.0):
        for km, price in APARTMENTS:
            x, y = self.at(km, price)
            _, yl = self.at(km, a * km + b)
            self.f.line(x, y, x, yl, RED, 3 * self.f.u, alpha * 0.85, dash=(8 * self.f.u, 6 * self.f.u))


def error_bar(f: Frame, x, y, w, value, alpha=1.0, size=34, unit="k€"):
    """A horizontal red bar, as long as the error against the first line's 320 thousand euros."""
    s = f.u
    f.text("error", x, y - 46 * s, size * s, "muted", "semibold", "left", alpha)
    f.rect(x, y - 16 * s, w, 32 * s, 16 * s, fill="surface", alpha=alpha)
    f.rect(x, y - 16 * s, max(32 * s, w * value / 320), 32 * s, 16 * s, fill=RED, alpha=alpha)
    f.text(f"{round(value)} {unit}", x + w, y - 46 * s, size * s, RED, "bold", "right", alpha)


def value_box(f: Frame, x, y, w, name, value, alpha=1.0, colour="accent", size=34):
    s = f.u
    f.rect(x, y, w, 100 * s, 18 * s, fill="surface", stroke="border", width=2 * s, alpha=alpha)
    f.text(name, x + 30 * s, y + 50 * s, size * s, "muted", "semibold", "left", alpha)
    f.text(value, x + w - 30 * s, y + 50 * s, size * 1.4 * s, colour, "bold", "right", alpha)


def mini_line(f: Frame, cx, cy, size, alpha=1.0):
    """A small chart: six points and the line through them."""
    s = f.u
    f.line(cx - size / 2, cy + size / 2, cx + size / 2, cy + size / 2, "muted", 3 * s, alpha)
    f.line(cx - size / 2, cy + size / 2, cx - size / 2, cy - size / 2, "muted", 3 * s, alpha)
    for km, price in APARTMENTS:
        f.circle(cx - size / 2 + size * km / 22, cy + size / 2 - size * price / 1000, 7 * s, fill="accent2", alpha=alpha)
    x1, y1 = cx - size / 2, cy + size / 2 - size * 0.882
    x2, y2 = cx + size / 2, cy + size / 2 - size * (0.882 - 0.0344 * 22)
    f.line(x1, y1, x2, y2, "accent", 5 * s, alpha)


def ring_points(cx, cy, scale):
    """Green points in the middle, orange ones around them (an illustration of the post's circle)."""
    inner = [(math.cos(k * 2.4) * 0.45 * (k % 3 + 1) / 3, math.sin(k * 2.4) * 0.45 * (k % 3 + 1) / 3) for k in range(9)]
    outer = [(math.cos(k * math.pi / 7) * (0.95 + 0.08 * (k % 2)), math.sin(k * math.pi / 7) * (0.95 + 0.08 * (k % 2)))
             for k in range(14)]  # fmt: skip
    return ([(cx + x * scale, cy + y * scale) for x, y in inner], [(cx + x * scale, cy + y * scale) for x, y in outer])


def polygon(f: Frame, cx, cy, r, sides, colour="accent", alpha=1.0, progress=1.0, width=5.0, turn=0.0):
    """The lines of a polygon around (cx, cy): each side is one neuron's straight line, drawn beyond the corners."""
    for k in range(sides):
        a = 2 * math.pi * k / sides + turn
        nx, ny = math.cos(a), math.sin(a)
        px, py = cx + nx * r, cy + ny * r
        reach = r * math.tan(math.pi / sides) * (1.15 if sides <= 4 else 1.0)
        f.line(px - ny * reach, py + nx * reach, px + ny * reach, py - nx * reach, colour, width, alpha,
               progress=clamp(progress * sides - k))  # fmt: skip


# ------------------------------------------------------------------------------------------- the long video


def learning(f: Frame):
    """1. What does "learning" mean? The quote and a question; dials that turn as the error shrinks; line → ChatGPT."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        f.text("\u201cMachines learn.\u201d", f.cx, 360 * s, 96 * s, alpha=f.on(0))
        q = f.on(1, 0.6, easing=pop)
        f.text("?", f.cx, 620 * s, 240 * s * max(q, 0.01), "accent", alpha=q)
        f.text("less mysterious than it sounds", f.cx, 850 * s, 40 * s, "muted", "semibold", alpha=f.on(2))

    b = phase(f, 3, 5)
    with f.group(alpha=b):
        title(f, "Adjust some numbers, a little at a time", y=150, size=60)
        p = f.since(f.cue(3).start + 0.3, f.cue(4).end - f.cue(3).start - 0.3, lambda x: x)
        p = math.floor(p * 10) / 10 + ease(p * 10 % 1) / 10  # one small step at a time
        targets = [0.42, -1.30, 0.87]  # illustrative values: what the dials stand for, not the post's numbers
        for n, (x, target) in enumerate(zip((420, 760, 1100), targets)):
            value = target * p
            f.circle(x * s, 540 * s, 120 * s, fill="surface", stroke="border", width=6 * s)
            angle = math.radians(-90 + value * 120)
            f.line(x * s, 540 * s, x * s + 92 * s * math.cos(angle), 540 * s + 92 * s * math.sin(angle),
                   ["accent", "accent2", "accent3"][n], 10 * s)  # fmt: skip
            f.circle(x * s, 540 * s, 14 * s, fill="text")
            f.text(f"{value:.2f}", x * s, 720 * s, 44 * s, "text", "semibold")
        error = 1 - 0.88 * p
        f.rect(1420 * s, 260 * s, 140 * s, 560 * s, 20 * s, fill="surface")
        f.rect(1420 * s, (260 + 560 * (1 - error)) * s, 140 * s, 560 * error * s, 20 * s, fill=RED)
        f.text("error", 1490 * s, 870 * s, 40 * s, RED, "semibold")

    c = phase(f, 5)
    with f.group(alpha=c):
        title(f, "From a straight line to ChatGPT", y=150, size=60)
        mini_line(f, 520 * s, 560 * s, 360 * s, f.on(5, 0.6))
        f.arrow(780 * s, 560 * s, 1040 * s, 560 * s, "muted", 6 * s, progress=f.on(5, 0.8, delay=0.6))
        nodes = network_nodes(f, [3, 4, 4, 2], [1170 * s, 1320 * s, 1470 * s, 1620 * s], cy=600, gap=110)
        draw_network(f, nodes, f.on(5, 0.6, delay=1.0))
        bubble = f.on(5, 0.5, delay=1.8, easing=pop)
        with f.group(alpha=bubble):
            f.rect(1430 * s, 240 * s, 300 * s, 100 * s, 50 * s, fill="accent")
            f.path([(1500 * s, 336 * s), (1480 * s, 390 * s), (1550 * s, 336 * s)], None, 0, fill="accent", close=True)
            f.text("ChatGPT", 1580 * s, 290 * s, 46 * s, "#0c1016")


def rules(f: Frame):
    """2. Rules or examples? A person writing a rule; emails marked by hand, the rules found; a manual, a hundred dogs."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "Programming: a person writes the rules", y=140, size=60)
        f.person(420 * s, 560 * s, 260 * s, "accent2", f.on(0))
        with f.group(alpha=f.on(1)):
            f.rect(700 * s, 340 * s, 900 * s, 420 * s, 24 * s, fill="surface", stroke="border", width=2 * s)
        f.text('if "winner" in subject', 760 * s, 440 * s, 44 * s, "text", "regular", "left", f.on(1), mono=True)
        f.text("and sender is unknown:", 760 * s, 540 * s, 44 * s, "text", "regular", "left", f.on(2), mono=True)
        f.text("    it's spam", 760 * s, 640 * s, 44 * s, RED, "bold", "left", f.on(2, delay=0.8), mono=True)

    b = phase(f, 3, 7)
    with f.group(alpha=b):
        title(f, "Machine learning: examples first", y=140, size=60)
        spam = {1, 4, 6, 9, 13}  # which envelopes are marked spam: an illustration
        for k in range(15):
            col, row = k % 5, k // 5
            x, y = 200 * s + col * 160 * s, 330 * s + row * 170 * s
            shown = f.on(4, 0.4, delay=0.12 * k)
            marked = f.on(5, 0.4, delay=0.08 * k)
            colour = RED if k in spam else GREEN
            envelope(f, x, y, 120 * s, 80 * s, "muted" if marked == 0 else colour, alpha=shown)
            if k in spam:
                cross(f, x + 60 * s, y + 125 * s, 34 * s, alpha=marked)
            else:
                check(f, x + 60 * s, y + 120 * s, 34 * s, alpha=marked)
        f.arrow(1010 * s, 540 * s, 1200 * s, 540 * s, "muted", 6 * s, progress=f.on(6, 0.7))
        with f.group(alpha=f.on(6, 0.6, delay=0.5), y=(1 - f.on(6, 0.6, delay=0.5)) * 20 * s):
            f.card(1250 * s, 420 * s, 500 * s, 240 * s, "the rules", "found by the machine", "accent", size=52 * s)

    c = phase(f, 7)
    with f.group(alpha=c):
        m = f.on(7, 0.6)
        book(f, 400 * s, 300 * s, 300 * s, 400 * s, "accent2", m)
        f.text("DOGS", 575 * s, 430 * s, 56 * s, "#0c1016", alpha=m)
        f.text("a manual", 575 * s, 560 * s, 36 * s, "#0c1016", "semibold", alpha=m)
        f.text("rules about dogs", 550 * s, 800 * s, 40 * s, "muted", "semibold", alpha=m)
        for k in range(100):
            col, row = k % 10, k // 10
            colour = ["#d6a46c", "#e8c9a0", "#a0703f", "#f1e4d0"][(k * 7) % 4]
            dog(f, 1010 * s + col * 72 * s, 250 * s + row * 56 * s, 58 * s, colour, f.on(8, 0.3, delay=0.012 * k))
        f.text("a hundred dogs", 1334 * s, 860 * s, 40 * s, "muted", "semibold", alpha=f.on(8, 0.5, delay=0.8))


def line_learns(f: Frame):
    """3. A line that learns: six apartments, a wrong line, the error, gradient descent in the fog, 607 thousand."""
    s = f.u
    chart = Chart(f, 260 * s, 230 * s, 860 * s, 620 * s)
    shown = max(phase(f, 0, 12), phase(f, 15, 20))
    if f.t < f.cue(10).start:
        a_, b_, err, step = STEPS[0][1], STEPS[0][2], STEPS[0][3], 0
    else:
        span = f.cue(11).end - f.cue(10).start
        a_, b_, err, step = stepped(f.since(f.cue(10).start + 0.2, span, lambda x: x))
        settle = f.on(15, 1.4)
        a_, b_, err = f.lerp(a_, FINAL[0], settle), f.lerp(b_, FINAL[1], settle), f.lerp(err, FINAL[2], settle)
    with f.group(alpha=shown):
        title(f, "A line that learns", 1 - f.on(19), y=110)
        title(f, "Training: make the error as small as possible", f.on(19), y=110)
        chart.axes(f.on(0, 0.6), f.on(0, 1.0))
        chart.points(appear=lambda n: f.on(0, 0.4, delay=0.6 + 0.25 * n, easing=pop))
        trend = f.on(1, 0.8) * (1 - f.on(3, 0.4))
        f.arrow(*chart.at(3, 960), *chart.at(19, 420), "accent2", 4 * s, trend * 0.6, f.on(1, 1.0))
        ghost = f.on(2, 0.6) * (1 - f.on(4, 0.4))
        f.line(*chart.at(0, 882), *chart.at(22, 125), "muted", 4 * s, ghost * 0.6, dash=(14 * s, 10 * s))
        f.text("?", *chart.at(17, 780), 80 * s, "muted", alpha=ghost)
        drawn = f.on(5, 1.0)
        chart.errors(a_, b_, f.on(6, 0.6) * (1 - f.on(15, 0.6)))
        chart.fit(a_, b_, "accent" if f.t > f.cue(10).start else RED, drawn, drawn)
        # the panel: the line's two numbers and its error
        panel = f.on(3, 0.6)
        value_box(f, 1250 * s, 280 * s, 500 * s, "slope", f"{a_:.1f}", panel)
        value_box(f, 1250 * s, 410 * s, 500 * s, "start", f"{b_:.0f}", panel)
        ask = f.on(9, 0.4) * (1 - f.on(11, 0.4))
        for y in (330, 460):
            f.arrow(1790 * s, (y + 26) * s, 1790 * s, (y - 26) * s, "accent4", 5 * s, ask, head=16 * s)
            f.arrow(1830 * s, (y - 26) * s, 1830 * s, (y + 26) * s, "accent4", 5 * s, ask, head=16 * s)
        error_bar(f, 1250 * s, 640 * s, 500 * s, err, f.on(6, 0.6))
        counting = f.on(10, 0.4) * (1 - f.on(15, 0.4))
        f.text(f"step {step:,}", 1250 * s, 760 * s, 40 * s, "accent4", "semibold", "left", counting)
        # the apartment it has never seen: 8 km
        unseen = f.on(17, 0.6)
        x8, y8 = chart.at(8, FINAL[0] * 8 + FINAL[1])
        f.line(x8, chart.top + chart.h, x8, y8, "accent4", 4 * s, unseen, f.on(17, 0.8), dash=(10 * s, 8 * s))
        house(f, x8, y8 - 14 * s, 70 * s, "accent4", unseen)
        price = f.on(18, 0.5, easing=pop)
        f.label("€607,000", x8 + 190 * s, y8 - 110 * s, 44 * s, "accent4", alpha=price)

    fog = phase(f, 12, 15)
    with f.group(alpha=fog):
        title(f, "Gradient descent", f.on(14, 0.6), y=130, colour="accent")
        left, right, top, bottom = 200 * s, 1720 * s, 300 * s, 880 * s

        def hill(u):
            return bottom - (bottom - top) * min(1.0, ((u - 0.72) / 0.72) ** 2)

        walk = 0.06 + 0.46 * f.since(f.cue(12).start, f.cue(13).end - f.cue(12).start, ease_out)
        px, py = f.lerp(left, right, walk), hill(walk)
        for k in range(120):  # the hillside, seen only near the walker
            u0, u1 = k / 120, (k + 1) / 120
            x0, x1 = f.lerp(left, right, u0), f.lerp(left, right, u1)
            near = clamp(1 - abs(x0 - px) / (320 * s))
            f.line(x0, hill(u0), x1, hill(u1), "accent3", 6 * s, 0.1 + 0.9 * near)
        for k in range(14):  # drifting fog
            fx = left + ((k * 173 + f.t * 25) % 1500) * s
            fy = top + (k * 97 % 520) * s
            if abs(fx - px) > 260 * s:
                f.glow(fx, fy, 230 * s, "#94a3b8", 0.10)
        f.person(px, py - 60 * s, 110 * s, "accent2")
        du = 0.02
        dx, dy = (right - left) * du, hill(walk + du) - py
        k = 110 * s / math.hypot(dx, dy)
        f.arrow(px + 30 * s, py + 18 * s, px + 30 * s + dx * k, py + 18 * s + dy * k, "accent4", 6 * s,
                f.on(13, 0.5), f.on(13, 0.8))  # fmt: skip
        f.text("feel the slope", px + 60 * s, py + 110 * s, 34 * s, "accent4", "semibold", "left", f.on(13, 0.6))

    end = phase(f, 20)
    with f.group(alpha=end):
        mini_line(f, 560 * s, 500 * s, 360 * s, f.on(20))
        f.text("2 numbers", 560 * s, 800 * s, 64 * s, "accent", alpha=f.on(20))
        nodes = network_nodes(f, [4, 6, 6, 3], [1180 * s, 1330 * s, 1480 * s, 1630 * s], cy=500, gap=80)
        draw_network(f, nodes, f.on(21, 0.6), r=18)
        f.text("billions", 1405 * s, 800 * s, 64 * s, "accent4", alpha=f.on(21, 0.6))


def dog_or_muffin(f: Frame):
    """4. Dog or muffin? A number or a category; the photo; height and width, one line; the 9 cm puppy fools it."""
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        f.text("€607,000", 620 * s, 500 * s, 96 * s, "accent4", alpha=f.on(0))
        f.text("a number", 620 * s, 620 * s, 40 * s, "muted", "semibold", alpha=f.on(0))
        f.label("dog", 1250 * s, 450 * s, 56 * s, "accent2", alpha=f.on(1, easing=pop))
        f.label("muffin", 1250 * s, 580 * s, 56 * s, "accent4", alpha=f.on(1, delay=0.3, easing=pop))
        f.text("a category", 1250 * s, 700 * s, 40 * s, "muted", "semibold", alpha=f.on(1))

    b = phase(f, 2, 3)
    with f.group(alpha=b):
        title(f, "Dog or muffin?", y=110, size=64)
        zoom = 1 + 0.05 * f.since(f.cue(2).start, 4, ease_out)
        with f.group(x=f.cx, y=580 * s, scale=zoom):
            f.image(PHOTO, -380 * s, -380 * s, 760 * s, 760 * s, radius=20 * s)

    c = phase(f, 3, 7)
    left, top, size = 300 * s, 230 * s, 640 * s

    def at(width, height):  # cm, on axes from 0 to 45
        return left + size * width / 45, top + size * (1 - height / 45)

    with f.group(alpha=c):
        title(f, "Height and width", y=110, size=60)
        f.line(left, top + size, left + size, top + size, "muted", 3 * s)
        f.line(left, top + size, left, top, "muted", 3 * s)
        f.text("width", left + size / 2, top + size + 44 * s, 32 * s, "muted", "semibold")
        f.text("height", left - 30 * s, top - 30 * s, 32 * s, "muted", "semibold", "left")
        muffins = [(6, 6), (7, 5), (8, 7), (5, 8), (7, 7), (6, 5)]  # muffins are 5–8 cm
        dogs = [(25, 30), (32, 38), (28, 24), (38, 34), (22, 36), (35, 27)]  # illustrative sizes of dogs
        for k, (w, h) in enumerate(muffins):
            f.circle(*at(w, h), 14 * s, fill="accent4", alpha=f.on(3, 0.4, delay=0.6 + 0.1 * k))
        for k, (w, h) in enumerate(dogs):
            f.circle(*at(w, h), 14 * s, fill="accent2", alpha=f.on(4, 0.4, delay=0.1 * k))
        f.line(*at(0, 24), *at(24, 0), "text", 5 * s, progress=f.on(4, 0.8, delay=0.8))
        f.text("muffins", *at(5, 13), 34 * s, "accent4", "semibold", alpha=f.on(3, delay=0.8))
        f.text("dogs", *at(30, 43), 34 * s, "accent2", "semibold", alpha=f.on(4, delay=0.6))
        pup = f.on(5, 0.6, easing=pop)
        px, py = at(8, 9)
        f.circle(px, py, 18 * s * max(pup, 0.01), fill="accent2", stroke="text", width=4 * s, alpha=pup)
        tile(f, 2, 1, 1180 * s, 300 * s, 340 * s, f.on(5, 0.6), radius=20 * s)
        f.text("chihuahua puppy", 1350 * s, 700 * s, 40 * s, "text", "semibold", alpha=f.on(5))
        f.text("9 cm tall", 1350 * s, 760 * s, 40 * s, "accent2", "semibold", alpha=f.on(5))
        f.arrow(1170 * s, 640 * s, px + 30 * s, py + 10 * s, "muted", 4 * s, f.on(5), f.on(5, 0.8, delay=0.3))
        verdict = f.on(6, 0.5, easing=pop)
        f.label("muffin?", px + 300 * s, py + 70 * s, 40 * s, RED, alpha=verdict)

    d = phase(f, 7)
    with f.group(alpha=d):
        for k, word in enumerate(("height", "width")):
            f.label(word, (560 + 260 * k) * s, 260 * s, 40 * s, "muted", alpha=f.on(7))
        cross(f, 690 * s, 260 * s, 90 * s, alpha=f.on(7, delay=0.5))
        f.text("not enough", 690 * s, 360 * s, 36 * s, RED, "semibold", alpha=f.on(7, delay=0.5))
        for k, word in enumerate(("edges", "texture", "a nose")):
            f.label(word, (1160 + 260 * k) * s, 260 * s, 40 * s, "accent3", alpha=f.on(8, 0.4, delay=0.4 * k, easing=pop))
        rows = f.on(9, 0.5)
        for k in range(5):
            y = (470 + 62 * k) * s
            f.rect(500 * s, y, (520 - 60 * (k % 3)) * s, 26 * s, 13 * s, fill="border", alpha=rows)
        f.text("rules by hand", 760 * s, 820 * s, 36 * s, "muted", "semibold", alpha=rows)
        cross(f, 760 * s, 600 * s, 200 * s, alpha=f.on(9, 0.4, delay=0.8))
        nodes = network_nodes(f, [3, 4, 4, 2], [1180 * s, 1300 * s, 1420 * s, 1540 * s], cy=610, gap=80)
        draw_network(f, nodes, f.on(10, 0.6), r=18)
        f.text("a neural network", 1360 * s, 860 * s, 44 * s, "accent", alpha=f.on(10, 0.6, delay=0.4))


def neurons(f: Frame):
    """5. From one neuron to a network: weights, the bias, parameters; lines that make a circle; layers that see."""
    s = f.u
    a = phase(f, 0, 5)
    with f.group(alpha=a):
        title(f, "One artificial neuron", y=130, size=60)
        cx, cy = 1050 * s, 560 * s
        for k, (value, weight) in enumerate(((0.8, 1.2), (0.3, 0.4))):
            y = (400 + 320 * k) * s
            f.circle(380 * s, y, 70 * s, fill="surface", stroke="accent2", width=5 * s, alpha=f.on(0))
            f.text(f"{value}", 380 * s, y, 48 * s, alpha=f.on(0))
            f.arrow(460 * s, y, cx - 120 * s, cy + (y - cy) * 0.25, "muted", 5 * s, f.on(2), f.on(2, 0.8, delay=0.3 * k))
            f.label(f"× {weight}", 690 * s, (y + cy) / 2 - 20 * s + (y - cy) * 0.1, 40 * s, "accent4",
                    alpha=f.on(2, 0.5, delay=0.5 + 0.3 * k))  # fmt: skip
        f.circle(cx, cy, 110 * s, fill="surface", stroke="accent", width=6 * s, alpha=f.on(0, delay=0.4))
        f.text("sum", cx, cy - 20 * s, 44 * s, "text", alpha=f.on(3))
        f.text("+ bias", cx, cy + 34 * s, 36 * s, "accent3", "semibold", alpha=f.on(3, delay=0.6))
        fire = f.on(4, 0.6)
        f.arrow(cx + 120 * s, cy, 1520 * s, cy, "muted", 6 * s, fire, fire)
        f.glow(1620 * s, cy, 160 * s * (0.6 + 0.4 * math.sin(f.t * 5) ** 2), "accent", 0.55 * fire)
        f.circle(1620 * s, cy, 56 * s, fill="accent", alpha=fire)
        f.text("fires", 1620 * s, cy + 120 * s, 40 * s, "accent", "semibold", alpha=fire)

    b = phase(f, 5, 9)
    with f.group(alpha=b):
        title(f, "Like the two numbers of our line", y=130, size=60)
        roll = f.on(6, 1.6)
        values = [("weight", 0.71, 1.15), ("weight", -0.52, 0.38), ("bias", 0.9, -0.13)]  # start: random
        for k, (name, start, end) in enumerate(values):
            x = (240 + 500 * k) * s
            shown = f.on(5, 0.5, delay=0.3 * k)
            value = f.lerp(start, end, roll) if f.t >= f.cue(6).start else start
            f.rect(x, 300 * s, 440 * s, 220 * s, 24 * s, fill="surface", stroke="border", width=2 * s, alpha=shown)
            f.text(name, x + 220 * s, 360 * s, 38 * s, "muted", "semibold", alpha=shown)
            f.text(f"{value:.2f}", x + 220 * s, 450 * s, 72 * s, "accent3" if k == 2 else "accent4", alpha=shown)
        f.text("random at first", f.cx, 580 * s, 36 * s, "muted", "semibold", alpha=f.on(6) * (1 - f.on(6, 0.4, delay=1.6)))
        brace = f.on(7, 0.6)
        f.path([(240 * s, 600 * s), (240 * s, 630 * s), (1680 * s, 630 * s), (1680 * s, 600 * s)], "accent", 5 * s,
               brace, brace)  # fmt: skip
        f.text("parameters", f.cx, 700 * s, 64 * s, "accent", alpha=brace)
        f.text("7 billion parameters = 7,000,000,000 numbers", f.cx, 860 * s, 48 * s, "text", "semibold",
               alpha=f.on(8))  # fmt: skip

    c = phase(f, 9, 14)
    with f.group(alpha=c):
        title(f, "One neuron, one straight line", 1 - f.on(12), y=130, size=60)
        title(f, "More neurons, more lines", f.on(12), y=130, size=60)
        cx, cy, r = 760 * s, 590 * s, 300 * s
        f.rect(cx - 380 * s, cy - 380 * s, 760 * s, 760 * s, 24 * s, fill="surface", alpha=0.6)
        green, orange = ring_points(cx, cy, r)
        for k, (x, y) in enumerate(green):
            f.circle(x, y, 14 * s, fill=GREEN, alpha=f.on(10, 0.3, delay=0.05 * k))
        for k, (x, y) in enumerate(orange):
            f.circle(x, y, 14 * s, fill=ORANGE, alpha=f.on(10, 0.3, delay=0.4 + 0.04 * k))
        one = f.on(9, 0.8) * (1 - f.on(12, 0.4))
        f.line(cx - 340 * s, cy + 260 * s, cx + 340 * s, cy - 120 * s, "accent", 6 * s, one, f.on(9, 0.8))
        cross(f, 1350 * s, 560 * s, 140 * s, alpha=f.on(11, 0.4) * (1 - f.on(12, 0.4)))
        f.text("one line fails", 1350 * s, 700 * s, 40 * s, RED, "semibold", alpha=f.on(11) * (1 - f.on(12, 0.4)))
        tri = f.on(12, 0.4) * (1 - f.on(13, 0.4))
        polygon(f, cx, cy, r * 0.52, 3, "accent", tri, f.on(12, 1.2), 6 * s, turn=math.pi / 2)
        f.text("3 neurons", 1350 * s, 560 * s, 56 * s, "accent", alpha=tri)
        f.text("a triangle", 1350 * s, 640 * s, 40 * s, "muted", "semibold", alpha=tri)
        many = f.on(13, 0.4)
        polygon(f, cx, cy, r * 0.72, 16, "accent", many, f.on(13, 1.4), 4 * s)
        f.text("many neurons", 1350 * s, 560 * s, 56 * s, "accent", alpha=many)
        f.text("almost a circle", 1350 * s, 640 * s, 40 * s, "muted", "semibold", alpha=many)
        check(f, 1350 * s, 760 * s, 90 * s, alpha=many, progress=f.on(13, 0.6, delay=1.2))

    d = phase(f, 14)
    with f.group(alpha=d):
        title(f, "Layers of neurons", y=130, size=60)
        tile(f, 2, 1, 120 * s, 400 * s, 260 * s, f.on(14), radius=16 * s)
        xs = [600 * s, 900 * s, 1200 * s, 1500 * s]
        nodes = network_nodes(f, [4, 5, 5, 2], xs, cy=560, gap=100)
        lit = {1: f.on(15, 0.5), 2: f.on(16, 0.5), 3: f.on(18, 0.5)}
        lit[0] = f.on(14, 0.5, delay=0.6)
        draw_network(f, nodes, f.on(14, 0.6), r=24, lit=lit)
        f.arrow(400 * s, 530 * s, 560 * s, 530 * s, "muted", 5 * s, f.on(14), f.on(14, 0.6, delay=0.3))
        for k, (word, line) in enumerate((("edges", 15), ("shapes", 16), ("eyes, noses", 17))):
            f.label(word, xs[k + 1], 880 * s, 36 * s, "accent3", alpha=f.on(line, 0.5, easing=pop))
        out = f.on(18, 0.6)
        ox = xs[-1] + 60 * s
        f.text("dog 0.93", ox, nodes[-1][0][1], 40 * s, GREEN, "bold", "left", out)
        f.text("muffin 0.07", ox, nodes[-1][1][1], 40 * s, "muted", "semibold", "left", out)
        f.text("learned, not programmed", f.cx, 990 * s, 44 * s, "accent", alpha=f.on(18, 0.6, delay=1.0))


def text_numbers(f: Frame):
    """6. Text is numbers too: pixels, word numbers, scores; Robinson Crusoe's 1632 and York; every book; the loop."""
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        title(f, "A network only understands numbers", f.on(0), y=130, size=60)
        tile(f, 2, 1, 420 * s, 300 * s, 520 * s, f.on(2), radius=12 * s)
        grid = f.on(3, 0.8)
        for k in range(1, 8):
            x = 420 * s + 520 * s * k / 8
            f.line(x, 300 * s, x, 820 * s, "#0c1016", 2 * s, grid * 0.8)
            y = 300 * s + 520 * s * k / 8
            f.line(420 * s, y, 940 * s, y, "#0c1016", 2 * s, grid * 0.8)
        f.arrow(990 * s, 560 * s, 1150 * s, 560 * s, "muted", 6 * s, grid, grid)
        brightness = [0.82, 0.77, 0.31, 0.12, 0.45, 0.90, 0.66, 0.08]  # illustrative values
        for k, v in enumerate(brightness):
            f.text(f"{v:.2f}", 1200 * s, (330 + 66 * k) * s, 40 * s, "text", "regular", "left",
                   f.on(3, 0.3, delay=0.5 + 0.1 * k), mono=True)  # fmt: skip
        f.text("...", 1200 * s, 870 * s, 40 * s, "muted", "regular", "left", f.on(3, delay=1.4), mono=True)
        f.text("only numbers", 1520 * s, 560 * s, 48 * s, "accent", "bold", "left", f.on(3, delay=1.6))

    b = phase(f, 4, 9)
    with f.group(alpha=b):
        words = ["I", "was", "born", "in", "the", "year"]
        codes = [12, 57, 803, 9, 4, 911]
        row = word_row(f, words, 300 * s, 48 * s, gap=60 * s, cx=760 * s)
        for k, ((x, y, _), code) in enumerate(zip(row, codes)):
            f.label(words[k], x, y, 44 * s, "accent2", alpha=f.on(4, 0.4, delay=0.1 * k))
            f.line(x, y + 50 * s, x, y + 110 * s, "muted", 3 * s, f.on(5, 0.4, delay=0.15 * k))
            f.text(str(code), x, y + 150 * s, 44 * s, "accent4", "bold", alpha=f.on(5, 0.4, delay=0.15 * k), mono=True)
        f.text("a dictionary", 760 * s, 540 * s, 34 * s, "muted", "semibold", alpha=f.on(5, delay=1.0))
        box = f.on(6, 0.6)
        f.arrow(760 * s, 600 * s, 760 * s, 690 * s, "muted", 5 * s, box, box)
        f.rect(560 * s, 710 * s, 400 * s, 140 * s, 24 * s, fill="surface", stroke="accent", width=4 * s, alpha=box)
        draw_network(f, network_nodes(f, [3, 3, 3], [660 * s, 760 * s, 860 * s], cy=780, gap=36), box, r=10)
        f.arrow(980 * s, 780 * s, 1140 * s, 780 * s, "muted", 5 * s, f.on(7), f.on(7, 0.6))
        candidates = [("1632", 0.92), ("1900", 0.38), ("a", 0.22), ("dog", 0.06)]  # illustrative scores
        for k, (word, score) in enumerate(candidates):
            y = (380 + 120 * k) * s
            shown = f.on(7, 0.4, delay=0.2 * k)
            win = k == 0 and f.t >= f.cue(8).start
            f.text(word, 1260 * s, y, 44 * s, "accent" if win else "text", "bold", "right", shown)
            f.rect(1300 * s, y - 20 * s, 440 * s * score * f.on(7, 0.8, delay=0.2 * k), 40 * s, 20 * s,
                   fill="accent" if win else "border", alpha=shown)  # fmt: skip
        f.text("score of every next word", 1500 * s, 290 * s, 32 * s, "muted", "semibold", alpha=f.on(7))
        f.glow(1200 * s, 380 * s, 140 * s, "accent", 0.4 * f.on(8))

    c = phase(f, 9, 15)
    with f.group(alpha=c):
        title(f, "The answer is already in the text", f.on(9), y=130, size=60)
        page = f.on(10, 0.6)
        f.rect(300 * s, 250 * s, 1320 * s, 420 * s, 20 * s, fill="#f8fafc", alpha=page)
        f.text("Robinson Crusoe", 360 * s, 310 * s, 34 * s, "#475569", "semibold", "left", page)
        ink = "#1e1b4b"
        f.text("I was born in the year", 360 * s, 420 * s, 52 * s, ink, "semibold", "left", page)
        f.text("in the city of", 360 * s, 540 * s, 52 * s, ink, "semibold", "left", page)
        for x, y, word, line in ((1000, 420, "1632", 11), (760, 540, "York", 12)):
            f.rect(x * s, (y - 36) * s, 220 * s, 72 * s, 12 * s, fill="#cbd5e1", alpha=page * (1 - f.on(line, 0.4, delay=1.0)))
            f.text(word, (x + 110) * s, y * s, 56 * s, "accent", alpha=f.on(line, 0.4, delay=1.0))
        f.label("no labels", 1400 * s, 760 * s, 40 * s, "accent3", alpha=f.on(13, easing=pop))
        shelf = f.on(14, 0.6)
        colours = ["accent", "accent2", "accent3", "accent4", "accent5", "accent6"]
        for k in range(14):
            h = (150 + (k * 37) % 70) * s
            book(f, (330 + 66 * k) * s, 900 * s - h, 54 * s, h, colours[k % 6], f.on(14, 0.3, delay=0.06 * k))
        f.line(310 * s, 902 * s, 1260 * s, 902 * s, "muted", 5 * s, shelf)
        f.text("every book: a training set", 1290 * s, 840 * s, 34 * s, "muted", "semibold", "left", shelf)

    d = phase(f, 15)
    with f.group(alpha=d):
        spin = f.since(f.cue(15).start, f.cue(16).end - f.cue(15).start, lambda x: x)
        loop(f, 760 * s, 560 * s, 260 * s, ["guess the next word", "measure the error", "adjust"], 40 * s,
             f.on(15, 0.6), spin * 0.99)  # fmt: skip
        mini_line(f, 1500 * s, 520 * s, 300 * s, f.on(17, 0.6))
        f.text("just like our line", 1500 * s, 760 * s, 44 * s, "accent", alpha=f.on(17, 0.6))


def attention(f: Frame):
    """7. Attention: words through a keyhole, fading; "it" → animal, then → street; 2017; the pieces of an LLM."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "One word at a time", y=130, size=60)
        kx, ky = 960 * s, 560 * s
        keyhole(f, kx, ky, 240 * s, fill="surface", stroke="accent", width=5 * s)
        flow = f.since(f.cue(0).start, f.cue(2).end - f.cue(0).start, lambda x: x)
        words = "networks read text one word at a time and the beginning fades".split()
        for k, word in enumerate(words):
            x = kx + (760 - 2300 * flow + 190 * k) * s  # the words move left, through the keyhole
            if x > kx:
                alpha = clamp(1 - (x - kx) / (900 * s)) * 0.9
            else:
                alpha = clamp(1 - (kx - x) / (600 * s))  # memory fades after the keyhole
            f.text(word, x, ky + 230 * s, 44 * s, "text", "semibold", alpha=alpha)
        f.text("memory fades", 420 * s, 340 * s, 40 * s, "muted", "semibold", alpha=f.on(1))

    b = phase(f, 3, 8)
    row = word_row(f, SENTENCE, 600 * s, 52 * s)
    it, animal, street, last = row[7], row[1], row[5], row[10]
    with f.group(alpha=b):
        title(f, "Now read this one", y=130, size=60)
        wide = f.on(6, 0.5)
        for k, (x, y, _) in enumerate(row):
            shown = f.on(4, 0.3, delay=0.15 * k)
            colour = "accent4" if k == 7 else ("accent" if (k == 1 and f.cue(5).start <= f.t < f.cue(6).start) else "text")
            if k == 5 and f.t >= f.cue(7).start:
                colour = "accent"
            if k == 10:
                f.text("tired.", x, y, 52 * s, "accent2", "semibold", alpha=shown * (1 - wide))
                f.text("wide.", x, y, 52 * s, "accent2", "semibold", alpha=wide)
                continue
            f.text(SENTENCE[k], x, y, 52 * s, colour, "semibold", alpha=shown)
        to_animal = f.on(5, 0.8) * (1 - wide)
        arc(f, it[0], animal[0], 550 * s, 220 * s, "accent4", 6 * s, to_animal, f.on(5, 0.8))
        to_street = f.on(7, 0.8)
        arc(f, it[0], street[0], 550 * s, 140 * s, "accent4", 6 * s, to_street, to_street)
        f.text("it = the animal", f.cx, 820 * s, 44 * s, "accent", alpha=f.on(5) * (1 - wide))
        f.text("it = the street", f.cx, 820 * s, 44 * s, "accent", alpha=to_street)

    c = phase(f, 8, 11)
    with f.group(alpha=c):
        f.text("2017", f.cx, 170 * s, 96 * s, "accent", alpha=f.on(8, easing=pop))
        f.text("the Transformer: attention", f.cx, 270 * s, 48 * s, "text", alpha=f.on(8, delay=0.4))
        row2 = word_row(f, SENTENCE, 800 * s, 44 * s)
        links = f.on(9, 1.0)
        for i, (x1, _, _) in enumerate(row2):
            for j, (x2, _, _) in enumerate(row2):
                if j > i:
                    strong = (i, j) in ((1, 7), (7, 10))
                    arc(f, x1, x2, 760 * s, (j - i) * 34 * s, "accent4" if strong else "muted", (5 if strong else 2) * s,
                        links * (1 if strong else 0.35), links)  # fmt: skip
        pulse = f.on(10, 0.4) * (0.5 + 0.5 * math.sin(f.t * 6) ** 2)
        for k, (x, y, _) in enumerate(row2):
            if pulse:
                f.glow(x, y, 50 * s, "accent", 0.3 * pulse)
            f.text(SENTENCE[k], x, y, 44 * s, "text", "semibold")
        f.text("all at once: faster training", f.cx, 920 * s, 40 * s, "accent3", "semibold", alpha=f.on(10))

    d = phase(f, 11)
    with f.group(alpha=d):
        title(f, "Put the pieces together", y=130, size=60)
        pieces = [("Attention", 12, 0.0, "accent4"), ("+ next-word training", 12, 1.4, "accent3"),
                  ("+ billions of parameters", 13, 0.0, "accent2")]  # fmt: skip
        for k, (text, line, delay, colour) in enumerate(pieces):
            shown = f.on(line, 0.5, delay=delay)
            with f.group(alpha=shown, y=(1 - shown) * 20 * s):
                f.card(560 * s, (240 + 150 * k) * s, 800 * s, 120 * s, text, "", colour, size=48 * s)
        llm = f.on(14, 0.6, easing=pop)
        f.glow(f.cx, 820 * s, 360 * s, "accent", 0.3 * llm)
        f.text("= Large language model", f.cx, 820 * s, 72 * s, "accent", alpha=llm)


def recap(f: Frame):
    """8. Recap: guess, measure, step, again; two numbers and billions, the same idea; the next episode."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "How does a machine learn?", y=130, size=64)
        spin = f.since(f.cue(1).start, f.cue(2).end - f.cue(1).start + 0.6, lambda x: x)
        loop(f, 800 * s, 590 * s, 260 * s, ["guess", "measure the error", "small step"], 40 * s, f.on(1), spin * 2.99)
        error = 1 - 0.85 * clamp(spin)
        f.rect(1500 * s, 330 * s, 130 * s, 520 * s, 20 * s, fill="surface", alpha=f.on(1))
        f.rect(1500 * s, (330 + 520 * (1 - error)) * s, 130 * s, 520 * error * s, 20 * s, fill=RED, alpha=f.on(1))
        f.text("error", 1565 * s, 900 * s, 40 * s, RED, "semibold", alpha=f.on(1))

    b = phase(f, 3, 5)
    with f.group(alpha=b):
        mini_line(f, 520 * s, 480 * s, 340 * s, f.on(3))
        f.text("2 numbers", 520 * s, 760 * s, 60 * s, "accent", alpha=f.on(3))
        nodes = network_nodes(f, [4, 6, 6, 3], [1250 * s, 1400 * s, 1550 * s, 1700 * s], cy=480, gap=70)
        draw_network(f, nodes, f.on(3, 0.6, delay=1.0), r=16)
        f.text("billions", 1475 * s, 760 * s, 60 * s, "accent4", alpha=f.on(3, 0.6, delay=1.0))
        f.text("=", 960 * s, 480 * s, 120 * s, "text", alpha=f.on(4, easing=pop))
        f.text("the same idea", f.cx, 900 * s, 56 * s, "text", alpha=f.on(4))

    c = phase(f, 5)
    with f.group(alpha=c):
        f.text("Next episode", f.cx, 300 * s, 44 * s, "muted", "semibold", alpha=f.on(5))
        f.text("What a Large Language Model Is", f.cx, 400 * s, 76 * s, "accent", alpha=f.on(5, delay=0.3))
        f.rect(560 * s, 560 * s, 800 * s, 200 * s, 24 * s, fill="surface", stroke="border", width=2 * s, alpha=f.on(6))
        f.text("The full article", f.cx, 620 * s, 36 * s, "muted", "semibold", alpha=f.on(6))
        f.text("How Machines Learn", f.cx, 690 * s, 52 * s, "text", alpha=f.on(6))
        f.text("code4projects.org", f.cx, 850 * s, 56 * s, "accent", alpha=f.on(6, delay=0.4))


# ------------------------------------------------------------------------------------------- the short (9:16)


def short_hook(f: Frame):
    """1. "The machine learns." Everyone says it, nobody explains it: guess, measure the error, a small step."""
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        f.text("\u201cThe machine", f.cx, 380 * s, 88 * s, alpha=f.on(0))
        f.text("learns.\u201d", f.cx, 490 * s, 88 * s, alpha=f.on(0))
        q = f.on(1, 0.6, easing=pop)
        f.text("?", f.cx, 820 * s, 300 * s * max(q, 0.01), "accent", alpha=q)

    b = phase(f, 2)
    with f.group(alpha=b):
        f.text("How a machine learns", f.cx, 240 * s, 64 * s, alpha=f.on(2))
        spin = f.since(f.cue(2).start, f.cue(2).end - f.cue(2).start, lambda x: x)
        loop(f, f.cx, 700 * s, 280 * s, ["guess", "measure the error", "small step"], 44 * s, f.on(2), spin * 2.99)
        error = 1 - 0.85 * spin
        f.rect(240 * s, 1060 * s, 600 * s, 36 * s, 18 * s, fill="surface", alpha=f.on(2))
        f.rect(240 * s, 1060 * s, 600 * s * error, 36 * s, 18 * s, fill=RED, alpha=f.on(2))
        f.text("error", 200 * s, 1078 * s, 40 * s, RED, "semibold", "right", f.on(2))


def short_line(f: Frame):
    """2. Six apartments; a first line completely wrong, 320 thousand euros off; step after step; 607 thousand."""
    s = f.u
    chart = Chart(f, 190 * s, 330 * s, 790 * s, 600 * s, size=32)
    title(f, "Six apartments", y=180, size=64)
    chart.axes(f.on(0, 0.6), f.on(0, 1.0))
    chart.points(appear=lambda n: f.on(0, 0.4, delay=0.4 + 0.2 * n, easing=pop), r=16)
    if f.t < f.cue(3).start:
        a_, b_, err, _ = stepped(0)
    else:
        a_, b_, err, _ = stepped(f.since(f.cue(3).start + 0.2, f.cue(4).end - f.cue(3).start, lambda x: x))
        settle = f.on(5, 1.0)
        a_, b_, err = f.lerp(a_, FINAL[0], settle), f.lerp(b_, FINAL[1], settle), f.lerp(err, FINAL[2], settle)
    drawn = f.on(1, 0.8)
    chart.errors(a_, b_, f.on(2, 0.6) * (1 - f.on(5, 0.5)))
    chart.fit(a_, b_, "accent" if f.t > f.cue(3).start else RED, drawn, drawn, width=7)
    off = f.on(2, 0.5) * (1 - f.on(5, 0.4))
    error_bar(f, 190 * s, 1120 * s, 700 * s, err, off, size=44)
    unseen = f.on(5, 0.6)
    x8, y8 = chart.at(8, FINAL[0] * 8 + FINAL[1])
    f.line(x8, chart.top + chart.h, x8, y8, "accent4", 5 * s, unseen, f.on(5, 0.8), dash=(10 * s, 8 * s))
    house(f, x8, y8 - 16 * s, 80 * s, "accent4", unseen)
    f.label("8 km: €607,000", f.cx, 1080 * s, 56 * s, "accent4", alpha=f.on(5, 0.5, delay=0.8, easing=pop))


def short_network(f: Frame):
    """3. Neurons instead of the line: one line, almost any shape; layers that find eyes and noses by themselves."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "Artificial neurons", y=200, size=72)
        cx, cy, r = f.cx, 660 * s, 280 * s
        green, orange = ring_points(cx, cy, r)
        for x, y in green:
            f.circle(x, y, 16 * s, fill=GREEN, alpha=f.on(0, 0.4))
        for x, y in orange:
            f.circle(x, y, 16 * s, fill=ORANGE, alpha=f.on(0, 0.4, delay=0.3))
        one = f.on(1, 0.6) * (1 - f.on(2, 0.4))
        f.line(cx - 400 * s, cy + 240 * s, cx + 400 * s, cy - 120 * s, "accent", 7 * s, one, f.on(1, 0.8))
        f.text("1 neuron: 1 line", f.cx, 1080 * s, 56 * s, "accent", alpha=one)
        many = f.on(2, 0.4)
        polygon(f, cx, cy, r * 0.72, 16, "accent", many, f.on(2, 1.2), 5 * s)
        f.text("many: almost any shape", f.cx, 1080 * s, 52 * s, "accent", alpha=many)

    b = phase(f, 3)
    with f.group(alpha=b):
        title(f, "Layers", y=200, size=72)
        tile(f, 2, 1, 390 * s, 300 * s, 300 * s, f.on(3), radius=16 * s)
        xs = [200 * s, 427 * s, 653 * s, 880 * s]
        nodes = network_nodes(f, [3, 4, 4, 2], xs, cy=820, gap=70)
        draw_network(f, nodes, f.on(3, 0.6, delay=0.3), r=20,
                     lit={0: f.on(3, 0.4, delay=0.8), 1: f.on(3, 0.4, delay=1.2), 2: f.on(3, 0.4, delay=1.6),
                          3: f.on(3, 0.4, delay=2.0)})  # fmt: skip
        f.label("eyes and noses", f.cx, 1030 * s, 48 * s, "accent3", alpha=f.on(3, 0.5, delay=1.6, easing=pop))
        f.text("learned, not programmed", f.cx, 1120 * s, 48 * s, "accent", alpha=f.on(4))


def short_words(f: Frame):
    """4. Words become numbers; in a book the answer is the next word: I was born in the year… 1632."""
    s = f.u
    words = [["I", "was", "born"], ["in", "the", "year"]]
    codes = [[12, 57, 803], [9, 4, 911]]
    a = phase(f, 0, 1)
    with f.group(alpha=a):
        title(f, "Words become numbers", y=200, size=68)
        for r_, (row, nums) in enumerate(zip(words, codes)):
            for k, ((x, y, _), code) in enumerate(zip(word_row(f, row, (420 + 320 * r_) * s, 56 * s, 120 * s), nums)):
                f.label(row[k], x, y, 52 * s, "accent2", alpha=f.on(0, 0.4, delay=0.1 * (k + 3 * r_)))
                f.text(str(code), x, y + 130 * s, 56 * s, "accent4", alpha=f.on(0, 0.4, delay=0.6 + 0.1 * (k + 3 * r_)),
                       mono=True)  # fmt: skip

    b = phase(f, 1)
    with f.group(alpha=b):
        title(f, "The answer: the next word", y=200, size=64)
        page = f.on(1, 0.6)
        f.rect(90 * s, 330 * s, 900 * s, 620 * s, 24 * s, fill="#f8fafc", alpha=page)
        f.text("Robinson Crusoe", 150 * s, 400 * s, 40 * s, "#475569", "semibold", "left", page)
        f.text("I was born", 150 * s, 520 * s, 72 * s, "#1e1b4b", "semibold", "left", page)
        f.text("in the year", 150 * s, 630 * s, 72 * s, "#1e1b4b", "semibold", "left", page)
        reveal = f.on(2, 0.5, delay=0.9, easing=pop)
        f.rect(150 * s, 700 * s, 360 * s, 120 * s, 16 * s, fill="#cbd5e1", alpha=page * (1 - reveal))
        f.text("1632", 330 * s, 760 * s, 110 * s, "accent", alpha=reveal)


def short_attention(f: Frame):
    """5. 2017, attention: every word looks at every word; with billions of parameters, an LLM; guess, measure, adjust."""
    s = f.u
    a = phase(f, 0, 2)
    words = ["The", "animal", "didn't", "cross", "the", "street", "because", "it", "was", "tired."]
    with f.group(alpha=a):
        f.text("2017", f.cx, 200 * s, 110 * s, "accent", alpha=f.on(0, easing=pop))
        f.text("attention", f.cx, 310 * s, 60 * s, alpha=f.on(0, delay=0.3))
        links = f.on(1, 0.8)
        top, gap = 400 * s, 72 * s
        for i in range(len(words)):
            for j in range(len(words)):
                strong = (i, j) == (7, 1)
                f.line(380 * s, top + i * gap, 700 * s, top + j * gap, "accent4" if strong else "muted",
                       (6 if strong else 2) * s, links * (1 if strong else 0.25))  # fmt: skip
        for k, word in enumerate(words):
            hi = "accent4" if k in (1, 7) else "text"
            f.text(word, 350 * s, top + k * gap, 44 * s, hi, "semibold", "right", f.on(0, 0.4, delay=0.5))
            f.text(word, 730 * s, top + k * gap, 44 * s, hi, "semibold", "left", f.on(0, 0.4, delay=0.5))

    b = phase(f, 2, 3)
    with f.group(alpha=b):
        pieces = [("Attention", 0.0, "accent4"), ("+ next-word training", 0.8, "accent3"),
                  ("+ billions of parameters", 1.6, "accent2")]  # fmt: skip
        for k, (text, delay, colour) in enumerate(pieces):
            shown = f.on(2, 0.5, delay=delay)
            with f.group(alpha=shown, y=(1 - shown) * 20 * s):
                f.card(110 * s, (260 + 170 * k) * s, 860 * s, 140 * s, text, "", colour, size=52 * s)
        llm = f.on(2, 0.6, delay=2.6, easing=pop)
        f.glow(f.cx, 900 * s, 360 * s, "accent", 0.3 * llm)
        f.text("= Large", f.cx, 860 * s, 80 * s, "accent", alpha=llm)
        f.text("language model", f.cx, 960 * s, 80 * s, "accent", alpha=llm)

    c = phase(f, 3)
    with f.group(alpha=c):
        for k, (word, colour) in enumerate((("Guess.", "accent"), ("Measure.", RED), ("Adjust.", "accent3"))):
            f.text(word, f.cx, (420 + 230 * k) * s, 150 * s, colour, alpha=f.on(3, 0.4, delay=0.9 + 0.45 * k, easing=pop))


# ------------------------------------------------------------------------------------------------ thumbnails


def thumbnail(f: Frame):
    """The long video: the wrong line and the right one through the six apartments; Guess. Measure. Adjust."""
    s = f.u
    chart = Chart(f, 150 * s, 200 * s, 760 * s, 640 * s)
    f.line(chart.left, chart.top + chart.h, chart.left + chart.w, chart.top + chart.h, "muted", 5 * s)
    f.line(chart.left, chart.top + chart.h, chart.left, chart.top, "muted", 5 * s)
    chart.fit(10, 300, RED, 0.9, width=10)
    f.glow(*chart.at(11, 500), 420 * s, "accent", 0.25)
    chart.fit(*FINAL[:2], "accent", width=12)
    chart.points(r=22)
    for k, (word, colour) in enumerate((("Guess.", "text"), ("Measure.", RED), ("Adjust.", "accent"))):
        f.text(word, 1060 * s, (230 + 200 * k) * s, 170 * s, colour, "bold", "left")


def short_thumbnail(f: Frame):
    """The short: the same chart, larger, and the three words under it, above the bottom fifth."""
    s = f.u
    chart = Chart(f, 140 * s, 220 * s, 800 * s, 640 * s)
    f.line(chart.left, chart.top + chart.h, chart.left + chart.w, chart.top + chart.h, "muted", 5 * s)
    f.line(chart.left, chart.top + chart.h, chart.left, chart.top, "muted", 5 * s)
    chart.fit(10, 300, RED, 0.9, width=10)
    f.glow(*chart.at(11, 500), 420 * s, "accent", 0.25)
    chart.fit(*FINAL[:2], "accent", width=12)
    chart.points(r=24)
    for k, (word, colour) in enumerate((("Guess.", "text"), ("Measure.", RED), ("Adjust.", "accent"))):
        f.text(word, f.cx, (1040 + 170 * k) * s, 160 * s, colour)


THUMBNAIL = {"long": thumbnail, "short": short_thumbnail}

SCENES = {
    "long": {
        1: learning,
        2: rules,
        3: line_learns,
        4: dog_or_muffin,
        5: neurons,
        6: text_numbers,
        7: attention,
        8: recap,
    },
    "short": {1: short_hook, 2: short_line, 3: short_network, 4: short_words, 5: short_attention},
}
