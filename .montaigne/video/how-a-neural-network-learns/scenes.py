"""
The scenes of "How a Neural Network Learns", drawn with video_kit: one function per scene of script.md.

The long version's sizes are written for 1920×1080, the short's for 1080×1920, and multiplied by f.u. Each scene is
cut in phases, one per group of spoken lines (phase()). The digit, the ten outputs, the landscape and the training run
are the post's own data (prepare.py). Illustrative: the bars of the next words, the failed project, the drawn networks.
"""

import json
import math
import re
from functools import lru_cache
from pathlib import Path

import skia
from video_kit import Frame, clamp, ease, ease_out, pop

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = json.loads((HERE / "data.json").read_text())
DIGIT, RUN = DATA["digit"], DATA["outputs"]
FIRST = RUN[0]  # the untrained network's answer to the 3
PENALTIES = [0.01, 0.11, 0.20, 0.76, 0.69, 0.13, 0.03, 0.33, 0.15, 0.56]  # as in the post, from the unrounded outputs
CORNER = [0.40, 0.80, 0.80, 0.92, 0.99, 0.00, 0.00, 0.16, 0.76, 0.99, 0.00, 0.04, 0.84, 1.00, 0.99, 0.48, 0.84, 0.99, 0.99,
          0.99, 0.99, 1.00, 0.99, 1.00, 0.59]  # fmt: skip  # the 5 × 5 pixels the post zooms in on
GREEN, RED, BLAME, INK, PAPER = "#4ade80", "#f87171", "#fb923c", "#0c1016", "#f8fafc"
# the steps written under each snapshot of the post's animation; one pass is 6,000 steps
STEPS = [0, 1, 2, 3, 4, 5, 6, 7, 9, 12, 15, 18, 23, 28, 35, 44, 55, 69, 87, 108, 135, 169, 211, 264, 330, 413, 516, 645,
         806, 1007, 1259, 1574, 1967, 2458, 3073, 3841, 4800, 6000, 12000, 18000, 30000, 60000, 120000, 180000]  # fmt: skip
SENTENCE = ["I", "was", "born", "in", "the", "year", "1632,", "in", "the", "city", "of", "York,", "of", "a", "good", "family"]


# ------------------------------------------------------------------------------------------------ helpers


def phase(f: Frame, first: int, after: int | None = None) -> float:
    """1 while lines first … after-1 are said (after: the line that starts the next phase), fading in and out."""
    start = -1.0 if first == 0 else f.cue(first).start - 0.25
    end = f.duration + 1 if after is None else f.cue(after).start - 0.05
    return f.during(start, end, 0.35)


def title(f: Frame, value, alpha=1.0, y=110, colour="text", size=58):
    f.text(value, f.cx, y * f.u, size * f.u, colour, alpha=alpha)


def linear(x):
    return clamp(x)


def across(f: Frame, first, last, delay=0.0, early=0.0):
    """0 to 1 at a steady pace from the start of a line to the end of another."""
    start = f.cue(first).start + delay
    return f.since(start, f.cue(last).end - early - start, linear)


def three(f: Frame, x, y, size, alpha=1.0, frame="border"):
    """The post's handwritten 3, pixel by pixel, on its paper."""
    if alpha <= 0:
        return
    f.rect(x, y, size, size, size * 0.03, fill=PAPER, alpha=alpha)
    cell = size / 28
    for k, ink in enumerate(DIGIT):
        if ink > 0.02:
            f.rect(x + k % 28 * cell, y + k // 28 * cell, cell + 0.6, cell + 0.6, 0, fill="#111827", alpha=ink * alpha)
    f.rect(x, y, size, size, size * 0.03, stroke=frame, width=4 * f.u, alpha=alpha)


@lru_cache(maxsize=4)
def sheet(name):
    return skia.Image.open(str(HERE / name)).makeRasterImage()


def sprite(f: Frame, name, box, x, y, w, h, alpha=1.0, radius=0.0):
    if alpha <= 0:
        return
    paint = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(round(255 * clamp(alpha)), 255, 255, 255))
    f.canvas.save()
    f.canvas.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), radius, radius), True)
    f.canvas.drawImageRect(sheet(name), skia.Rect.MakeXYWH(*box), skia.Rect.MakeXYWH(x, y, w, h),
                           skia.SamplingOptions(skia.CubicResampler.Mitchell()), paint)  # fmt: skip
    f.canvas.restore()


def edges(f: Frame, left, right, colour, width, alpha):
    if alpha <= 0:
        return
    path = skia.Path()
    for a in left:
        for b in right:
            path.moveTo(*a)
            path.lineTo(*b)
    f.canvas.drawPath(path, f._paint(colour, alpha, width))


def layer(x, n, cy, gap):
    return [(x, cy + (i - (n - 1) / 2) * gap) for i in range(n)]


def glow_of(k, n):
    """A neuron's brightness, the same in every frame (illustrative)."""
    v = math.sin(k * 12.9898 + n * 78.233) * 43758.5453
    return 0.15 + 0.8 * (v - math.floor(v))


def net(f: Frame, layers, alpha=1.0, r=16, shown=None, wired=1.0, back=0.0, lit=None, colour="accent2"):
    """Layers of neurons joined by every connection; back (0 to 1) is the blame, from the last layer to the first.

    shown: each layer's alpha; lit: a layer's index → the brightness of its neurons.
    """
    s = f.u
    shown = shown or [1.0] * len(layers)
    gaps = len(layers) - 1
    for k, (a, b) in enumerate(zip(layers, layers[1:])):
        both = alpha * min(shown[k], shown[k + 1]) * wired
        edges(f, a, b, "muted", 1.4 * s, 0.22 * both)
        reach = clamp(back * gaps - (gaps - 1 - k))  # the last gap first
        if reach > 0:
            ends = [[(f.lerp(q[0], p[0], reach), f.lerp(q[1], p[1], reach)) for p in a] for q in b]
            path = skia.Path()
            for q, targets in zip(b, ends):
                for n, t in enumerate(targets):
                    if (n + round(q[1])) % 2 == 0:
                        path.moveTo(*q)
                        path.lineTo(*t)
            f.canvas.drawPath(path, f._paint(BLAME, 0.55 * both, 2.4 * s))
    for k, nodes in enumerate(layers):
        blamed = back > 0 and back * gaps >= gaps - k - 0.02
        for n, (x, y) in enumerate(nodes):
            a = alpha * shown[k]
            f.circle(x, y, r * s, fill=INK, alpha=a)
            value = (lit or {}).get(k)
            f.circle(x, y, r * s, fill=colour, alpha=a * (value[n] if value else glow_of(k, n)))
            f.circle(x, y, r * s, stroke=BLAME if blamed else colour, width=3 * s, alpha=a)


def triangle(f: Frame, x, y, size, up, alpha=1.0):
    d = -1 if up else 1
    f.path([(x - size, y - d * size * 0.7), (x + size, y - d * size * 0.7), (x, y + d * size)], None, 0, alpha,
           close=True, fill=GREEN if up else RED)  # fmt: skip


def check(f: Frame, x, y, size, alpha=1.0):
    f.path([(x - size * 0.5, y), (x - size * 0.15, y + size * 0.35), (x + size * 0.5, y - size * 0.4)], GREEN, size * 0.16, alpha)


def cross(f: Frame, x, y, size, alpha=1.0):
    h = size * 0.4
    f.line(x - h, y - h, x + h, y + h, RED, size * 0.15, alpha)
    f.line(x + h, y - h, x - h, y + h, RED, size * 0.15, alpha)


def bar(f: Frame, x, y, w, h, value, colour, alpha=1.0):
    f.rect(x, y - h / 2, w, h, h / 2, fill="surface", alpha=alpha)
    f.rect(x, y - h / 2, max(h * 0.5, w * value), h, h / 2, fill=colour, alpha=alpha)


def book(f: Frame, x, y, w, h, colour="accent2", alpha=1.0):
    f.rect(x, y, w, h, 6 * f.u, fill=colour, alpha=alpha)
    f.rect(x + w * 0.12, y, w * 0.06, h, 0, fill=INK, alpha=alpha * 0.35)


def number(k):
    v = math.sin(k * 12.9898) * 43758.5453
    return f"{(v - math.floor(v)) * 2 - 1:+.2f}"


@lru_cache(maxsize=1)
def valley():
    """The post's 3D landscape (its faces and its grid) and the path of the ball, from the figure's SVG."""
    svg = (ROOT / "assets/img/how-a-neural-network-learns-valley.svg").read_text()
    points = lambda text: [tuple(map(float, p.split(","))) for p in text.split()]  # noqa: E731
    faces = [(points(p), c) for p, c in re.findall(r'<polygon points="([^"]+)" fill="(#\w+)"', svg)]
    dashed = re.search(r'<polyline points="([^"]+)"[^>]*stroke-dasharray', svg)
    recorder = skia.PictureRecorder()
    canvas = recorder.beginRecording(760, 460)
    for shape, colour in faces:
        path = skia.Path()
        path.addPoly([skia.Point(*p) for p in shape], True)
        rgb = [int(colour[i : i + 2], 16) for i in (1, 3, 5)]
        canvas.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.ColorSetRGB(*rgb)))
        canvas.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(60, 255, 255, 255),
                                         Style=skia.Paint.kStroke_Style, StrokeWidth=0.4))  # fmt: skip
    return recorder.finishRecordingAsPicture(), points(dashed.group(1))


# ------------------------------------------------------------------------------------------- the long video


def blame(f: Frame):
    """1. A 3 goes in, a 4 comes out; which of the numbers inside is to blame?; the word; where the episode stands."""
    s = f.u
    layers = [layer(x * s, n, 500 * s, g * s) for x, n, g in ((640, 9, 70), (860, 11, 58), (1080, 11, 58), (1300, 10, 62))]
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        three(f, 180 * s, 350 * s, 300 * s, f.on(0))
        f.arrow(500 * s, 500 * s, 590 * s, 500 * s, "muted", 6 * s, f.on(0))
        back = f.on(2, 1.6, easing=linear) if f.t > f.cue(2).start else 0
        net(f, layers, f.on(0), back=0.99 * back)
        f.arrow(1350 * s, 500 * s, 1450 * s, 500 * s, "muted", 6 * s, f.on(0, delay=1.6))
        wrong = f.on(0, 0.5, delay=2.4, easing=pop)
        f.text("4", 1590 * s, 500 * s, max(1, 260 * wrong) * s, RED, alpha=min(1, wrong))
        for k in range(24):  # numbers between the layers
            x, y = (750 + 220 * (k % 3)) * s, (180 + 90 * (k // 3)) * s
            f.text(number(k + 7), x, y, 28 * s, "accent4", "semibold", alpha=0.95 * f.on(1, 0.3, delay=0.05 * k) * (1 - f.on(2)), mono=True)
        f.text("thousands of numbers", 970 * s, 930 * s, 46 * s, "accent4", alpha=f.on(1) * (1 - f.on(1, 0.4, delay=2.3)))
        f.text("in a language model: billions", 970 * s, 930 * s, 46 * s, "accent4", alpha=f.on(1, 0.4, delay=2.6) * (1 - f.on(2)))
        f.text("Which ones are to blame?", 970 * s, 930 * s, 54 * s, BLAME, alpha=f.on(2))

    b = phase(f, 3, 6)
    with f.group(alpha=b):
        f.text("backpropagation", f.cx, 330 * s, 150 * s, "text", alpha=f.on(4, 0.6, delay=1.2))
        small = [layer(x * s, n, 660 * s, 52 * s) for x, n in ((600, 6), (840, 7), (1080, 7), (1320, 5))]
        net(f, small, f.on(3), back=0.99 * f.since(f.cue(4).start + 2.0, 3.5, linear), r=15)
        f.text("sharing the blame", f.cx, 930 * s, 62 * s, BLAME, alpha=f.on(5))

    c = phase(f, 6)
    with f.group(alpha=c):
        rows = [("2", "How Machines Learn", "muted"), ("3", "How a Neural Network Learns", "accent"),
                ("4", "What a Large Language Model Is", "muted")]  # fmt: skip
        for k, (n, name, colour) in enumerate(rows):
            y, shown = (300 + 190 * k) * s, f.on(6, 0.5, delay=0.35 * k)
            here = k == 1
            f.rect(420 * s, y - 70 * s, 1080 * s, 140 * s, 24 * s, fill="surface", stroke=colour if here else "border",
                   width=(6 if here else 2) * s, alpha=shown)  # fmt: skip
            f.text(n, 500 * s, y, 64 * s, colour, alpha=shown)
            f.text(name, 580 * s, y, 50 * s, "text" if here else "muted", "bold", "left", shown)
        f.label("optional deep dive", 790 * s, 900 * s, 44 * s, "accent", alpha=f.on(7))
        f.label("no formulas", 1200 * s, 900 * s, 44 * s, "accent3", alpha=f.on(7, delay=1.4))


def pixels(f: Frame):
    """2. The 3 is a grid of 28 × 28 pixels, each one a number; the network sees 784 numbers."""
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        x, y, size = 220 * s, 210 * s, 660 * s
        three(f, x, y, size, f.on(0))
        grid, cell = f.on(1, 0.8), size / 28
        for k in range(1, 28):
            f.line(x + k * cell, y, x + k * cell, y + size, "#94a3b8", 1 * s, 0.6 * grid)
            f.line(x, y + k * cell, x + size, y + k * cell, "#94a3b8", 1 * s, 0.6 * grid)
        f.text("28 pixels", x + size / 2, y + size + 50 * s, 42 * s, "accent2", alpha=f.on(1, delay=1.6))
        with f.group(x=x - 50 * s, y=y + size / 2, rotate=-90):
            f.text("28 pixels", 0, 0, 42 * s, "accent2", alpha=f.on(1, delay=2.3))
        zoom = f.on(2)
        f.rect(x + 11 * cell, y + 8 * cell, 5 * cell, 5 * cell, 4 * s, stroke=BLAME, width=6 * s, alpha=zoom)
        f.arrow(x + 16.5 * cell, y + 10.5 * cell, 1070 * s, 470 * s, BLAME, 5 * s, zoom, zoom)
        for r in range(5):
            for c in range(5):
                ink = CORNER[r * 5 + c]
                shade = round(255 - 224 * ink)
                shown = f.on(2, 0.3, delay=0.5 + 0.05 * (r * 5 + c))
                bx, by = (1100 + 122 * c) * s, (210 + 122 * r) * s
                f.rect(bx, by, 114 * s, 114 * s, 10 * s, fill=f"#{shade:02x}{shade:02x}{shade:02x}", alpha=shown)
                f.text(f"{ink:.2f}", bx + 57 * s, by + 57 * s, 34 * s, "#ffffff" if ink > 0.45 else "#111827", "semibold",
                       alpha=shown, mono=True)  # fmt: skip
        f.label("0 = white", 1240 * s, 905 * s, 44 * s, "text", alpha=f.on(3))
        f.label("1 = black", 1560 * s, 905 * s, 44 * s, "text", alpha=f.on(3, delay=1.1))

    b = phase(f, 4)
    with f.group(alpha=b):
        three(f, 150 * s, 330 * s, 340 * s, f.on(4) * (1 - 0.75 * f.on(4, 0.8, delay=1.6)))
        f.arrow(530 * s, 500 * s, 640 * s, 500 * s, "muted", 6 * s, f.on(4, delay=1.6), f.on(4, delay=1.6))
        for k in range(98):  # an eighth of the pixels, in the order of the image
            ink = DIGIT[28 * 5 + 5 + k * 5]
            f.text(f"{ink:.2f}", (690 + 88 * (k % 7)) * s, (225 + 41 * (k // 7)) * s, 30 * s, "accent4" if ink > 0.3 else "muted",
                   "semibold", "left", f.on(4, 0.3, delay=1.8 + 0.015 * k), mono=True)  # fmt: skip
        f.text("784 numbers", 990 * s, 870 * s, 72 * s, "accent4", alpha=f.on(4, delay=3.0))
        f.arrow(1340 * s, 500 * s, 1450 * s, 500 * s, "muted", 6 * s, f.on(5), f.on(5))
        for d in range(10):
            f.circle(1540 * s, (190 + 70 * d) * s, 28 * s, stroke="accent2", width=4 * s, alpha=f.on(5, 0.3, delay=0.08 * d))
            f.text(str(d), 1610 * s, (190 + 70 * d) * s, 44 * s, "text", alpha=f.on(5, 0.3, delay=0.08 * d))
        f.text("which digit?", 1580 * s, 910 * s, 46 * s, "accent2", alpha=f.on(5, delay=1.0))


def network(f: Frame):
    """3. The network layer by layer: 784 pixels, ten answers, two hidden layers; the 13,002 numbers, random at first."""
    s = f.u
    xs = (560, 830, 1100, 1370)
    layers = [layer(x * s, n, 560 * s, g * s) for x, n, g in zip(xs, (13, 16, 16, 10), (54, 44, 44, 70))]
    shown = [f.on(1), f.on(3, delay=0.2), f.on(3, delay=0.7), f.on(2)]
    best = {3: [0.1 + 0.9 * (k == 3) * f.on(2, delay=2.8) for k in range(10)]}
    three(f, 130 * s, 440 * s, 240 * s, f.on(0))
    f.arrow(395 * s, 560 * s, 510 * s, 560 * s, "muted", 6 * s, f.on(1), f.on(1))
    net(f, layers, 1.0, r=15, shown=shown, wired=f.on(4), lit=best)
    for x, count, name, alpha in zip(xs, ("784", "16", "16", "10"), ("pixels", "hidden", "hidden", "digits"), shown):
        f.text(count, x * s, 105 * s, 56 * s, "text", alpha=alpha)
        f.text(name, x * s, 158 * s, 32 * s, "muted", "semibold", alpha=alpha)
    for d in range(10):
        win = d == 3 and f.t > f.cue(2).start + 2.8
        f.text(str(d), 1420 * s, (245 + 70 * d) * s, 42 * s, GREEN if win else "text", align="left", alpha=shown[3])
    f.text("the answer", 1470 * s, 455 * s, 36 * s, GREEN, "semibold", "left", f.on(2, delay=3.2) * (1 - f.on(4)))
    f.label("weights", 965 * s, 985 * s, 40 * s, "accent4", alpha=f.on(4))
    f.label("biases", 1190 * s, 985 * s, 40 * s, "accent4", alpha=f.on(4, delay=1.9))
    count = f.on(5, 1.6, delay=0.4, easing=ease_out)
    f.text(f"{round(13002 * count):,}", 1685 * s, 480 * s, 92 * s, "accent4", alpha=f.on(5))
    f.text("numbers to find", 1685 * s, 560 * s, 38 * s, "muted", "semibold", alpha=f.on(5))
    turn = int(f.t * 7)
    for k in range(4):
        f.text(number(k * 31 + turn), 1685 * s, (660 + 58 * k) * s, 40 * s, "accent4", "semibold", alpha=f.on(7), mono=True)
    f.text("random", 1685 * s, 910 * s, 44 * s, RED, alpha=f.on(7))


def cost(f: Frame):
    """4. The first guess against the right answer: two gaps worked out, then all of them; their squares add up to 2.96."""
    s = f.u
    three(f, 110 * s, 200 * s, 260 * s, f.on(0))
    f.text("says", 240 * s, 540 * s, 40 * s, "muted", "semibold", alpha=f.on(1))
    f.text("4", 240 * s, 640 * s, 150 * s, RED, alpha=f.on(1))
    f.text("the network says", 780 * s, 110 * s, 36 * s, "muted", "semibold", alpha=f.on(1))
    f.text("it should say", 1230 * s, 110 * s, 36 * s, GREEN, "semibold", alpha=f.on(2))
    f.text("gap", 1470 * s, 110 * s, 36 * s, "accent", "semibold", alpha=f.on(4))
    f.text("gap × gap", 1710 * s, 110 * s, 36 * s, RED, "semibold", alpha=f.on(7))
    examples = {0: (5, 6, 7), 3: (8, 9, 10)}  # the digit: the lines that read its row, find its gap, and square it
    others = f.on(13)
    for d, value in enumerate(FIRST):
        y, right = (185 + 68 * d) * s, 1.0 if d == 3 else 0.0
        dim = 1.0  # while an example is worked out, the other rows step back
        for digit, (read, _, _) in examples.items():
            if d != digit:
                dim -= 0.75 * f.on(read) * (1 - f.on(8 if digit == 0 else 11))
        dim = max(0.25, dim)
        shown = f.on(1, 0.4, delay=0.06 * d) * dim
        focus = (d == 4 and f.t < f.cue(1).start + 2.9) or d == 3
        colour = RED if d == 4 else GREEN if d == 3 else "border"
        if d in examples:
            read, find, square = examples[d]
            active = f.on(read) * (1 - f.on(8 if d == 0 else 11))
            f.rect(430 * s, y - 33 * s, 1410 * s, 66 * s, 16 * s, stroke="accent", width=4 * s, alpha=active)
            gap_on, square_on = f.on(find, delay=0.6), f.on(square, delay=1.6)
        else:
            gap_on = f.on(13, 0.3, delay=0.4 + 0.08 * d) * others
            square_on = f.on(13, 0.3, delay=0.9 + 0.08 * d) * others
        gap = abs(right - value)
        f.text(str(d), 480 * s, y, 46 * s, colour if focus else "text", alpha=shown)
        bar(f, 530 * s, y, 480 * s, 38 * s, value * f.on(1, 0.8, delay=0.06 * d), colour, shown)
        f.text(f"{value:.2f}", 1080 * s, y, 40 * s, colour if focus else "muted", "semibold", alpha=shown, mono=True)
        f.text(f"{right:.0f}", 1230 * s, y, 48 * s, GREEN if right else "muted",
               alpha=f.on(3, 0.3, delay=0 if right else 0.9 + 0.05 * d) * dim)  # fmt: skip
        f.text(f"{gap:.2f}", 1470 * s, y, 42 * s, "accent", "semibold", alpha=gap_on * dim, mono=True)
        f.text(f"{PENALTIES[d]:.2f}", 1710 * s, y, 42 * s, RED, "semibold", alpha=square_on * dim, mono=True)

    def worked(digit, subtraction, multiplication, lines, until):
        """One example, large, under the table: the gap, then the gap times itself."""
        read, find, square = lines
        gone = 1 - f.on(until, 0.4)
        f.text(digit, 480 * s, 940 * s, 80 * s, "text", alpha=f.on(read) * gone)
        f.text("gap", 800 * s, 885 * s, 32 * s, "muted", "semibold", alpha=f.on(find) * gone)
        f.text(subtraction, 800 * s, 950 * s, 54 * s, "accent", "semibold", alpha=f.on(find) * gone, mono=True)
        f.arrow(1065 * s, 950 * s, 1145 * s, 950 * s, "muted", 6 * s, f.on(square), f.on(square) * gone, head=22 * s)
        f.text("gap × gap", 1465 * s, 885 * s, 32 * s, "muted", "semibold", alpha=f.on(square) * gone)
        f.text(multiplication, 1465 * s, 950 * s, 54 * s, RED, "semibold", alpha=f.on(square) * gone, mono=True)

    worked("0", "0.10 − 0 = 0.10", "0.10 × 0.10 = 0.01", (5, 6, 7), 8)
    worked("3", "1 − 0.13 = 0.87", "0.87 × 0.87 = 0.76", (8, 9, 10), 11)
    why = 1 - f.on(13, 0.4)
    f.label("gap 0.10 costs 0.01", 700 * s, 930 * s, 42 * s, "accent2", alpha=f.on(11, delay=1.0) * why)
    f.label("gap 0.87 costs 0.76", 1190 * s, 930 * s, 42 * s, RED, alpha=f.on(11, delay=0.6) * why)
    f.label("never negative", 1620 * s, 930 * s, 42 * s, GREEN, alpha=f.on(12, delay=0.8) * why)
    total = f.on(14, delay=1.6)
    f.line(1610 * s, 842 * s, 1810 * s, 842 * s, RED, 4 * s, f.on(13, delay=2.4))
    f.text("cost", 1500 * s, 910 * s, 60 * s, "text", alpha=f.on(14, delay=1.0))
    f.text("2.96", 1710 * s, 910 * s, 88 * s, RED, alpha=total)
    f.text("numbers rounded to two decimals", 1600 * s, 995 * s, 28 * s, "muted", "regular", alpha=total)
    f.text("a perfect answer: 0", 780 * s, 910 * s, 46 * s, GREEN, alpha=f.on(15))
    drop = f.on(16, 1.2)
    f.arrow(1860 * s, 740 * s, 1860 * s, 930 * s, GREEN, 10 * s, drop, drop, head=36 * s)


def downhill(f: Frame):
    """5. The landscape of the cost and the ball; 13,002 directions; one by one never ends; all at once, backward."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        picture, track = valley()
        zoom = 1.85 * s
        ox, oy = 100 * s, 95 * s
        f.canvas.save()
        f.canvas.saveLayerAlpha(None, round(255 * f.on(0)))
        f.canvas.translate(ox, oy)
        f.canvas.scale(zoom, zoom)
        f.canvas.drawPicture(picture)
        f.canvas.restore()
        f.canvas.restore()
        path = [(ox + px * zoom, oy + py * zoom) for px, py in track]
        go = f.since(f.cue(0).start + 0.8, 3.4) * (len(path) - 1)
        k = min(int(go), len(path) - 2)
        ball = (f.lerp(path[k][0], path[k + 1][0], go - k), f.lerp(path[k][1], path[k + 1][1], go - k))
        f.path([*path[: k + 1], ball], "#ffffff", 5 * s, f.on(0), dash=(14 * s, 10 * s))
        f.circle(*ball, 20 * s, fill="#ffffff", stroke=INK, width=4 * s, alpha=f.on(0))
        f.text("the cost is the height", 420 * s, 900 * s, 38 * s, "muted", "semibold", alpha=f.on(0))
        two = 1 - f.on(1, 0.4)
        f.text("2", 1530 * s, 330 * s, 150 * s, "accent2", alpha=f.on(0) * two)
        f.text("13,002", 1530 * s, 330 * s, 130 * s, "accent4", alpha=f.on(1, delay=0.4))
        f.text("directions", 1530 * s, 440 * s, 48 * s, "text", alpha=f.on(0))
        for n, (up, much) in enumerate(((True, 0.9), (False, 0.35), (False, 1.0), (True, 0.2))):  # illustrative
            y, shown = (570 + 90 * n) * s, f.on(2, 0.4, delay=0.3 * n)
            f.text(f"number {n + 1}", 1490 * s, y, 38 * s, "muted", "semibold", "right", shown)
            triangle(f, 1550 * s, y, 20 * s, up, shown)
            f.rect(1600 * s, y - 13 * s, 220 * much * s, 26 * s, 13 * s, fill=GREEN if up else RED, alpha=shown)
        f.text("up or down, and how much?", 1530 * s, 930 * s, 38 * s, "text", alpha=f.on(2))

    b = phase(f, 3, 7)
    with f.group(alpha=b):
        title(f, "One by one?", f.on(3), size=68)
        turning = f.t > f.cue(4).start
        done = f.on(5, 2.4, easing=ease) if f.t > f.cue(5).start else 0
        now = int((f.t - f.cue(4).start) / 1.7) if turning else 0
        for k in range(8):
            x = (330 + 180 * k) * s
            shown = f.on(3, 0.3, delay=0.08 * k)
            on = turning and k == now
            angle = 2.4 + glow_of(k, 5) * 4 + (0.6 * f.since(f.cue(4).start + 1.7 * k, 0.6) if turning else 0)
            f.circle(x, 340 * s, 62 * s, fill="surface", stroke=BLAME if on else "border", width=5 * s, alpha=shown)
            f.line(x, 340 * s, x + 44 * s * math.cos(angle), 340 * s + 44 * s * math.sin(angle), "text", 8 * s, shown)
        f.text("nudge one", 480 * s, 530 * s, 46 * s, BLAME, alpha=f.on(4))
        f.arrow(620 * s, 530 * s, 720 * s, 530 * s, "muted", 5 * s, f.on(4, delay=1.0))
        f.text("run all the images", 960 * s, 530 * s, 46 * s, "text", alpha=f.on(4, delay=1.0))
        f.arrow(1200 * s, 530 * s, 1300 * s, 530 * s, "muted", 5 * s, f.on(4, delay=3.2))
        f.text("cost down?", 1450 * s, 530 * s, 46 * s, "accent3", alpha=f.on(4, delay=3.2))
        f.text(f"{round(13002 * done):,}", f.cx, 710 * s, 150 * s, "accent4", alpha=f.on(5))
        f.text("full runs, for one step", f.cx, 830 * s, 50 * s, "text", alpha=f.on(5, delay=0.8))
        f.text("with billions of numbers: never", f.cx, 940 * s, 54 * s, RED, alpha=f.on(6))

    c = phase(f, 7)
    with f.group(alpha=c):
        f.text("all the directions at once", f.cx, 170 * s, 74 * s, "text", alpha=f.on(7, delay=0.8))
        layers = [layer(x * s, n, 560 * s, 58 * s) for x, n in ((520, 9), (810, 10), (1100, 10), (1390, 8))]
        net(f, layers, f.on(7), back=0.99 * across(f, 7, 8, delay=0.8))
        go = f.on(8, 1.8)
        f.arrow(1390 * s, 935 * s, 520 * s, 935 * s, BLAME, 10 * s, go, go, head=40 * s)
        f.text("one trip backward", f.cx, 1000 * s, 46 * s, BLAME, alpha=f.on(8))


def share(f: Frame):
    """6. A failed project traced back to its teams; the ten outputs and the push each one gets."""
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        project = (1500, 520)
        teams = [(980, 270, "Team A", 3), (980, 520, "Team B", 16), (980, 770, "Team C", 5)]
        before = [(430, 395, "Supplier 1", 13), (430, 645, "Supplier 2", 4)]
        for x, y, _, _ in teams:
            f.line((x + 140) * s, y * s, (project[0] - 160) * s, project[1] * s, "border", 4 * s, f.on(0))
            for bx, by, _, _ in before:
                f.line((bx + 150) * s, by * s, (x - 140) * s, y * s, "border", 4 * s, f.on(0))
        for x, y, _, w in teams:
            go = f.on(2, 1.4, delay=0.5)
            f.line((project[0] - 160) * s, project[1] * s, (x + 140) * s, y * s, BLAME, w * s, go, go)
        for x, y, _, w in before:
            go = f.on(3, 1.4, delay=1.8)
            f.line((980 - 140) * s, 520 * s, (x + 150) * s, y * s, BLAME, w * s, go, go)
        for x, y, name, w in teams + before:
            guilty = f.on(3, delay=0.4 if x > 900 else 2.8) if w > 10 else 0
            f.rect((x - 140) * s, (y - 60) * s, 290 * s, 120 * s, 18 * s, fill="surface", stroke="border", width=3 * s, alpha=f.on(0))
            f.rect((x - 140) * s, (y - 60) * s, 290 * s, 120 * s, 18 * s, stroke=BLAME, width=7 * s, alpha=guilty)
            f.text(name, (x + 5) * s, y * s, 42 * s, "text", "semibold", alpha=f.on(0))
        f.rect((project[0] - 160) * s, 430 * s, 360 * s, 180 * s, 24 * s, fill="surface", stroke=RED, width=7 * s, alpha=f.on(0))
        f.text("Project", 1520 * s, 490 * s, 50 * s, "text", alpha=f.on(0))
        f.text("failed", 1520 * s, 555 * s, 46 * s, RED, alpha=f.on(0, delay=0.8))
        f.text("not everyone equally", f.cx, 950 * s, 54 * s, BLAME, alpha=f.on(1, delay=0.8))

    b = phase(f, 4)
    with f.group(alpha=b):
        three(f, 160 * s, 400 * s, 280 * s, f.on(4))
        f.text("darker", 1090 * s, 100 * s, 42 * s, RED, alpha=f.on(5))
        f.text("brighter", 1510 * s, 100 * s, 42 * s, GREEN, alpha=f.on(5))
        f.line(1300 * s, 150 * s, 1300 * s, 960 * s, "border", 4 * s, f.on(4))
        for d, value in enumerate(FIRST):
            y, right = (195 + 80 * d) * s, d == 3
            line = {3: 5, 4: 6, 0: 7}.get(d, 7)
            shown = f.on(4, 0.3, delay=0.05 * d)
            focus = {5: d == 3, 6: d == 4, 7: d == 0}.get(f.current, True)
            dim = 1.0 if focus else 0.4
            f.text(str(d), 560 * s, y, 48 * s, GREEN if right else "text", alpha=shown * dim)
            f.circle(650 * s, y, 30 * s, fill="accent2", alpha=shown * value * dim)
            f.circle(650 * s, y, 30 * s, stroke="accent2", width=4 * s, alpha=shown * dim)
            f.text(f"{value:.2f}", 780 * s, y, 42 * s, "muted", "semibold", alpha=shown * dim, mono=True)
            go = f.on(line, 0.7, delay=0.5 if line == 7 and d else 0)
            size = (1 - value if right else value) * 400
            f.arrow(1300 * s, y, (1300 + (size if right else -size)) * s, y, GREEN if right else RED, 12 * s, go * dim, go,
                    head=min(38, max(16, size * 0.4)) * s)  # fmt: skip


def wishes(f: Frame):
    """7. Three ways to make the 3 brighter: its bias, its weights, the layer before; the wishes go back, layer by layer."""
    s = f.u
    a = phase(f, 0, 7)
    with f.group(alpha=a):
        bright = [0.95, 0.85, 0.3, 0.08, 0.6]
        ys = [240, 400, 560, 720, 880]
        out = (1060 * s, 560 * s)
        weights, prev, wish = f.on(2), f.on(4), f.on(6)
        for v, y in zip(bright, ys):
            f.line(600 * s, y * s, *out, "muted", 4 * s, 0.6 * f.on(0))
            f.line(600 * s, y * s, *out, BLAME, (3 + 20 * v) * s, weights * (1 - 0.75 * prev) * f.on(0))
        for k, (v, y) in enumerate(zip(bright, ys)):
            for py in (320, 560, 800):
                f.line(250 * s, py * s, 600 * s, y * s, "muted", 3 * s, 0.35 * f.on(5))
                go = f.on(6, 1.2, delay=0.6)
                f.line(600 * s, y * s, 250 * s, py * s, BLAME, 4 * s, 0.7 * go, go)
            f.circle(600 * s, y * s, 48 * s, fill=INK, alpha=f.on(0))
            f.circle(600 * s, y * s, 48 * s, fill="accent2", alpha=v * f.on(0))
            f.circle(600 * s, y * s, 48 * s, stroke="accent2", width=5 * s, alpha=f.on(0))
            triangle(f, 510 * s, y * s, 24 * s, k % 2 == 0, prev)
        f.circle(600 * s, 720 * s, 74 * s, stroke="text", width=5 * s, alpha=f.on(3) * (1 - prev), dash=(12 * s, 10 * s))
        f.text("dark: almost nothing", 600 * s, 975 * s, 38 * s, "text", "semibold", alpha=f.on(3) * (1 - prev))
        for py in (320, 560, 800):
            f.circle(250 * s, py * s, 40 * s, fill="surface", stroke="accent2", width=5 * s, alpha=f.on(5))
        f.text("a wish, sent backward", 425 * s, 975 * s, 42 * s, BLAME, alpha=wish)
        f.glow(*out, 190 * s, GREEN, 0.35 * f.on(0))
        level = 0.13 + 0.2 * f.on(1) + 0.3 * f.on(2, delay=1.0)
        f.circle(*out, 78 * s, fill=INK, alpha=f.on(0))
        f.circle(*out, 78 * s, fill=GREEN, alpha=level * f.on(0))
        f.circle(*out, 78 * s, stroke=GREEN, width=7 * s, alpha=f.on(0))
        f.text("3", *out, 84 * s, "text", alpha=f.on(0))
        ways = [(1, "its bias"), (2, "its weights"), (4, "the layer before")]
        for k, (line, name) in enumerate(ways):
            y, on = (380 + 180 * k) * s, f.on(line)
            f.circle(1330 * s, y, 42 * s, fill=BLAME, alpha=0.25 + 0.75 * on if f.on(0, delay=1.8) >= 1 else 0.25 * f.on(0, delay=1.8))
            f.text(str(k + 1), 1330 * s, y, 46 * s, INK if on > 0.5 else "text", alpha=f.on(0, delay=1.8))
            f.text(name, 1410 * s, y, 56 * s, "text", "bold", "left", on)

    b = phase(f, 7)
    with f.group(alpha=b):
        xs = (560, 880, 1200, 1520)
        layers = [layer(x * s, n, 500 * s, g * s) for x, n, g in zip(xs, (12, 14, 14, 10), (54, 46, 46, 64))]
        third = lambda line: f.on(line, 1.6, delay=0.4, easing=linear) / 3  # noqa: E731
        back = 1 / 3 + third(7) + third(8) * 0.99
        three(f, 140 * s, 370 * s, 260 * s, 1.0)
        f.arrow(420 * s, 500 * s, 510 * s, 500 * s, "muted", 6 * s)
        net(f, layers, 1.0, r=15, back=back, lit={3: FIRST})
        for x, name in zip(xs, ("pixels", "hidden 1", "hidden 2", "output")):
            f.text(name, x * s, 110 * s, 38 * s, "muted", "semibold")
        stop = f.on(9, delay=0.8)
        f.rect(110 * s, 340 * s, 320 * s, 320 * s, 20 * s, stroke=RED, width=6 * s, alpha=stop)
        f.text("can't change", 270 * s, 710 * s, 42 * s, RED, alpha=stop)
        go = f.on(10, 1.6)
        f.arrow(1520 * s, 890 * s, 560 * s, 890 * s, BLAME, 12 * s, go, go, head=44 * s)
        f.text("back", 830 * s, 975 * s, 76 * s, BLAME, align="right", alpha=f.on(10, delay=1.6))
        f.text("propagation", 850 * s, 975 * s, 76 * s, "text", align="left", alpha=f.on(10, delay=2.0))


ANGLES = [(-4.5, -25.6), (19.9, -16.7), (-24.4, -8.9), (6.7, -25.1), (24.4, -8.9), (-16.7, -19.9), (13, -22.5), (-8.9, -24.4),
          (2.3, -25.9), (-21, -15)]  # fmt: skip  # the arrows of the post's figure


def training(f: Frame):
    """8. Ten images, one step; then the real run of the post, snapshot by snapshot, and the test on new digits."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        only = 1 - f.on(1, 0.4)
        three(f, 810 * s, 210 * s, 300 * s, f.on(0) * only)
        for k in range(5):
            f.text("3", (560 + 200 * k) * s, 720 * s, 130 * s, "muted" if k != 2 else GREEN, alpha=f.on(0, 0.3, delay=2.2 + 0.2 * k) * only)
        f.text("3 everywhere", f.cx, 880 * s, 50 * s, RED, alpha=f.on(0, delay=3.4) * only)
        for k, (dx, dy) in enumerate(ANGLES):
            x, shown = (150 + 164 * k) * s, f.on(1, 0.3, delay=0.08 * k)
            sprite(f, "digits.png", (56 * k, 0, 56, 56), x, 200 * s, 140 * s, 140 * s, shown, 8 * s)
            cx = x + 70 * s
            wish = f.on(1, 0.4, delay=1.6 + 0.05 * k)
            f.arrow(cx, 520 * s, cx + dx * 4 * s, (520 + dy * 4) * s, BLAME, 8 * s, wish, wish, head=28 * s)
        mean = f.on(1, 0.6, delay=3.2)
        f.arrow(f.cx, 800 * s, f.cx - 8 * s, 620 * s, GREEN, 16 * s, mean, mean, head=54 * s)
        f.text("the average", 1010 * s, 720 * s, 44 * s, GREEN, "semibold", "left", mean)
        steps = 1 + (f.t > f.cue(2).start) + (f.t > f.cue(2).start + 1.1)
        f.text(f"step {steps}", f.cx, 900 * s, 64 * s, "text", alpha=mean)

    b = phase(f, 3)
    with f.group(alpha=b):
        begin, turn, finish = f.cue(5).start, f.cue(5).end, f.cue(6).start + 3.0
        k = int(34 * clamp((f.t - begin) / (turn - begin)) + 9.99 * clamp((f.t - turn) / (finish - turn)))
        test = f.on(7)
        x, y, w = 80 * s, 165 * s, 1130 * s
        h = w * 306 / 576
        f.rect(x, y, w, h, 20 * s, fill="#ffffff")
        sprite(f, "training.webp", (k % 4 * 576, k // 4 * 306, 576, 306), x + 12 * s, y + 8 * s, w - 24 * s, h - 16 * s, 1.0, 12 * s)
        says = max(range(10), key=lambda d: RUN[k][d])
        for d, value in enumerate(RUN[k]):
            yy = (190 + 60 * d) * s
            colour = GREEN if d == 3 else RED if d == says else "border"
            f.text(str(d), 1310 * s, yy, 44 * s, colour if d in (3, says) else "text")
            bar(f, 1350 * s, yy, 440 * s, 34 * s, value, colour)
        f.text("a real training run", 645 * s, 105 * s, 48 * s, "text", alpha=f.on(3))
        steps = STEPS[k]
        low = 1 - test
        f.text("before training" if k == 0 else f"{steps:,} step{'s' if steps > 1 else ''}", 645 * s, 875 * s, 72 * s, "accent4", alpha=low)
        f.text("30 passes over 60,000 images, about 10 seconds", 645 * s, 960 * s, 38 * s, "muted", "semibold", alpha=f.on(6, delay=1.2) * low)
        f.text("0.998", 1570 * s, 875 * s, 80 * s, GREEN, alpha=f.since(finish, 0.4) * low)
        f.text("says", 1450 * s, 875 * s, 44 * s, "muted", "semibold", "right", alpha=f.on(4) * (1 - f.since(finish, 0.3)) * low)
        f.text(str(says), 1540 * s, 875 * s, 110 * s, GREEN if says == 3 else RED, alpha=f.on(4) * (1 - f.since(finish, 0.3)) * low)
        done = 1 - f.on(9, 0.4)
        f.text("10,000 new digits", 560 * s, 890 * s, 60 * s, "text", alpha=test * done)
        f.text("94.9%", 1160 * s, 885 * s, 120 * s, GREEN, alpha=f.on(8) * done)
        f.text("recognized", 1370 * s, 895 * s, 50 * s, GREEN, "semibold", "left", f.on(8) * done)
        f.text("Only the numbers have changed.", f.cx, 890 * s, 68 * s, "accent4", alpha=f.on(9, delay=0.4))


def page(f: Frame, x, y, w, size, upto, covered, alpha=1.0, open_=0.0, height=300):
    """Robinson Crusoe's first line on its page, up to a word; the next one is under a card, that open_ lifts."""
    s = f.u
    f.rect(x, y, w, height * s, 20 * s, fill=PAPER, alpha=alpha)
    f.text("Robinson Crusoe", x + 50 * s, y + 52 * s, 34 * s, "#64748b", "semibold", "left", alpha)
    px, py = x + 50 * s, y + height * s * (0.45 if height < 400 else 0.38)
    for k, word in enumerate(SENTENCE[: upto + 1]):
        width = f.measure(word, size, "semibold")
        if px + width > x + w - 40 * s:
            px, py = x + 50 * s, py + size * 1.65
        hidden = k == upto and covered
        colour = "#7c3aed" if hidden else "#1e1b4b"
        if not hidden or open_ > 0:
            f.text(word, px, py, size, colour, "bold" if hidden else "semibold", "left", alpha * (open_ if hidden else 1))
        if hidden:
            f.rect(px - 10 * s, py - size * (0.68 + 0.9 * open_), width + 20 * s, size * 1.36, 12 * s, fill="#7c3aed", alpha=alpha * (1 - open_))
            f.text("?", px + width / 2, py - size * 0.9 * open_, size, "#ffffff", alpha=alpha * (1 - open_))
        px += width + size * 0.32


def any_book(f: Frame):
    """9. Labels written by people; then a book, the next word covered, uncovered, and the window that slides."""
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        up = 1 - f.on(1, 0.4)
        for k in range(5):
            x, shown = (350 + 260 * k) * s, f.on(0, 0.3, delay=0.15 * k) * up
            sprite(f, "digits.png", (56 * (k + 1), 0, 56, 56), x, 250 * s, 180 * s, 180 * s, shown, 10 * s)
            f.text(str(k + 1), x + 90 * s, 530 * s, 96 * s, GREEN, alpha=f.on(0, 0.3, delay=1.0 + 0.3 * k) * up)
        f.person(f.cx, 770 * s, 200 * s, "accent2", f.on(0, delay=0.8) * up)
        f.text("someone wrote every answer", f.cx, 940 * s, 46 * s, "muted", "semibold", alpha=f.on(0, delay=1.4) * up)
        colours = ["accent", "accent2", "accent3", "accent4", "accent5", "accent6"]
        for row in range(3):
            for k in range(20):
                h = (150 + (k * 37 + row * 53) % 60) * s
                book(f, (330 + 63 * k) * s, (330 + 235 * row) * s - h, 54 * s, h, colours[(k + row) % 6], f.on(1, 0.3, delay=0.02 * (k + 8 * row)))
            f.line(310 * s, (332 + 235 * row) * s, 1610 * s, (332 + 235 * row) * s, "muted", 6 * s, f.on(1))
        f.text("billions of sentences: who writes the answers?", f.cx, 930 * s, 52 * s, "text", alpha=f.on(1, delay=1.6))

    b = phase(f, 2, 10)
    with f.group(alpha=b):
        # (the word asked, the line that asks it, seconds before the card lifts)
        asked = [(6, 2, None), (6, 5, 2.4), (9, 7, 2.0), (11, 8, 0.7), (15, 9, 0.6)]
        now = max((q for q in asked if f.t >= f.cue(q[1]).start - 0.1), key=lambda q: q[1], default=asked[0])
        lift = f.on(now[1], 0.4, delay=now[2]) if now[2] else 0.0
        begins = f.on(3)
        f.text("Take any book", f.cx, 110 * s, 64 * s, "text", alpha=f.on(2))
        page(f, 200 * s, 190 * s, 1520 * s, 62 * s, now[0] if begins > 0.3 else 5, begins > 0.3, f.on(2), lift, height=330)
        rows = [("I was born in the year", "1632", 5, 2.8), ("… 1632, in the", "city", 7, 2.4), ("… in the city of", "York", 8, 1.0),
                ("… of a good", "family", 9, 0.9)]  # fmt: skip
        f.text("the text so far", 1010 * s, 585 * s, 34 * s, "muted", "semibold", "right", f.on(5, delay=2.4))
        f.text("the right answer", 1170 * s, 585 * s, 34 * s, "muted", "semibold", "left", f.on(5, delay=2.4))
        for k, (seen, answer, line, delay) in enumerate(rows):
            y, shown = (655 + 82 * k) * s, f.on(line, 0.4, delay=delay)
            f.text(seen, 1010 * s, y, 46 * s, "text", "semibold", "right", shown)
            f.arrow(1040 * s, y, 1130 * s, y, "muted", 5 * s, shown)
            f.text(answer, 1170 * s, y, 50 * s, "accent", "bold", "left", shown)
        f.text("the network guesses…", f.cx, 760 * s, 50 * s, "muted", "semibold", alpha=f.on(4) * (1 - f.on(5, 0.3, delay=2.2)))
        check(f, 1390 * s, 655 * s, 50 * s, f.on(6))

    c = phase(f, 10)
    with f.group(alpha=c):
        f.text("1 sentence", 560 * s, 200 * s, 64 * s, "text", alpha=f.on(10))
        f.arrow(790 * s, 200 * s, 960 * s, 200 * s, "muted", 7 * s, f.on(10, delay=0.6), f.on(10, delay=0.6))
        f.text("many exercises, solved", 1000 * s, 200 * s, 64 * s, "accent", align="left", alpha=f.on(10, delay=0.8))
        cards = [(250, "Digits", "people write the answers", "accent2", 0.0), (1010, "Text", "the next word is the answer", "accent", 2.6)]
        for x, name, how, colour, delay in cards:
            shown = f.on(11, 0.5, delay=delay)
            f.rect(x * s, 330 * s, 660 * s, 360 * s, 28 * s, fill="surface", stroke=colour, width=5 * s, alpha=shown)
            f.text(name, (x + 330) * s, 560 * s, 60 * s, colour, alpha=shown)
            f.text(how, (x + 330) * s, 630 * s, 40 * s, "text", "semibold", alpha=shown)
        f.person(580 * s, 435 * s, 130 * s, "accent2", f.on(11))
        for k, colour in enumerate(("accent", "accent3", "accent4")):
            book(f, (1265 + 52 * k) * s, 370 * s, 44 * s, 130 * s, colour, f.on(11, delay=2.6))
        f.text("self-supervised", f.cx, 860 * s, 120 * s, "accent", alpha=f.on(12, delay=0.8))


WORDS = [("London", 0.46), ("the", 0.30), ("York", 0.02), ("sea", 0.12)]  # illustrative


def language(f: Frame):
    """10. From ten outputs to one for every piece of text; York gets almost nothing, and the blame goes back 32 layers."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        gone = 1 - f.on(1, 0.5, delay=1.4)
        for d in range(10):
            x = (285 + 150 * d) * s
            f.circle(x, 480 * s, 50 * s, stroke="accent2", width=6 * s, alpha=f.on(0) * gone)
            f.text(str(d), x, 480 * s, 54 * s, "text", alpha=f.on(0) * gone)
        f.text("10 outputs", f.cx, 640 * s, 60 * s, "accent2", alpha=f.on(0) * gone)
        words = ["the", "of", "York", "sea", "ship", "good", "city", "in", "year", "man", "ing", "tion", "born", "and", "was", "Friday", "wind",
                 "a", "father", "ed", "land", "my", "I", "tree"]  # fmt: skip
        slide = max(0.0, f.t - f.cue(1).start - 1.4) * 60
        for row in range(4):
            for k in range(-1, 13):
                word = words[(k * 5 + row * 7) % len(words)]
                x = 60 + 170 * k + (row % 2) * 85 - (slide * (1 + row % 2 * 0.4)) % 170
                f.circle((x + 60) * s, (270 + 130 * row) * s, 56 * s, stroke="accent", width=4 * s, alpha=0.8 * (1 - gone))
                f.text(word, (x + 60) * s, (270 + 130 * row) * s, 30 * s, "text", "semibold", alpha=1 - gone)
        f.text("one output for every piece of text", f.cx, 110 * s, 56 * s, "text", alpha=1 - gone)
        f.text("128,256", f.cx, 850 * s, 130 * s, "accent", alpha=f.on(2, delay=1.6))
        f.text("outputs in Llama 3.1", f.cx, 955 * s, 46 * s, "muted", "semibold", alpha=f.on(2, delay=1.6))

    b = phase(f, 3, 8)
    with f.group(alpha=b):
        f.text("… in the city of", 230 * s, 470 * s, 46 * s, "text", "semibold", alpha=f.on(3))
        f.arrow(410 * s, 470 * s, 490 * s, 470 * s, "muted", 6 * s, f.on(3))
        back = across(f, 5, 6, delay=1.6)
        for k in range(32):
            x = (520 + 17 * k) * s
            blamed = back * 32 >= 32 - k and back > 0
            f.rect(x, 230 * s, 11 * s, 480 * s, 5 * s, fill=BLAME if blamed else "accent2", alpha=(0.95 if blamed else 0.55) * f.on(3))
        f.arrow(1080 * s, 470 * s, 1160 * s, 470 * s, "muted", 6 * s, f.on(3))
        better = f.on(7, 1.4, delay=2.0)
        f.text("it should be", 1770 * s, 215 * s, 34 * s, GREEN, "semibold", alpha=f.on(4))
        for k, (word, p) in enumerate(WORDS):
            y, york = (300 + 115 * k) * s, word == "York"
            value = p + 0.10 * better if york else p * (1 - 0.07 * better)
            colour = "accent" if york else "border"
            f.text(word, 1360 * s, y, 48 * s, "accent" if york else "text", "bold", "right", f.on(3))
            bar(f, 1390 * s, y, 290 * s, 42 * s, value, colour, f.on(3))
            f.text("1" if york else "0", 1770 * s, y, 54 * s, GREEN if york else "muted", alpha=f.on(4, delay=0.5 if york else 0.9))
        f.rect(1210 * s, 480 * s, 630 * s, 100 * s, 20 * s, stroke=RED, width=5 * s, alpha=f.on(5) * (1 - better))
        f.text("high cost", 1525 * s, 800 * s, 50 * s, RED, alpha=f.on(5) * (1 - better))
        f.text("a little more likely", 1525 * s, 800 * s, 50 * s, "accent", alpha=better)
        go = f.on(5, 2.6, delay=1.6)
        f.arrow(1060 * s, 780 * s, 520 * s, 780 * s, BLAME, 10 * s, go, go, head=40 * s)
        f.text("32 layers", 790 * s, 170 * s, 48 * s, "accent2", alpha=f.on(6))
        f.text("8 billion numbers", 790 * s, 880 * s, 64 * s, "accent4", alpha=f.on(6, delay=1.0))

    c = phase(f, 8)
    with f.group(alpha=c):
        up = max(0.0, f.t - f.cue(8).start)
        words = "I was born in the year 1632 in the city of York of a good family though not of that country my father being a foreigner".split()
        at = min(len(words) - 1, int(up * 3.2))
        x, y = 250 * s, 230 * s
        for k, word in enumerate(words):
            width = f.measure(word, 54 * s, "semibold")
            if x + width > 1680 * s:
                x, y = 250 * s, y + 88 * s
            f.text(word, x, y, 54 * s, "accent" if k == at else "text" if k < at else "border", "bold" if k == at else "semibold", "left")
            x += width + 18 * s
        f.text("again, trillions of times", f.cx, 640 * s, 70 * s, "accent4", alpha=f.on(8, delay=2.2))
        for k, name in enumerate(("grammar", "facts", "the world")):
            f.label(name, (560 + 400 * k) * s, 860 * s, 62 * s, "accent3", alpha=f.on(9, 0.4, delay=2.0 + 0.7 * k))


def recap(f: Frame):
    """11. Guess, cost, blame, step; people or the next word give the answers; the next episode and the article."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "How does a neural network learn?", y=130, size=66)
        steps = [("guess", "accent2", 1, 0.2), ("cost", RED, 1, 1.4), ("blame", BLAME, 2, 0.2), ("small step", GREEN, 2, 2.4)]
        for k, (name, colour, line, delay) in enumerate(steps):
            x, shown = (330 + 420 * k) * s, f.on(line, 0.5, delay=delay)
            f.circle(x, 510 * s, 130 * s, fill="surface", stroke=colour, width=8 * s, alpha=shown)
            f.text(name, x, 510 * s, 44 * s, colour, alpha=shown)
            if k:
                f.arrow(x - 275 * s, 510 * s, x - 145 * s, 510 * s, "muted", 7 * s, shown, shown)
        again = f.on(2, 0.9, delay=3.0)
        loop = [(1590, 660), (1590, 800), (330, 800), (330, 665)]
        f.path([(x * s, y * s) for x, y in loop], "muted", 7 * s, again, again)
        f.arrow(330 * s, 700 * s, 330 * s, 655 * s, "muted", 7 * s, again)
        f.text("again, and again", f.cx, 870 * s, 48 * s, "muted", "semibold", alpha=again)

    b = phase(f, 3, 4)
    with f.group(alpha=b):
        three(f, 390 * s, 270 * s, 340 * s, f.on(3))
        f.text("people give the answers", 560 * s, 720 * s, 46 * s, "accent2", alpha=f.on(3, delay=0.6))
        page(f, 1000 * s, 270 * s, 700 * s, 50 * s, 6, True, f.on(3, delay=2.0), f.on(3, delay=3.2), height=340)
        f.text("the next word does", 1350 * s, 720 * s, 46 * s, "accent", alpha=f.on(3, delay=2.6))
        f.text("the same idea", f.cx, 900 * s, 64 * s, "text", alpha=f.on(3, delay=3.4))

    c = phase(f, 4)
    with f.group(alpha=c):
        f.text("Next episode", f.cx, 300 * s, 44 * s, "muted", "semibold", alpha=f.on(4))
        f.text("What a Large Language Model Is", f.cx, 400 * s, 76 * s, "accent", alpha=f.on(4, delay=0.3))
        f.rect(480 * s, 560 * s, 960 * s, 200 * s, 24 * s, fill="surface", stroke="border", width=2 * s, alpha=f.on(5))
        f.text("The full article", f.cx, 620 * s, 36 * s, "muted", "semibold", alpha=f.on(5))
        f.text("How a Neural Network Learns", f.cx, 690 * s, 52 * s, "text", alpha=f.on(5))
        f.text("code4projects.org", f.cx, 850 * s, 56 * s, "accent", alpha=f.on(5, delay=0.4))


# ------------------------------------------------------------------------------------------- the short (9:16)


def small_net(f: Frame, cy=640, gap=1.0):
    s = f.u
    return [layer(x * s, n, cy * s, g * gap * s) for x, n, g in ((170, 9, 84), (410, 11, 70), (650, 11, 70), (890, 8, 92))]


def tower(f: Frame, alpha, back=0.0, y=300, h=460):
    """A Transformer's 32 layers, side by side; back (0 to 1) is the blame, from the last layer to the first."""
    s = f.u
    for k in range(32):
        blamed = back > 0 and back * 32 >= 32 - k
        f.rect((124 + 26 * k) * s, y * s, 17 * s, h * s, 7 * s, fill=BLAME if blamed else "accent2", alpha=(0.95 if blamed else 0.55) * alpha)


def backward(f: Frame, y, progress):
    """The arrow of the error, the same for the small network and for the Transformer."""
    f.arrow(910 * f.u, y * f.u, 170 * f.u, y * f.u, BLAME, 16 * f.u, progress, progress, head=56 * f.u)


def short_wrong(f: Frame):
    """1. A 3 goes in, a 4 comes out."""
    s = f.u
    three(f, 340 * s, 190 * s, 400 * s, 1.0)
    wrong = f.on(0, 0.35, delay=2.9)
    f.arrow(f.cx, 625 * s, f.cx, 730 * s, "muted", 12 * s, f.on(0, delay=1.4), f.on(0, delay=1.4), head=44 * s)
    with f.group(alpha=wrong, scale=f.lerp(1.3, 1.0, wrong)):
        f.text("4", f.cx, 900 * s, 330 * s, RED)
    f.text("How does it learn?", f.cx, 1110 * s, 92 * s, "accent4", alpha=f.on(1))


def short_pixels(f: Frame):
    """2. The 3 is a grid of numbers, 0 white and 1 black; 784 go into the network, ten scores come out."""
    s = f.u
    a = phase(f, 0, 3)
    if a > 0:
        near = f.on(1, 1.0) * (1 - f.on(2, 1.0))  # into a corner, then back to the whole 3
        written = f.on(1, 0.5, delay=0.8)
        numbers = f.on(2, 0.8, delay=0.5)  # at the end only the numbers are left
        span = 28 * (7 / 28) ** near
        left, top, size = f.lerp(0, 11, near), f.lerp(0, 5, near), 860 * s
        x0, y0, cell = 110 * s, 180 * s, 860 * s / span
        f.canvas.save()
        f.canvas.clipRect(skia.Rect.MakeXYWH(x0, y0, size, size))
        f.rect(x0, y0, size, size, 0, fill=PAPER, alpha=a * (1 - numbers))
        for k, ink in enumerate(DIGIT):
            x, y = x0 + (k % 28 - left) * cell, y0 + (k // 28 - top) * cell
            if x + cell < x0 or x > x0 + size or y + cell < y0 or y > y0 + size:
                continue
            if ink > 0.02:
                f.rect(x, y, cell + 0.6, cell + 0.6, 0, fill="#111827", alpha=ink * a * (1 - numbers))
            f.rect(x, y, cell, cell, 0, stroke="#94a3b8", width=1.5 * s, alpha=a * f.on(0, delay=1.4) * (0.5 - 0.3 * numbers))
            on_paper = "#ffffff" if ink > 0.45 else "#334155"
            value = "0" if ink < 0.005 else "1" if ink > 0.995 else f"{ink:.1f}" if span > 14 else f"{ink:.2f}"
            f.text(value, x + cell / 2, y + cell / 2, cell * (0.34 if span <= 14 else 0.5), on_paper, "semibold",
                   alpha=a * written * (1 - numbers), mono=True)  # fmt: skip
            f.text(value.removeprefix("0") or "0", x + cell / 2, y + cell / 2, cell * 0.72, "accent4" if ink > 0.3 else "muted", "bold",
                   alpha=a * numbers * (1 if ink > 0.3 else 0.45), mono=True)  # fmt: skip
        f.canvas.restore()
        f.rect(x0, y0, size, size, 6 * s, stroke="border", width=4 * s, alpha=a)
        f.text("28 × 28 pixels", f.cx, 1110 * s, 84 * s, "text", alpha=a * f.on(0, delay=1.6) * (1 - f.on(1, 0.3)))
        key = a * f.on(1, 0.3, delay=0.9) * (1 - f.on(2, 0.3))
        f.text("0 = white", 330 * s, 1110 * s, 76 * s, "text", alpha=key)
        f.text("1 = black", 760 * s, 1110 * s, 76 * s, "accent4", alpha=key)
        f.text("a 3, in numbers", f.cx, 1110 * s, 84 * s, "accent4", alpha=a * f.on(2, 0.4, delay=1.2))

    b = phase(f, 3)
    if b > 0:
        cell = 330 * s / 28
        for k, ink in enumerate(DIGIT):
            f.text("1" if ink > 0.5 else "0", 110 * s + (k % 28 + 0.5) * cell, 175 * s + (k // 28 + 0.5) * cell, cell * 1.05,
                   "accent4" if ink > 0.3 else "muted", "bold", alpha=b * (1 if ink > 0.3 else 0.35), mono=True)  # fmt: skip
        f.text("784", 780 * s, 280 * s, 150 * s, "accent4", alpha=b)
        f.text("numbers in", 780 * s, 390 * s, 66 * s, "accent4", "semibold", alpha=b)
        inside = b * f.on(3, delay=1.2)
        f.arrow(275 * s, 525 * s, 275 * s, 590 * s, "muted", 10 * s, inside, inside, head=34 * s)
        f.rect(110 * s, 605 * s, 860 * s, 110 * s, 24 * s, fill="surface", stroke="accent2", width=5 * s, alpha=inside)
        f.text("neural network", f.cx, 660 * s, 66 * s, "accent2", alpha=inside)
        out = 1 - 0.65 * f.on(4)  # the other scores step back when the 4 wins
        for d, value in enumerate(FIRST):
            x, shown = (155 + 85 * d) * s, b * f.on(3, 0.4, delay=2.4 + 0.08 * d)
            colour = RED if d == 4 else "accent2"
            grown = 260 * value * f.on(3, 0.7, delay=2.4 + 0.08 * d) * s
            f.rect(x - 28 * s, 1075 * s - grown, 56 * s, grown, 10 * s, fill=colour, alpha=shown * (1 if d == 4 else out))
            f.text(str(d), x, 1120 * s, 60 * s, RED if d == 4 and f.t > f.cue(4).start else "text", alpha=shown)
        f.text("10 scores out", 760 * s, 775 * s, 54 * s, "text", "semibold", alpha=b * f.on(3, delay=2.6) * (1 - f.on(4, 0.3)))
        f.text("0.83", 495 * s, 800 * s, 78 * s, RED, alpha=b * f.on(4, delay=1.6), mono=True)


def short_blame(f: Frame):
    """2. Thousands of random numbers inside: which ones are to blame?"""
    s = f.u
    net(f, small_net(f), f.since(0, 0.4), r=20)
    for k in range(18):
        f.text(number(k + 3), (290 + 240 * (k % 3)) * s, (330 + 124 * (k // 3)) * s, 36 * s, "accent4", "semibold",
               alpha=f.on(0, 0.3, delay=0.8 + 0.05 * k), mono=True)  # fmt: skip
    f.text("13,002 numbers", f.cx, 200 * s, 92 * s, "accent4", alpha=f.on(0, delay=0.6))
    f.text("Which ones?", f.cx, 1100 * s, 110 * s, BLAME, alpha=f.on(1))


def short_error(f: Frame):
    """3. The 4 is too high, the 3 is too low: the two gaps are the error."""
    s = f.u
    f.text("the error", f.cx, 220 * s, 100 * s, RED, alpha=f.on(0))
    for line, (digit, value, target, y) in enumerate(((4, FIRST[4], 0, 470), (3, FIRST[3], 1, 860)), start=1):
        shown, gap = f.on(line, 0.4), f.on(line, 0.5, delay=1.9)
        f.text(str(digit), 160 * s, y * s, 170 * s, GREEN if target else RED, alpha=shown)
        bar(f, 270 * s, y * s, 700 * s, 90 * s, value * f.on(line, 0.8), GREEN if target else RED, shown)
        f.text(f"{value:.2f}", 270 * s, (y - 95) * s, 60 * s, "text", "semibold", "left", shown, mono=True)
        f.text(f"it should be {target}", 970 * s, (y - 95) * s, 54 * s, GREEN, "semibold", "right", gap)
        left, right = sorted((270 + 700 * value, 270 + 700 * target))
        f.line(left * s, (y + 85) * s, right * s, (y + 85) * s, RED, 8 * s, gap)
        for x in (left, right):
            f.line(x * s, (y + 65) * s, x * s, (y + 105) * s, RED, 8 * s, gap)
        f.text("too high" if not target else "too low", (left + right) / 2 * s, (y + 145) * s, 58 * s, RED, alpha=gap)


def short_back(f: Frame):
    """4. The error goes backward, layer by layer, and every number moves a little: backpropagation."""
    s = f.u
    net(f, small_net(f), 1.0, r=20, back=0.99 * across(f, 0, 1, early=1.6))
    backward(f, 180, f.on(0, 2.4))
    moved = f.on(1, 1.2, delay=2.2)
    for k in range(18):
        f.rect((222 + 240 * (k % 3)) * s, (302 + 124 * (k // 3)) * s, 136 * s, 56 * s, 14 * s, fill=INK, alpha=f.on(1, 0.4))
        f.text(f"{float(number(k + 3)) + 0.03 * (1 if k % 2 else -1) * moved:+.2f}", (290 + 240 * (k % 3)) * s, (330 + 124 * (k // 3)) * s,
               36 * s, "accent4", "semibold", alpha=f.on(1, 0.4), mono=True)  # fmt: skip
    f.text("backpropagation", f.cx, 1100 * s, 116 * s, BLAME, alpha=f.on(2))


def short_training(f: Frame):
    """5. The post's real run: the 4 fades, the 3 rises."""
    s = f.u
    k = int(43.99 * clamp((f.t - 0.6) / (f.cue(1).start + 0.6)))
    w = 920 * s
    h = w * 306 / 576
    f.rect(80 * s, 260 * s, w, h, 20 * s, fill="#ffffff")
    sprite(f, "training.webp", (k % 4 * 576, k // 4 * 306, 576, 306), 90 * s, 266 * s, w - 20 * s, h - 12 * s, 1.0, 12 * s)
    f.text("a real training run", f.cx, 195 * s, 64 * s)
    for digit, y, colour in ((4, 850, RED), (3, 970, GREEN)):
        f.text(str(digit), 130 * s, y * s, 96 * s, colour)
        bar(f, 200 * s, y * s, 780 * s, 70 * s, RUN[k][digit], colour)
    steps = STEPS[k]
    f.text("before training" if k == 0 else f"{steps:,} step{'s' if steps > 1 else ''}", f.cx, 1100 * s, 84 * s, "accent4")


def short_transformer(f: Frame):
    """6. A Transformer: the question is the next word, and the right one gets almost nothing."""
    s = f.u
    a = phase(f, 0, 1)
    f.text("Transformer", f.cx, 200 * s, 120 * s, "accent2", alpha=a)
    tower(f, a, h=520)
    f.text("the same algorithm", f.cx, 980 * s, 92 * s, BLAME, alpha=a * f.on(0, delay=2.6))

    b = phase(f, 1, 3)
    asked = f.t > f.cue(1).start + 2.4
    f.text("Take any book", f.cx, 215 * s, 96 * s, alpha=b)
    page(f, 90 * s, 330 * s, 900 * s, 76 * s, 11 if asked else 10, asked, b, height=560)
    f.text("What comes next?", f.cx, 1040 * s, 100 * s, "accent", alpha=b * f.on(2, delay=1.0))

    c = phase(f, 3)
    f.text("… in the city of", f.cx, 215 * s, 80 * s, alpha=c)
    for k, (word, p) in enumerate(WORDS):
        y, york = (390 + 145 * k) * s, word == "York"
        shown = c * f.on(3, 0.4, delay=0.15 * k)
        f.text(word, 390 * s, y, 66 * s, "accent" if york else "text", "bold", "right", shown)
        bar(f, 430 * s, y, 520 * s, 66 * s, p * f.on(3, 0.8, delay=0.15 * k), "accent" if york else "border", shown)
        if york:
            f.rect(480 * s, y - 33 * s, 470 * s, 66 * s, 33 * s, stroke=RED, width=6 * s, alpha=c * f.on(4, delay=1.6), dash=(16 * s, 12 * s))
    f.text("the error", f.cx, 1040 * s, 110 * s, RED, alpha=c * f.on(4, delay=2.6))


def short_billions(f: Frame):
    """7. The same wave, through 32 layers and 8 billion numbers; York grows, trillions of times."""
    s = f.u
    a = phase(f, 0, 3)
    backward(f, 180, a * f.on(0, 2.4))
    tower(f, a, across(f, 0, 1, early=0.4))
    f.text("13,002 numbers", f.cx, 870 * s, 84 * s, "accent4", alpha=a * f.on(1) * (1 - f.on(1, 0.3, delay=1.7)))
    f.text("billions of numbers", f.cx, 870 * s, 92 * s, "accent4", alpha=a * f.on(1, 0.3, delay=2.0) * (1 - f.on(2, 0.3)))
    f.text("32 layers", f.cx, 850 * s, 84 * s, "accent2", alpha=a * f.on(2, delay=1.4))
    f.text("8 billion numbers", f.cx, 965 * s, 100 * s, "accent4", alpha=a * f.on(2, delay=2.4))
    f.text("Llama 3.1 8B", f.cx, 1070 * s, 50 * s, "muted", "semibold", alpha=a * f.on(2, delay=0.4))

    b = phase(f, 3)
    grown = 0.03 + 0.09 * f.on(3, 1.0, delay=1.8) + 0.78 * f.on(4, 2.6, delay=0.8)
    f.text("… in the city of", f.cx, 260 * s, 80 * s, alpha=b)
    f.text("York", 350 * s, 430 * s, 100 * s, "accent", "bold", "right", b)
    bar(f, 400 * s, 430 * s, 570 * s, 96 * s, grown, "accent", b)
    for k, (name, colour) in enumerate((("guess", "accent2"), ("measure the error", RED), ("send it back", BLAME))):
        on = int(f.t * 2.4) % 3 == k
        f.label(name, f.cx, (620 + 125 * k) * s, 64 * s, colour, alpha=(1.0 if on else 0.5) * b)
    f.text("trillions of times", f.cx, 1060 * s, 96 * s, "accent4", alpha=b * f.on(4, delay=1.4))


def short_one(f: Frame):
    """8. The 3 and the book, one recipe; 1986 and today; the full video."""
    s = f.u
    a = phase(f, 0, 4)
    three(f, 110 * s, 190 * s, 360 * s, a)
    page(f, 540 * s, 190 * s, 450 * s, 50 * s, 6, True, a * f.on(0, delay=0.9), height=360)
    first = 1 - f.on(2, 0.4)
    f.text("the same recipe", f.cx, 820 * s, 112 * s, BLAME, alpha=a * f.on(0, delay=2.6) * (1 - f.on(1, 0.3)))
    for k, (name, colour) in enumerate((("guess", "accent2"), ("measure the error", RED), ("send it back", BLAME))):
        f.label(name, f.cx, (690 + 135 * k) * s, 72 * s, colour, alpha=a * first * f.on(1, 0.4, delay=0.1 + 0.55 * k))
    f.text("backpropagation", f.cx, 710 * s, 112 * s, BLAME, alpha=a * f.on(2))
    f.text("1986", 260 * s, 900 * s, 120 * s, "text", alpha=a * f.on(2, delay=1.6))
    f.arrow(440 * s, 900 * s, 610 * s, 900 * s, "muted", 12 * s, f.on(3), a * f.on(3), head=44 * s)
    f.text("today", 800 * s, 900 * s, 120 * s, GREEN, alpha=a * f.on(3))
    f.text("still the same algorithm", f.cx, 1070 * s, 72 * s, "text", alpha=a * f.on(3, delay=1.2))

    b = phase(f, 4)
    f.text("How a Neural", f.cx, 480 * s, 116 * s, alpha=b)
    f.text("Network Learns", f.cx, 620 * s, 116 * s, alpha=b)
    f.label("Full video on the channel", f.cx, 860 * s, 64 * s, "accent3", alpha=b * f.on(4, delay=0.4))


SCENES = {
    "long": {1: blame, 2: pixels, 3: network, 4: cost, 5: downhill, 6: share, 7: wishes, 8: training, 9: any_book, 10: language,
             11: recap},
    "short": {1: short_wrong, 2: short_pixels, 3: short_blame, 4: short_error, 5: short_back, 6: short_training,
              7: short_transformer, 8: short_billions, 9: short_one},
}  # fmt: skip


# ------------------------------------------------------------------------------------------------ thumbnails


def thumbnail(f: Frame):
    """The long video: a 3 goes in, a 4 comes out, the blame runs through the network; Who's to blame?"""
    s = f.u
    three(f, 110 * s, 130 * s, 330 * s)
    f.arrow(275 * s, 500 * s, 275 * s, 610 * s, "muted", 12 * s, head=46 * s)
    f.text("4", 275 * s, 780 * s, 330 * s, RED)
    layers = [layer(x * s, n, 330 * s, 88 * s) for x, n in ((700, 5), (1020, 6), (1340, 6), (1660, 5))]
    net(f, layers, 1.0, r=27, back=0.99)
    f.text("Who's to blame?", 1180 * s, 790 * s, 160 * s, BLAME)


def short_thumbnail(f: Frame):
    """The short: a 3 taken for a 4, and the algorithm that puts it right."""
    s = f.u
    three(f, 90 * s, 260 * s, 400 * s)
    f.arrow(530 * s, 460 * s, 660 * s, 460 * s, "muted", 16 * s, head=56 * s)
    f.text("4", 830 * s, 460 * s, 460 * s, RED)
    f.text("Same algorithm", f.cx, 880 * s, 128 * s)
    f.text("as ChatGPT", f.cx, 1040 * s, 160 * s, BLAME)
    f.arrow(960 * s, 1220 * s, 120 * s, 1220 * s, BLAME, 26 * s, head=90 * s)


THUMBNAIL = {"long": thumbnail, "short": short_thumbnail}
