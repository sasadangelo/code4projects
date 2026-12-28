"""
The scenes of "What a Large Language Model Is", drawn with video_kit: one function per scene of script.md.

The long version's sizes are written for 1920×1080, the short's for 1080×1920, and multiplied by f.u. Each scene
is cut in phases, one per group of spoken lines (phase()), so a drawing appears with the words that name it.
Figures from the post: planet 97% and galaxy 2%, Anna and Robinson Crusoe, token + ization, Llama 7B and 70B,
14, 7, 3.5-4 and 2 GB, February 2023, Hello World → Ciao Mondo, BERT, the capital of France, Llama-3-8B-Instruct.
"""

import math

from video_kit import Frame, clamp, ease, ease_out, pop

GREEN = "#4ade80"
RED = "#f87171"
INK = "#0c1016"

BARS = [("planet", 0.97, "97%"), ("galaxy", 0.02, "2%"), ("world", 0.004, ""), ("dimension", 0.003, "")]
# planet and galaxy are the post's; the tail after them only illustrates "and so on down a very long list"
CHAT = [
    ("user", "Hi, my name is Anna."),
    ("ai", "Hello Anna! How can I help you?"),
    ("user", "Who wrote Robinson Crusoe?"),
    ("ai", "Robinson Crusoe was written by Daniel Defoe in 1719."),
    ("user", "What is my name?"),
]
SIZES = [("16-bit", 14.0, "about 14 GB"), ("8-bit", 7.0, "about 7 GB"), ("4-bit", 3.75, "3.5-4 GB"),
         ("2-bit", 2.0, "about 2 GB")]  # fmt: skip


# ------------------------------------------------------------------------------------------------ helpers


def phase(f: Frame, first: int, after: int | None = None) -> float:
    """1 while lines first … after-1 are said (after: the line that starts the next phase), fading in and out."""
    start = -1.0 if first == 0 else f.cue(first).start - 0.25
    end = f.duration + 1 if after is None else f.cue(after).start - 0.05
    return f.during(start, end, 0.35)


def title(f: Frame, value: str, alpha: float = 1.0, y: float = 120, colour: str = "text", size: float = 60):
    f.text(value, f.cx, y * f.u, size * f.u, colour, alpha=alpha)


def check(f: Frame, x, y, size, colour=GREEN, alpha=1.0, progress=1.0):
    pts = [(x - size * 0.5, y), (x - size * 0.15, y + size * 0.35), (x + size * 0.5, y - size * 0.4)]
    f.path(pts, colour, size * 0.16, alpha, progress)


def cross(f: Frame, x, y, size, colour=RED, alpha=1.0):
    h = size * 0.4
    f.line(x - h, y - h, x + h, y + h, colour, size * 0.15, alpha)
    f.line(x + h, y - h, x - h, y + h, colour, size * 0.15, alpha)


def strike(f: Frame, value, x, y, size, alpha=1.0, progress=1.0, colour=RED):
    """A red line through a word centred on (x, y)."""
    half = f.measure(value, size) / 2 + 10 * f.u
    f.line(x - half, y, x + half, y, colour, size * 0.12, alpha, progress)


def network_nodes(f: Frame, layers, xs, cy=540, gap=120):
    s = f.u
    return [[(x, cy * s + (i - (n - 1) / 2) * gap * s) for i in range(n)] for x, n in zip(xs, layers)]


def draw_network(f: Frame, nodes, alpha=1.0, edge_alpha=0.35, colour="accent", r=24):
    s = f.u
    for left, right in zip(nodes, nodes[1:]):
        for a_ in left:
            for b_ in right:
                f.line(*a_, *b_, "muted", 2 * s, edge_alpha * alpha)
    for layer in nodes:
        for x, y in layer:
            f.circle(x, y, r * s, fill="surface", stroke=colour, width=4 * s, alpha=alpha)


def digits(n: int) -> str:
    """A number of a file of parameters, the same for the same cell in every frame (illustrative)."""
    v = math.sin(n * 12.9898) * 43758.5453
    v = (v - math.floor(v)) * 2 - 1
    return f"{v:+.2f}"


def number_grid(f: Frame, x, y, cols, rows, size, alpha=1.0, colour="accent", appear=None, seed=0):
    """A grid of numbers, like the inside of a model's file; appear (0–1) fills it cell by cell."""
    s = f.u
    cw, ch = size * 3.8, size * 1.6
    for r in range(rows):
        for c in range(cols):
            k = r * cols + c
            shown = alpha if appear is None else alpha * clamp(appear * rows * cols - k)
            if shown > 0:
                f.text(digits(k + seed), x + c * cw, y + r * ch, size, colour, "regular", "left", shown * 0.9,
                       mono=True)  # fmt: skip
    return cols * cw, rows * ch


def bubble(f: Frame, value, x, y, size, side="left", fill="surface", colour="text", alpha=1.0, max_w=700):
    """A chat message from its top corner: side left (x is its left edge) or right (x is its right edge)."""
    w, h = f.text(value, 0, 0, size, alpha=0, max_width=max_w, weight="semibold", align="left", anchor="top")
    pad = size * 0.6
    bx = x if side == "left" else x - w - 2 * pad
    if alpha > 0:
        f.rect(bx, y, w + 2 * pad, h + 1.6 * pad, size * 0.7, fill=fill, alpha=alpha)
        f.text(value, bx + pad, y + 0.8 * pad, size, colour, "semibold", "left", alpha, max_width=max_w, anchor="top")
    return w + 2 * pad, h + 1.6 * pad


def model_box(f: Frame, x, y, w, h, name="the model", sub="", colour="accent", alpha=1.0, size=40):
    s = f.u
    f.rect(x, y, w, h, 24 * s, fill="surface", stroke=colour, width=5 * s, alpha=alpha)
    f.text(name, x + w / 2, y + h / 2 - (18 * s if sub else 0), size * s, colour, alpha=alpha)
    if sub:
        f.text(sub, x + w / 2, y + h / 2 + 30 * s, size * 0.7 * s, "muted", "semibold", alpha=alpha)


def prob_bars(f: Frame, x, y, width, size, alpha=1.0, appear=None, lit=0, gap=70, items=BARS):
    """The probability of each next word: the word right of x… the bar from x; appear(k) shows row k."""
    s = f.u
    for k, (word, p, label) in enumerate(items):
        shown = alpha * (appear(k) if appear else 1)
        if shown <= 0:
            continue
        yy = y + k * gap * s
        colour = "accent" if k == lit else "border"
        f.text(word, x - 20 * s, yy, size * s, "text" if k == lit else "muted", "semibold", "right", shown)
        length = max(10 * s, width * p) * clamp(shown * 1.4)
        f.rect(x, yy - 16 * s, length, 32 * s, 16 * s, fill=colour, alpha=shown)
        if label:
            f.text(label, x + length + 18 * s, yy, size * s, colour if k == lit else "muted", "bold", "left", shown)


def file_icon(f: Frame, x, y, w, h, label="", colour="accent", alpha=1.0, size=34):
    """A file: a sheet with a folded corner, its label inside."""
    s = f.u
    fold = min(w, h) * 0.22
    f.path([(x, y), (x + w - fold, y), (x + w, y + fold), (x + w, y + h), (x, y + h)], colour, 5 * s, alpha,
           close=True, fill="surface")  # fmt: skip
    f.path([(x + w - fold, y), (x + w - fold, y + fold), (x + w, y + fold)], colour, 4 * s, alpha)
    if label:
        f.text(label, x + w / 2, y + h / 2, size * s, colour, "semibold", alpha=alpha, max_width=w - 30 * s)


def laptop(f: Frame, cx, cy, w, alpha=1.0, colour="accent3"):
    s = f.u
    h = w * 0.6
    f.rect(cx - w / 2, cy - h, w, h, 14 * s, fill="surface", stroke=colour, width=5 * s, alpha=alpha)
    f.path([(cx - w * 0.62, cy + 26 * s), (cx + w * 0.62, cy + 26 * s), (cx + w * 0.52, cy), (cx - w * 0.52, cy)],
           colour, 4 * s, alpha, close=True, fill=colour)  # fmt: skip


def gear(f: Frame, cx, cy, r, alpha=1.0, turn=0.0, colour="accent4"):
    s = f.u
    for k in range(8):
        a = turn + k * math.pi / 4
        f.line(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a), cx + r * 1.15 * math.cos(a),
               cy + r * 1.15 * math.sin(a), colour, r * 0.32, alpha)  # fmt: skip
    f.circle(cx, cy, r * 0.85, fill=colour, alpha=alpha)
    f.circle(cx, cy, r * 0.32, fill=INK, alpha=alpha)


def chat_window(f: Frame, x, y, w, h, alpha=1.0, cursor=True):
    s = f.u
    f.rect(x, y, w, h, 24 * s, fill="surface", stroke="border", width=3 * s, alpha=alpha)
    for k, colour in enumerate((RED, "accent4", GREEN)):
        f.circle(x + (34 + 30 * k) * s, y + 32 * s, 9 * s, fill=colour, alpha=alpha)
    f.rect(x + 30 * s, y + h - 90 * s, w - 60 * s, 60 * s, 30 * s, fill=INK, alpha=alpha)
    if cursor and (f.t * 2) % 2 < 1.2:
        f.rect(x + 60 * s, y + h - 76 * s, 5 * s, 32 * s, 2 * s, fill="text", alpha=alpha)


def landscape(f: Frame, x, y, w, h, blocks=0, alpha=1.0):
    """A small picture (a sun over two mountains): sharp, or in blocks like a compressed JPEG."""

    def colour_at(u, v):
        if math.hypot(u - 0.78, (v - 0.26) * h / w) < 0.09:
            return "#fde047"
        if v > 0.84:
            return "#22c55e"
        if v > 0.2 + abs(u - 0.35) / 0.35 * 0.64:
            return "#64748b"
        if v > 0.42 + abs(u - 0.72) / 0.3 * 0.42:
            return "#475569"
        return "#7dd3fc"

    if blocks:
        cols, rows = blocks, max(1, round(blocks * h / w))
        for r in range(rows):
            for c in range(cols):
                colour = colour_at((c + 0.5) / cols, (r + 0.5) / rows)
                f.rect(x + c * w / cols, y + r * h / rows, w / cols + 1, h / rows + 1, 0, fill=colour, alpha=alpha)
        return
    f.rect(x, y, w, h, 0, fill="#7dd3fc", alpha=alpha)
    f.circle(x + 0.78 * w, y + 0.26 * h, 0.09 * w, fill="#fde047", alpha=alpha)
    f.path([(x + 0.42 * w, y + h), (x + 0.72 * w, y + 0.42 * h), (x + 1.0 * w, y + 0.82 * h), (x + w, y + h)],
           None, 0, alpha, close=True, fill="#475569")  # fmt: skip
    f.path([(x, y + 0.84 * h), (x + 0.35 * w, y + 0.2 * h), (x + 0.7 * w, y + 0.84 * h)], None, 0, alpha,
           close=True, fill="#64748b")  # fmt: skip
    f.rect(x, y + 0.84 * h, w, 0.16 * h, 0, fill="#22c55e", alpha=alpha)


def mini_line(f: Frame, cx, cy, size, alpha=1.0):
    """The last episode's chart: six points and the line through them."""
    s = f.u
    f.line(cx - size / 2, cy + size / 2, cx + size / 2, cy + size / 2, "muted", 3 * s, alpha)
    f.line(cx - size / 2, cy + size / 2, cx - size / 2, cy - size / 2, "muted", 3 * s, alpha)
    for km, price in [(1, 880), (2, 800), (5, 690), (10, 540), (15, 350), (20, 210)]:
        f.circle(cx - size / 2 + size * km / 22, cy + size / 2 - size * price / 1000, 7 * s, fill="accent2", alpha=alpha)
    f.line(cx - size / 2, cy + size / 2 - size * 0.882, cx + size / 2, cy + size / 2 - size * 0.125, "accent", 5 * s,
           alpha)  # fmt: skip


def typed(value: str, progress: float) -> str:
    """The first words of value, as many as progress (0–1) says: text written one word at a time."""
    words = value.split(" ")
    return " ".join(words[: round(len(words) * clamp(progress))])


# ------------------------------------------------------------------------------------------- the long video


def mind_or_file(f: Frame):
    """1. A mind, or a file of numbers? Someone on the other side; a file and a program; the next word, at scale."""
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        chat_window(f, 200 * s, 230 * s, 760 * s, 600 * s, f.on(0))
        bubble(f, "Hi! Are you there?", 900 * s, 330 * s, 40 * s, "right", "accent2", INK, f.on(0, delay=0.5))
        f.person(1420 * s, 520 * s, 300 * s, "accent", f.on(0, delay=0.8))
        f.glow(1420 * s, 420 * s, 200 * s, "accent", 0.25 * f.on(0, delay=0.8))
        for k, word in enumerate(("listens", "remembers", "thinks")):
            f.label(word, (1220 + 200 * k) * s, 790 * s, 36 * s, "accent", alpha=f.on(1, 0.4, delay=0.45 * k, easing=pop))

    b = phase(f, 2, 4)
    with f.group(alpha=b):
        chat_window(f, 200 * s, 230 * s, 760 * s, 600 * s)
        bubble(f, "Hi! Are you there?", 900 * s, 330 * s, 40 * s, "right", "accent2", INK)
        number_grid(f, 1060 * s, 300 * s, 5, 7, 30 * s, appear=f.on(2, 1.6))
        f.text("a file full of numbers", 1350 * s, 860 * s, 40 * s, "accent", alpha=f.on(2, delay=0.6))
        g = f.on(3, 0.6, easing=pop)
        gear(f, 1770 * s, 420 * s, 60 * s * max(g, 0.01), g, f.t * 1.5)
        f.text("a program that", 1770 * s, 540 * s, 32 * s, "accent4", "semibold", alpha=g)
        f.text("multiplies them", 1770 * s, 580 * s, 32 * s, "accent4", "semibold", alpha=g)

    c = phase(f, 4)
    with f.group(alpha=c):
        mini_line(f, 420 * s, 540 * s, 320 * s, f.on(4))
        f.text("predict the next word", 420 * s, 780 * s, 36 * s, "muted", "semibold", alpha=f.on(4, delay=0.4))
        f.arrow(660 * s, 540 * s, 860 * s, 540 * s, "muted", 6 * s, f.on(5), f.on(5, 0.7))
        grow = f.on(5, 1.6, delay=0.4, easing=ease_out)
        layers = [3 + round(5 * grow), 4 + round(8 * grow), 4 + round(8 * grow), 4 + round(8 * grow), 3 + round(5 * grow)]
        xs = [(1000 + 180 * k) * s for k in range(5)]
        draw_network(f, network_nodes(f, layers, xs, cy=520, gap=f.lerp(110, 52, grow)), f.on(5, 0.5), 0.18,
                     r=f.lerp(22, 12, grow))  # fmt: skip
        f.text("an enormous scale", 1360 * s, 900 * s, 52 * s, "accent", alpha=f.on(5, 0.6, delay=1.2))


def one_model_per_problem(f: Frame):
    """2. One model per problem: three pipelines; 2021, foundation models; medical school; the delta of a domain."""
    s = f.u
    tasks = ["angry emails", "translation", "dates in contracts"]
    xs = [420 * s, 960 * s, 1500 * s]
    a = phase(f, 0, 5)
    with f.group(alpha=a):
        title(f, "One model per problem", f.on(0))
        for k, (x, task) in enumerate(zip(xs, tasks)):
            line = 1 if k < 2 else 2
            shown = f.on(line, 0.5, delay=0.9 * k if k < 2 else 0)
            f.label(task, x, 250 * s, 38 * s, RED, alpha=shown)
            for j, step in enumerate(("deployment", "training", "labels", "data")):
                box = f.on(3, 0.4, delay=0.15 * j + 0.3 * k)
                f.rect(x - 170 * s, (340 + 100 * j) * s, 340 * s, 76 * s, 14 * s, fill="surface", stroke=RED,
                       width=2 * s, alpha=box * 0.9)  # fmt: skip
                f.text(step, x, (378 + 100 * j) * s, 32 * s, "text", "semibold", alpha=box)
            f.person(x, 820 * s, 90 * s, "accent2", f.on(3, 0.4, delay=0.9 + 0.3 * k))
            f.text("its own team", x, 900 * s, 28 * s, "muted", "semibold", alpha=f.on(3, 0.4, delay=0.9 + 0.3 * k))
        f.text("every task: a project of its own", f.cx, 990 * s, 40 * s, RED, "semibold", alpha=f.on(4))

    b = phase(f, 5, 8)
    with f.group(alpha=b):
        f.text("2021", f.cx, 130 * s, 80 * s, "accent", alpha=f.on(5, easing=pop))
        f.text("foundation models (Stanford)", f.cx, 220 * s, 40 * s, "text", "semibold", alpha=f.on(5, delay=0.4))
        base = f.on(6, 0.6)
        f.rect(460 * s, 700 * s, 1000 * s, 160 * s, 24 * s, fill="surface", stroke="accent", width=6 * s, alpha=base)
        f.glow(f.cx, 780 * s, 420 * s, "accent", 0.2 * base)
        f.text("foundation model", f.cx, 760 * s, 52 * s, "accent", alpha=base)
        f.text("trained once, at enormous cost", f.cx, 820 * s, 32 * s, "muted", "semibold", alpha=base)
        for k, (x, task) in enumerate(zip(xs, tasks)):
            shown = f.on(7, 0.5, delay=0.3 * k)
            f.arrow(f.cx + (x - f.cx) * 0.3, 690 * s, x, 410 * s, "accent3", 4 * s, shown, shown)
            f.label(task, x, 360 * s, 36 * s, GREEN, alpha=shown)
        f.text("adapted at a fraction of the cost", f.cx, 560 * s, 34 * s, "accent3", "semibold",
               alpha=f.on(7, delay=1.0))  # fmt: skip

    c = phase(f, 8, 9)
    with f.group(alpha=c):
        title(f, "Like medical school", f.on(8))
        f.person(560 * s, 520 * s, 260 * s, "accent2", f.on(8))
        f.label("the same foundation", 560 * s, 760 * s, 40 * s, "accent", alpha=f.on(8, delay=0.3))
        for k, spec in enumerate(("cardiology", "surgery", "pediatrics")):  # illustrative specialties
            y = (360 + 170 * k) * s
            shown = f.on(8, 0.4, delay=1.6 + 0.3 * k)
            f.arrow(800 * s, 540 * s, 1180 * s, y, "muted", 4 * s, shown, shown)
            f.label(spec, 1380 * s, y, 40 * s, "accent3", alpha=shown)
        f.text("then a specialty", 1380 * s, 900 * s, 36 * s, "muted", "semibold", alpha=f.on(8, delay=1.6))

    d = phase(f, 9)
    with f.group(alpha=d):
        base = f.on(9, 0.6)
        f.rect(360 * s, 620 * s, 1200 * s, 180 * s, 24 * s, fill="surface", stroke="accent", width=6 * s, alpha=base)
        f.text("a model that already knows language", f.cx, 710 * s, 48 * s, "accent", alpha=base)
        f.text("+ the delta of your domain", f.cx, 200 * s, 52 * s, "text", alpha=f.on(10))
        for k, (name, what) in enumerate((("prompt", "a good prompt"), ("RAG", "your documents"),
                                           ("fine-tuning", "a little extra training"))):  # fmt: skip
            x = (520 + 440 * k) * s
            shown = f.on(11, 0.5, delay=0.9 * k, easing=pop)
            f.label(name, x, 360 * s, 44 * s, ["accent2", "accent3", "accent4"][k], alpha=shown)
            f.text(what, x, 450 * s, 32 * s, "muted", "semibold", alpha=shown)
            f.arrow(x, 490 * s, x, 600 * s, "muted", 4 * s, shown, shown)


def a_function(f: Frame):
    """3. A model is a function: the aliens come from another… planet 97%, galaxy 2%; a loop writes the answer."""
    s = f.u
    prompt = "The aliens come from another"
    a = phase(f, 0, 6)
    with f.group(alpha=a):
        title(f, "A model is a function", f.on(0))
        model_box(f, 780 * s, 420 * s, 360 * s, 200 * s, "the model", alpha=f.on(0, delay=0.3))
        f.text("every word it knows", 1500 * s, 280 * s, 34 * s, "muted", "semibold", alpha=f.on(1) * (1 - f.on(3)))
        for k in range(12):  # the whole vocabulary, before the bars are named
            shown = f.on(2, 0.3, delay=0.06 * k) * (1 - f.on(3, 0.4))
            f.rect(1320 * s, (330 + 40 * k) * s, (40 + 300 * abs(math.sin(k * 1.7)) ** 3) * s, 22 * s, 11 * s,
                   fill="border", alpha=shown)  # fmt: skip
        f.arrow(1150 * s, 520 * s, 1290 * s, 520 * s, "muted", 5 * s, f.on(2), f.on(2, 0.6))
        f.text(prompt, 420 * s, 520 * s, 40 * s, "text", "semibold", alpha=f.on(3), max_width=480 * s)
        f.arrow(620 * s, 600 * s, 770 * s, 560 * s, "muted", 5 * s, f.on(3), f.on(3, 0.6, delay=0.4))
        prob_bars(f, 1450 * s, 400 * s, 340 * s, 38, appear=lambda k: f.on(4, 0.4, delay=0.9 * min(k, 2)))
        f.text("...", 1450 * s, 680 * s, 38 * s, "muted", alpha=f.on(4, delay=2.0))
        f.label("numbers in, numbers out", f.cx, 860 * s, 40 * s, "accent", alpha=f.on(5, easing=pop))

    b = phase(f, 6)
    with f.group(alpha=b):
        title(f, "A loop writes the answer", f.on(6))
        model_box(f, 780 * s, 560 * s, 360 * s, 180 * s, "the model")
        picked = f.on(7, 0.5)
        line = prompt + (" planet" if picked > 0.5 else "")
        f.text(line, f.cx, 330 * s, 48 * s, "text", "semibold", alpha=f.on(6))
        if picked:
            w = f.measure(prompt + " planet", 48 * s, "semibold")
            f.glow(f.cx + w / 2 - 90 * s, 330 * s, 110 * s, "accent", 0.35 * picked)
        f.arrow(f.cx, 380 * s, f.cx, 550 * s, "muted", 5 * s, f.on(6, delay=0.3), f.on(6, 0.6, delay=0.3))
        loop = f.on(8, 0.8)
        f.path([(1150 * s, 650 * s), (1400 * s, 650 * s), (1400 * s, 330 * s), (1500 * s, 330 * s)], "accent", 5 * s,
               loop, loop)  # fmt: skip
        f.text("again", 1440 * s, 480 * s, 34 * s, "accent", "semibold", "left", loop)
        end = f.on(9, 0.5, delay=1.4, easing=pop)
        f.label("end", 1640 * s, 330 * s, 34 * s, "accent4", alpha=end)
        f.text("one word at a time", f.cx, 820 * s, 40 * s, "muted", "semibold", alpha=f.on(9))
        reply = typed("The aliens come from another planet, far beyond our galaxy.", f.on(10, 2.6, easing=lambda x: x))
        # the reply's words after "planet" only illustrate the loop
        if reply:
            bubble(f, reply, 360 * s, 900 * s, 34 * s, "left", "accent2", INK, f.on(10, 0.3), max_w=1200 * s)


def temperature(f: Frame):
    """4. Temperature: low, the top word every time; high, less likely words, varied and sometimes wrong."""
    s = f.u
    title(f, "Temperature", f.on(0))
    hot = f.on(3, 1.0)
    value = 0.15 + 0.7 * hot if f.t >= f.cue(2).start else 0.5
    # the dial
    cx, cy, r = 380 * s, 560 * s, 170 * s
    shown = f.on(1, 0.5)
    arc = [(cx + r * math.cos(math.pi + k / 30 * math.pi), cy + r * math.sin(math.pi + k / 30 * math.pi)) for k in range(31)]
    f.path(arc, "border", 18 * s, shown)
    f.path(arc[: max(2, round(31 * value))], "accent4" if value < 0.5 else RED, 18 * s, shown)
    angle = math.pi + value * math.pi
    f.line(cx, cy, cx + r * 0.8 * math.cos(angle), cy + r * 0.8 * math.sin(angle), "text", 8 * s, shown)
    f.circle(cx, cy, 16 * s, fill="text", alpha=shown)
    f.text("low", cx - r, cy + 50 * s, 32 * s, "muted", "semibold", alpha=shown)
    f.text("high", cx + r, cy + 50 * s, 32 * s, "muted", "semibold", alpha=shown)
    f.text("how adventurous", cx, cy + 130 * s, 36 * s, "accent4", "semibold", alpha=shown)
    lit = 1 if (f.t >= f.cue(3).start + 0.8 and (f.t * 0.8) % 2 < 1) else 0
    prob_bars(f, 1000 * s, 300 * s, 520 * s, 36, f.on(0), lit=lit, gap=64)
    low = f.on(2, 0.5) * (1 - f.on(3, 0.4))
    for k in range(2):
        f.text("...another planet.", 760 * s, (640 + 70 * k) * s, 40 * s, "text", "semibold", "left",
               low * f.on(2, 0.4, delay=0.6 * k))  # fmt: skip
    f.text("predictable", 1500 * s, 675 * s, 40 * s, "accent4", "semibold", alpha=low)
    endings = [("...another planet.", "text"), ("...another galaxy.", "text"), ("...another Tuesday.", RED)]
    for k, (ending, colour) in enumerate(endings):  # illustrative continuations
        shown = f.on(4, 0.4, delay=0.5 * k)
        f.text(ending, 760 * s, (640 + 70 * k) * s, 40 * s, colour, "semibold", "left", shown)
    cross(f, 1230 * s, 780 * s, 50 * s, alpha=f.on(4, 0.4, delay=1.4))
    f.text("varied, creative,", 1500 * s, 660 * s, 36 * s, "accent3", "semibold", alpha=f.on(4, delay=0.4))
    f.text("sometimes wrong", 1500 * s, 710 * s, 36 * s, RED, "semibold", alpha=f.on(4, delay=1.4))


def memory(f: Frame):
    """5. Why a chatbot seems to remember: the whole conversation resent at every turn; the context window."""
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        title(f, "A function has no memory", f.on(0))
        model_box(f, 780 * s, 400 * s, 360 * s, 200 * s, "the model", "no memory", alpha=f.on(0))
        for k in range(2):
            shown = f.on(1, 0.5, delay=0.8 * k)
            y = (430 + 140 * k) * s
            f.text("same text", 420 * s, y, 34 * s, "text", "semibold", alpha=shown)
            f.arrow(560 * s, y, 760 * s, y, "muted", 4 * s, shown, shown)
            f.text("from scratch", 1380 * s, y, 34 * s, "muted", "semibold", alpha=shown)
            f.arrow(1160 * s, y, 1270 * s, y, "muted", 4 * s, shown, shown)
        bubble(f, "What is my name?", 1500 * s, 720 * s, 36 * s, "right", "accent2", INK, f.on(2))
        f.text("?", 1560 * s, 760 * s, 80 * s, "accent4", alpha=f.on(2, delay=0.6))
        app = f.on(3, 0.6)
        f.rect(720 * s, 330 * s, 480 * s, 340 * s, 30 * s, stroke="accent3", width=4 * s, alpha=app, dash=(16 * s, 10 * s))
        f.text("the application", 960 * s, 300 * s, 34 * s, "accent3", "semibold", alpha=app)

    b = phase(f, 4, 8)
    with f.group(alpha=b):
        title(f, "The whole conversation, every time", f.on(4))
        growing = f.since(f.cue(4).start, max(0.5, f.cue(4).end - f.cue(4).start), lambda x: x)
        count = 5 if f.t >= f.cue(5).start else (1 if growing < 0.34 else 3 if growing < 0.67 else 5)
        y = 220 * s
        for k, (who, text) in enumerate(CHAT[:count]):
            shown = f.since(f.cue(4).start + (0 if k == 0 else 0.33 if k < 3 else 0.66) * (f.cue(4).end - f.cue(4).start), 0.4)
            side, x = ("right", 1060 * s) if who == "user" else ("left", 140 * s)
            fill, colour = ("accent2", INK) if who == "user" else ("surface", "text")
            _, h = bubble(f, text, x, y, 30 * s, side, fill, colour, shown, max_w=640 * s)
            y += h + 18 * s
        f.text(f"{count} message{'s' if count > 1 else ''} sent", 600 * s, 960 * s, 34 * s, "accent4", "semibold",
               alpha=f.on(4))  # fmt: skip
        f.arrow(1100 * s, 520 * s, 1260 * s, 520 * s, "muted", 6 * s, f.on(4), f.on(4, 0.6))
        model_box(f, 1280 * s, 420 * s, 360 * s, 200 * s, "the model", "no memory", alpha=f.on(4))
        ans = f.on(6, 0.5, easing=pop)
        bubble(f, "Your name is Anna.", 1280 * s, 680 * s, 36 * s, "left", "surface", GREEN, ans)
        f.label("a longer input", 1460 * s, 900 * s, 40 * s, "accent", alpha=f.on(7, easing=pop))

    c = phase(f, 8)
    with f.group(alpha=c):
        title(f, "The context window", f.on(8))
        grow = f.since(f.cue(9).start, f.cue(9).end - f.cue(9).start, lambda x: x)
        count = 10 + round(4 * grow) if f.t >= f.cue(9).start else 10
        dropped = f.on(9, 0.8, delay=0.6)
        for k in range(14):
            if k >= count:
                continue
            x = (180 + 112 * k) * s
            old = k < count - 8
            alpha = (0.2 if old else 1) if f.t >= f.cue(9).start else 1
            alpha = f.lerp(1, alpha, dropped) * f.on(8, 0.3, delay=0.05 * k)
            f.rect(x, 380 * s, 92 * s, 120 * s, 14 * s, fill="accent2" if k % 2 == 0 else "border", alpha=alpha)
        left = (180 + 112 * (count - 8)) * s - 14 * s
        f.rect(left, 350 * s, 112 * 8 * s + 8 * s, 180 * s, 24 * s, stroke="accent", width=6 * s, alpha=f.on(8))
        f.text("what the model can read", left + 450 * s, 590 * s, 34 * s, "accent", "semibold", alpha=f.on(8))
        f.text("dropped: forgotten", 420 * s, 590 * s, 34 * s, RED, "semibold", alpha=dropped)
        for k, (name, colour, line) in enumerate((("slower", "accent4", 11), ("more expensive", RED, 11))):
            shown = f.on(line, 0.5, delay=0.6 * k)
            y = (760 + 110 * k) * s
            f.text(name, 560 * s, y, 40 * s, colour, "semibold", "right", shown)
            f.rect(600 * s, y - 20 * s, 900 * s * f.on(line, 1.4, delay=0.6 * k), 40 * s, 20 * s, fill=colour, alpha=shown)
        f.text("every message resends the history", f.cx, 680 * s, 36 * s, "muted", "semibold", alpha=f.on(10))


def tokens(f: Frame):
    """6. Tokens and embeddings: token + ization; about 3/4 of a word; vectors; king, queen, bicycle; bank."""
    s = f.u
    a = phase(f, 0, 6)
    with f.group(alpha=a):
        title(f, "Text into numbers, in two steps", f.on(0))
        for k, name in enumerate(("1. tokenizer", "2. embedding")):
            f.label(name, (720 + 480 * k) * s, 240 * s, 40 * s, ["accent2", "accent3"][k], alpha=f.on(0, delay=0.4 + 0.4 * k))
        words = ["The", "aliens", "come"]
        for k, word in enumerate(words):
            f.label(word, (640 + 260 * k) * s, 420 * s, 44 * s, "accent2", alpha=f.on(2, 0.4, delay=0.2 * k))
        f.text("tokenization", f.cx, 600 * s, 64 * s, "text", alpha=f.on(1) * (1 - f.on(3, 0.3)))
        split = f.on(3, 0.6)
        f.label("token", f.cx - 160 * s * split - 60 * s, 600 * s, 56 * s, "accent2", alpha=split)
        f.label("ization", f.cx + 160 * s * split + 30 * s, 600 * s, 56 * s, "accent2", alpha=split)
        f.text("1 token = about 3/4 of a word", f.cx, 780 * s, 44 * s, "accent4", alpha=f.on(4))
        f.text("limits and prices: counted in tokens", f.cx, 880 * s, 40 * s, "muted", "semibold", alpha=f.on(5))

    b = phase(f, 6, 11)
    with f.group(alpha=b):
        title(f, "Each token, a vector", f.on(6) * (1 - f.on(8, 0.4)))
        title(f, "The embedding: one point per token", f.on(8, 0.4), colour="accent3")
        # the vector: a token and its list of numbers (illustrative values)
        f.label("king", 300 * s, 280 * s, 40 * s, "accent3", alpha=f.on(6, 0.4))
        for j in range(6):
            f.text(digits(j), 300 * s, (360 + 56 * j) * s, 32 * s, "text", "regular",
                   alpha=f.on(6, 0.3, delay=0.5 + 0.1 * j), mono=True)
        f.text("...", 300 * s, 700 * s, 32 * s, "muted", alpha=f.on(6, delay=1.2), mono=True)
        f.text("a vector", 300 * s, 790 * s, 38 * s, "accent3", "semibold", alpha=f.on(6, delay=1.2))
        # the space: a few of its thousands of dimensions, drawn as three axes
        ox, oy = 820 * s, 820 * s
        space = f.on(7, 0.6)
        for dx, dy in ((900, 0), (0, -600), (-260, 170)):
            f.arrow(ox, oy, ox + dx * s, oy + dy * s, "muted", 4 * s, space, f.on(7, 0.8))
        f.text("thousands of dimensions", 1500 * s, 870 * s, 32 * s, "muted", "semibold", alpha=space)
        kx, ky = ox + 300 * s, oy - 380 * s
        f.arrow(420 * s, 520 * s, kx - 30 * s, ky + 10 * s, "accent3", 4 * s, f.on(7, 0.5, delay=0.8),
                f.on(7, 0.8, delay=0.8))
        f.circle(kx, ky, 16 * s, fill="accent3", alpha=f.on(7, 0.4, delay=1.4, easing=pop))
        many = f.on(8, 1.6)
        for k in range(60):  # the other tokens' points: illustrative positions
            u = (math.sin(k * 7.13) + 1) / 2
            v = (math.sin(k * 3.71 + 1.3) + 1) / 2
            f.circle(ox + (60 + 780 * u) * s, oy - (60 + 500 * v) * s, 7 * s, fill="accent2",
                     alpha=0.7 * clamp(many * 60 - k))
        f.label("learned in training", 1500 * s, 210 * s, 36 * s, "accent4", alpha=f.on(9, easing=pop))
        near = f.on(10, 0.5)
        qx, qy, bx, by = kx + 70 * s, ky + 50 * s, ox + 820 * s, oy - 100 * s
        f.circle(qx, qy, 16 * s, fill="accent3", alpha=near)
        f.circle(bx, by, 16 * s, fill="accent5", alpha=near)
        f.text("king", kx - 26 * s, ky - 30 * s, 36 * s, "accent3", "semibold", "right", f.on(10, 0.4))
        f.text("queen", qx + 26 * s, qy + 10 * s, 36 * s, "accent3", "semibold", "left", near)
        f.text("bicycle", bx - 26 * s, by - 40 * s, 36 * s, "accent5", "semibold", "right", near)
        f.text("similar meaning, nearby points", 1250 * s, 960 * s, 34 * s, "text", "semibold",
               alpha=f.on(10, delay=1.0))

    c = phase(f, 11)
    with f.group(alpha=c):
        title(f, "Attention adjusts the numbers", f.on(11))
        for k, (phrase, other, line) in enumerate((("river bank", "river", 12), ("bank account", "account", 13))):
            x0 = (560 + 800 * k) * s
            shown = f.on(11 if k == 0 else 13, 0.5)
            bank_x = x0 + (90 if k == 0 else -110) * s
            other_x = x0 + (-140 if k == 0 else 120) * s
            f.text(other, other_x, 360 * s, 52 * s, "text", "semibold", alpha=shown)
            f.text("bank", bank_x, 360 * s, 52 * s, "accent4", "semibold", alpha=shown)
            pts = [(f.lerp(other_x, bank_x, t_ / 20), 310 * s - 70 * s * math.sin(math.pi * t_ / 20)) for t_ in range(21)]
            f.path(pts, "accent", 5 * s, f.on(line, 0.6), f.on(line, 0.8))
            for j in range(5):
                f.text(digits(j + 60 + 9 * k), bank_x, (470 + 56 * j) * s, 32 * s, "accent4", "regular",
                       alpha=f.on(line, 0.3, delay=0.6 + 0.08 * j), mono=True)  # fmt: skip
        f.text("one word, two meanings, two vectors", f.cx, 880 * s, 38 * s, "muted", "semibold",
               alpha=f.on(13, delay=1.2))  # fmt: skip


def parameters(f: Frame):
    """7. What 7 billion parameters means: two files; 14 GB to about 4; quantization; local AI since 2023."""
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        for k, name in enumerate(("Llama 7B", "Mistral 7B", "Llama 70B")):
            x = (520 + 440 * k) * s
            f.label(name, x, 240 * s, 52 * s, "accent2", alpha=f.on(0, 0.4, delay=0.8 * k, easing=pop))
            if f.t >= f.cue(1).start:
                f.circle(x + (f.measure(name, 52 * s, "semibold") - f.measure("B", 52 * s, "semibold")) / 2, 240 * s, 40 * s, stroke="accent4",
                         width=5 * s, alpha=f.on(1, 0.5))  # fmt: skip
        f.text("B = billions of parameters", f.cx, 380 * s, 52 * s, "accent4", alpha=f.on(1, delay=0.5))
        mini_line(f, 560 * s, 640 * s, 220 * s, f.on(2))
        f.text("2 numbers", 560 * s, 820 * s, 44 * s, "accent", alpha=f.on(2))
        f.text("weights and biases", f.cx, 900 * s, 34 * s, "muted", "semibold", alpha=f.on(2, delay=0.6))
        f.text("7,000,000,000", 1320 * s, 640 * s, 96 * s, "accent4", alpha=f.on(3, easing=pop))
        f.text("set during training", 1320 * s, 740 * s, 36 * s, "muted", "semibold", alpha=f.on(3, delay=0.5))

    b = phase(f, 4, 6)
    with f.group(alpha=b):
        title(f, "An open model: two parts", f.on(4))
        file_icon(f, 460 * s, 280 * s, 460 * s, 560 * s, "", "accent", f.on(5, 0.5))
        number_grid(f, 500 * s, 360 * s, 3, 9, 28 * s, f.on(5, 0.5), appear=f.on(5, 1.4))
        f.text("the parameters", 690 * s, 900 * s, 40 * s, "accent", alpha=f.on(5))
        g = f.on(5, 0.6, delay=1.4, easing=pop)
        gear(f, 1300 * s, 540 * s, 90 * s * max(g, 0.01), g, f.t * 1.5)
        f.text("a program", 1300 * s, 760 * s, 40 * s, "accent4", "semibold", alpha=g)
        f.text("that runs them", 1300 * s, 810 * s, 40 * s, "accent4", "semibold", alpha=g)

    b2 = phase(f, 6, 10)
    with f.group(alpha=b2):
        title(f, "On Hugging Face: a folder", f.on(6) * (1 - f.on(8, 0.4)))
        title(f, "Or a single file", f.on(8, 0.4))
        x, y, w, h = 140 * s, 250 * s, 980 * s, 620 * s
        folder = f.on(6, 0.5)
        f.rect(x, y - 30 * s, 260 * s, 60 * s, 16 * s, fill="accent2", alpha=folder * 0.6)
        f.rect(x, y, w, h, 24 * s, fill="surface", stroke="accent2", width=4 * s, alpha=folder)
        rows = [("model-00001-of-00004.safetensors", 6, 0.3), ("model-00002-of-00004.safetensors", 6, 0.6),
                ("model-00003-of-00004.safetensors", 6, 0.9), ("model-00004-of-00004.safetensors", 6, 1.2),
                ("tokenizer.json", 7, 0.0), ("config.json", 7, 1.6)]  # fmt: skip
        for k, (name, line, delay) in enumerate(rows):
            shown = f.on(line, 0.4, delay=delay)
            ry = y + (70 + 90 * k + (30 if k >= 4 else 0)) * s
            f.text(name, x + 50 * s, ry, 32 * s, "accent" if k < 4 else "accent3", "regular", "left", shown, mono=True)
        f.text("the weights", x + w - 40 * s, y + 205 * s, 34 * s, "accent", "semibold", "right", f.on(6, delay=1.2))
        f.text("vocabulary", x + w - 40 * s, y + 460 * s, 34 * s, "accent3", "semibold", "right", f.on(7, delay=0.4))
        f.text("configuration", x + w - 40 * s, y + 550 * s, 34 * s, "accent3", "semibold", "right", f.on(7, delay=1.8))
        one = f.on(8, 0.6)
        f.arrow(1150 * s, 560 * s, 1260 * s, 560 * s, "muted", 5 * s, one, one)
        file_icon(f, 1300 * s, 360 * s, 420 * s, 400 * s, "model.gguf", "accent4", one, size=44)
        f.text("llama.cpp, Ollama", 1510 * s, 820 * s, 36 * s, "accent4", "semibold", alpha=one)
        f.label("the files are the model", f.cx, 980 * s, 44 * s, "text", alpha=f.on(9, easing=pop))

    c = phase(f, 10, 16)
    with f.group(alpha=c):
        title(f, "The size of a 7B model", f.on(10) * (1 - f.on(13, 0.4)))
        title(f, "Quantization: fewer bits per number", f.on(13, 0.4), colour="accent")
        for k, (bits, gb, label) in enumerate(SIZES):
            line = 11 if k == 0 else 12
            shown = f.on(line, 0.4, delay=0 if k in (0, 2) else 1.2)
            y = (290 + 90 * k) * s
            f.text(bits, 400 * s, y, 40 * s, "text", "semibold", "right", shown)
            f.rect(440 * s, y - 24 * s, 980 * s * gb / 14 * f.on(line, 0.8), 48 * s, 24 * s,
                   fill="accent4" if k == 2 else "accent2", alpha=shown)  # fmt: skip
            f.text(label, 440 * s + 980 * s * gb / 14 + 24 * s, y, 36 * s, "muted", "semibold", "left", shown)
        photo = f.on(14, 0.5)
        landscape(f, 400 * s, 690 * s, 300 * s, 210 * s, 0, photo)
        f.arrow(730 * s, 795 * s, 860 * s, 795 * s, "muted", 5 * s, photo, photo)
        landscape(f, 890 * s, 690 * s, 300 * s, 210 * s, 14, f.on(14, 0.5, delay=0.8))
        f.text("smaller, still recognizable", 1040 * s, 950 * s, 32 * s, "muted", "semibold", alpha=f.on(14, delay=0.8))
        laptop(f, 1560 * s, 860 * s, 280 * s, f.on(15, 0.5))
        f.text("4-bit", 1560 * s, 770 * s, 44 * s, "accent3", alpha=f.on(15, 0.5))
        f.text("fits on a laptop", 1560 * s, 950 * s, 32 * s, "accent3", "semibold", alpha=f.on(15, delay=0.4))

    d = phase(f, 16)
    with f.group(alpha=d):
        title(f, "Local AI", f.on(16), colour="accent")
        steps = [("February 2023", "Meta's Llama weights spread", 17, 0.0, "accent2"),
                 ("llama.cpp", "Georgi Gerganov: on a laptop", 18, 0.0, "accent3"),
                 ("Ollama", "one command", 18, 2.2, "accent4"),
                 ("Hugging Face", "the GitHub of models", 19, 0.0, "accent5")]  # fmt: skip
        f.line(260 * s, 560 * s, 1660 * s, 560 * s, "border", 5 * s, f.on(16), f.on(16, 1.0))
        for k, (name, what, line, delay, colour) in enumerate(steps):
            x = (360 + 400 * k) * s
            shown = f.on(line, 0.5, delay=delay, easing=pop)
            f.circle(x, 560 * s, 18 * s * max(shown, 0.01), fill=colour, alpha=shown)
            f.text(name, x, 470 * s, 44 * s, colour, alpha=shown)
            f.text(what, x, 650 * s, 30 * s, "muted", "semibold", alpha=shown, max_width=360 * s)
        laptop(f, f.cx, 900 * s, 200 * s, f.on(18, 0.5))


def encoder_decoder(f: Frame):
    """8. Encoder and decoder: Hello World → Ciao Mondo; encoder-only BERT, decoder-only GPT and Llama."""
    s = f.u
    a = phase(f, 0, 7)
    with f.group(alpha=a):
        f.text("2017: the Transformer, built for translation", f.cx, 120 * s, 56 * s, alpha=f.on(0))
        f.label("Hello World", 420 * s, 880 * s, 44 * s, "text", alpha=f.on(1))
        f.arrow(420 * s, 840 * s, 420 * s, 690 * s, "muted", 5 * s, f.on(2), f.on(2, 0.5))
        model_box(f, 250 * s, 470 * s, 340 * s, 200 * s, "Encoder", "reads it all", "accent3", f.on(2))
        meaning = f.on(3, 0.6)
        f.arrow(600 * s, 570 * s, 680 * s, 570 * s, "accent3", 5 * s, meaning, meaning)
        number_grid(f, 700 * s, 500 * s, 2, 4, 28 * s, meaning, "accent3", appear=f.on(3, 1.0))
        f.text("meaning", 790 * s, 450 * s, 34 * s, "accent3", "semibold", alpha=meaning)
        f.arrow(900 * s, 570 * s, 1000 * s, 570 * s, "accent3", 5 * s, f.on(4), f.on(4, 0.5))
        model_box(f, 1020 * s, 470 * s, 340 * s, 200 * s, "Decoder", "one token at a time", "accent2", f.on(4))
        out = [("Ciao", 1240), ("Mondo", 1480), ("end", 1700)]
        for k, (word, x) in enumerate(out):
            shown = f.on(6, 0.4, delay=0.7 * k, easing=pop)
            f.label(word, x * s, 300 * s, 44 * s, "accent4" if k == 2 else "accent2", alpha=shown)
        f.arrow(1190 * s, 460 * s, 1220 * s, 350 * s, "muted", 5 * s, f.on(6), f.on(6, 0.5))
        back = f.on(5, 0.6)
        f.path([(1600 * s, 330 * s), (1600 * s, 760 * s), (1190 * s, 760 * s), (1190 * s, 690 * s)], "accent2",
               4 * s, back, back, dash=(14 * s, 10 * s))  # fmt: skip
        f.text("what it has already written", 1400 * s, 810 * s, 32 * s, "accent2", "semibold", alpha=back)

    b = phase(f, 7)
    with f.group(alpha=b):
        title(f, "Each half works on its own", f.on(7))
        cols = [("Encoder only", "understanding, search", "BERT (Google, 2018)", "accent3", 8),
                ("Encoder + decoder", "translating, summarizing", "the original Transformer", "muted", 7),
                ("Decoder only", "continues a text", "GPT, Llama, ChatGPT", "accent2", 9)]  # fmt: skip
        for k, (name, does, example, colour, line) in enumerate(cols):
            x = (160 + 560 * k) * s
            shown = f.on(line, 0.5) if k != 1 else f.on(7, 0.5, delay=0.6)
            lit = k == 2 and f.t >= f.cue(9).start
            f.rect(x, 240 * s, 480 * s, 380 * s, 24 * s, fill="surface", stroke=colour if lit else "border",
                   width=(6 if lit else 2) * s, alpha=shown)  # fmt: skip
            f.text(name, x + 240 * s, 310 * s, 44 * s, colour if colour != "muted" else "text", alpha=shown)
            f.text(does, x + 240 * s, 420 * s, 32 * s, "muted", "semibold", alpha=shown)
            f.text(example, x + 240 * s, 530 * s, 34 * s, "text", "semibold", alpha=shown)
            if lit:
                f.glow(x + 240 * s, 430 * s, 300 * s, "accent2", 0.18)
        cont = f.on(10, 0.5)
        f.label("your question", 620 * s, 760 * s, 40 * s, "accent2", alpha=cont)
        reply = typed("the model continues it, one token at a time", f.on(10, 2.0, delay=0.6, easing=lambda x: x))
        f.text(reply, 800 * s, 760 * s, 36 * s, "text", "semibold", "left", cont)
        f.text("I was born in the year... 1632", f.cx, 900 * s, 40 * s, "accent4", "semibold", alpha=f.on(11))


def base_and_chat(f: Frame):
    """9. Base and chat models: questions continued with more questions; two more phases; look for Instruct."""
    s = f.u
    a = phase(f, 0, 5)
    with f.group(alpha=a):
        title(f, "Why it answers instead of rambling", f.on(0))
        model_box(f, 760 * s, 300 * s, 400 * s, 180 * s, "base model", "predicts the next word", "accent2", f.on(1))
        bubble(f, "What is the capital of France?", 120 * s, 360 * s, 34 * s, "left", "accent2", INK, f.on(2))
        for k, q in enumerate(("What is the capital of Germany?", "What is the capital of Spain?")):
            bubble(f, q, 1260 * s, (300 + 110 * k) * s, 34 * s, "left", "surface", "muted", f.on(3, 0.4, delay=0.9 * k))
        f.arrow(1170 * s, 390 * s, 1240 * s, 360 * s, "muted", 4 * s, f.on(3), f.on(3, 0.5))
        f.text("on the internet, questions come in lists", f.cx, 700 * s, 40 * s, "muted", "semibold", alpha=f.on(4))
        f.label("it continues the text", f.cx, 820 * s, 44 * s, "accent4", alpha=f.on(4, delay=1.2, easing=pop))

    b = phase(f, 5, 10)
    with f.group(alpha=b):
        title(f, "Trained further, in two phases", f.on(5))
        with f.group(alpha=f.on(6, 0.5)):
            f.card(140 * s, 240 * s, 760 * s, 200 * s, "1. Instruction tuning", "questions paired with good answers",
                   "accent3", size=44 * s)  # fmt: skip
        with f.group(alpha=f.on(7, 0.5)):
            f.card(1020 * s, 240 * s, 760 * s, 200 * s, "2. Human feedback", "people mark the better answer", "accent4",
                   size=44 * s)  # fmt: skip
        for k in range(2):
            shown = f.on(7, 0.4, delay=0.8 + 0.3 * k)
            f.rect((1080 + 340 * k) * s, 480 * s, 300 * s, 110 * s, 16 * s, fill="surface", stroke="border", width=2 * s,
                   alpha=shown)  # fmt: skip
            f.text(f"answer {'AB'[k]}", (1230 + 340 * k) * s, 535 * s, 34 * s, "text", "semibold", alpha=shown)
        check(f, 1570 * s, 640 * s, 60 * s, alpha=f.on(7, 0.4, delay=1.6), progress=f.on(7, 0.5, delay=1.6))
        for k, trait in enumerate(("polite", "refuses harmful requests", "\u201cI'm not sure\u201d")):
            f.label(trait, (460 + 500 * k) * s, 760 * s, 38 * s, "accent", alpha=f.on(8, 0.4, delay=0.9 * k, easing=pop))
        f.text("= an instruct, or chat, model", f.cx, 900 * s, 52 * s, "accent", alpha=f.on(9, easing=pop))

    c = phase(f, 10)
    with f.group(alpha=c):
        title(f, "Look for Instruct, or Chat, in the name", f.on(10))
        file_icon(f, 340 * s, 330 * s, 520 * s, 340 * s, "Llama-3-8B", "muted", f.on(10, 0.5), size=44)
        f.text("base model", 600 * s, 740 * s, 40 * s, "muted", "semibold", alpha=f.on(10, 0.5))
        file_icon(f, 1060 * s, 330 * s, 520 * s, 340 * s, "Llama-3-8B-Instruct", "accent", f.on(10, 0.5, delay=0.8),
                  size=40)  # fmt: skip
        f.text("the one you want", 1320 * s, 740 * s, 40 * s, "accent", "semibold", alpha=f.on(10, delay=1.4))
        f.text("or -chat, as in Llama-2-7b-chat", 1320 * s, 790 * s, 30 * s, "muted", "semibold", alpha=f.on(10, delay=1.4))
        check(f, 1320 * s, 880 * s, 90 * s, alpha=f.on(10, delay=1.4), progress=f.on(10, 0.6, delay=1.4))


def recap(f: Frame):
    """10. Recap: not a mind but a function in a file; the loop, the application, the training; the next episode."""
    s = f.u
    a = phase(f, 0, 4)
    with f.group(alpha=a):
        chat_window(f, 140 * s, 220 * s, 700 * s, 640 * s)
        bubble(f, "Hi! Are you there?", 790 * s, 320 * s, 36 * s, "right", "accent2", INK)
        f.person(490 * s, 600 * s, 200 * s, "muted", 0.5 * (1 - f.on(1, 0.5)))
        cross(f, 490 * s, 600 * s, 160 * s, alpha=f.on(0, delay=1.0) * (1 - f.on(1, 0.5)))
        f.text("not a mind", 490 * s, 760 * s, 40 * s, RED, "semibold", alpha=f.on(0, delay=1.0) * (1 - f.on(1, 0.5)))
        items = [("a file of billions of numbers", "the model", 1, 0.0, "accent"),
                 ("a loop", "the answers", 2, 0.0, "accent2"),
                 ("the resent conversation", "the memory", 2, 1.4, "accent3"),
                 ("extra training", "the manners", 3, 0.0, "accent4")]  # fmt: skip
        for k, (what, gives, line, delay, colour) in enumerate(items):
            shown = f.on(line, 0.5, delay=delay)
            y = (290 + 160 * k) * s
            f.text(gives, 980 * s, y - 28 * s, 30 * s, "muted", "semibold", "left", shown)
            f.text(what, 980 * s, y + 20 * s, 48 * s, colour, "bold", "left", shown)

    b = phase(f, 4)
    with f.group(alpha=b):
        f.text("Next episode", f.cx, 300 * s, 44 * s, "muted", "semibold", alpha=f.on(4))
        f.text("Choosing and Using an AI Model", f.cx, 400 * s, 76 * s, "accent", alpha=f.on(4, delay=0.3))
        f.rect(510 * s, 560 * s, 900 * s, 200 * s, 24 * s, fill="surface", stroke="border", width=2 * s, alpha=f.on(5))
        f.text("The full article", f.cx, 620 * s, 36 * s, "muted", "semibold", alpha=f.on(5))
        f.text("What a Large Language Model Is", f.cx, 690 * s, 52 * s, "text", alpha=f.on(5))
        f.text("code4projects.org", f.cx, 850 * s, 56 * s, "accent", alpha=f.on(5, delay=0.4))


# ------------------------------------------------------------------------------------------- the short (9:16)


def short_function(f: Frame):
    """1. What ChatGPT really is: not a mind, a function; text goes in, the next token comes out."""
    s = f.u
    d = f.cue(0).end - f.cue(0).start
    f.text("ChatGPT is...", f.cx, 230 * s, 64 * s, "text", alpha=f.on(0))
    f.text("a mind", f.cx, 370 * s, 90 * s, "muted", alpha=f.on(0, delay=d * 0.4))
    strike(f, "a mind", f.cx, 370 * s, 90 * s, f.on(0, 0.3, delay=d * 0.55), f.on(0, 0.4, delay=d * 0.55))
    f.text("a function", f.cx, 520 * s, 120 * s, "accent", alpha=f.on(0, 0.5, delay=d * 0.72, easing=pop))
    box = f.on(1, 0.5)
    f.rect(340 * s, 770 * s, 400 * s, 150 * s, 24 * s, fill="surface", stroke="accent", width=5 * s, alpha=box)
    f.text("f", f.cx, 845 * s, 80 * s, "accent", alpha=box, mono=True)
    f.arrow(f.cx, 690 * s, f.cx, 760 * s, "muted", 5 * s, box, f.on(1, 0.5, delay=0.4))
    f.arrow(f.cx, 930 * s, f.cx, 1000 * s, "muted", 5 * s, box, f.on(1, 0.5, delay=1.2))
    vague = f.on(1, 0.4) * (1 - f.on(2, 0.4))
    f.text("something in", f.cx, 655 * s, 44 * s, "muted", "semibold", alpha=vague)
    f.text("something out", f.cx, 1045 * s, 44 * s, "muted", "semibold", alpha=vague * f.on(1, 0.4, delay=1.2))
    sharp = f.on(2, 0.4)
    f.text("text", f.cx, 655 * s, 48 * s, "text", "semibold", alpha=sharp)
    f.label("the next token", f.cx, 1050 * s, 48 * s, "accent2", alpha=f.on(2, 0.5, delay=1.2, easing=pop))


def short_tokens(f: Frame):
    """2. Tokens: pieces of text, often whole words; tokenization becomes token + ization; each one a vector."""
    s = f.u
    title(f, "Tokens", f.on(0), 200)
    for k, (word, x) in enumerate((("The", 260), ("aliens", 520), ("come", 790))):
        f.label(word, x * s, 340 * s, 48 * s, "accent3", alpha=f.on(0, 0.4, delay=0.5 + 0.3 * k, easing=pop))
    f.text("a piece of text, often a word", f.cx, 440 * s, 38 * s, "muted", "semibold", alpha=f.on(0, delay=1.4))
    split = f.on(1, 0.5, delay=2.0)
    f.text("tokenization", f.cx, 590 * s, 84 * s, "text", alpha=f.on(1, 0.4) * (1 - 0.7 * split))
    for k, (word, x) in enumerate((("token", 390), ("ization", 690))):
        f.label(word, x * s, 720 * s, 52 * s, "accent2", alpha=f.on(1, 0.4, delay=2.0 + 0.4 * k, easing=pop))
    for k, x in enumerate((390, 690)):
        shown = f.on(2, 0.4, delay=0.6 * k)
        f.arrow(x * s, 765 * s, x * s, 805 * s, "muted", 4 * s, shown, shown, head=14 * s)
        number_grid(f, (x - 48) * s, 840 * s, 1, 5, 30 * s, shown, "accent2", appear=f.on(2, 1.2, delay=0.6 * k),
                    seed=40 * k)  # fmt: skip
    f.text("a list of numbers", f.cx, 1110 * s, 38 * s, "accent2", "semibold", alpha=f.on(2, delay=1.8))


def short_predict(f: Frame):
    """3. It predicts the next token: The aliens come from another… planet 97%, galaxy 2%."""
    s = f.u
    title(f, "It predicts the next token", f.on(0), 200, size=56)
    f.text("The aliens come", f.cx, 320 * s, 52 * s, "text", "semibold", alpha=f.on(0, delay=0.3))
    f.text("from another...", f.cx, 390 * s, 52 * s, "text", "semibold", alpha=f.on(0, delay=0.3))
    f.arrow(f.cx, 430 * s, f.cx, 500 * s, "muted", 5 * s, f.on(0, delay=0.8), f.on(0, 0.5, delay=0.8))
    model_box(f, 340 * s, 510 * s, 400 * s, 140 * s, "the function", alpha=f.on(0, delay=0.6))
    f.arrow(f.cx, 660 * s, f.cx, 710 * s, "muted", 5 * s, f.on(1), f.on(1, 0.5))
    lit = 0 if f.t >= f.cue(2).start else -1
    prob_bars(f, 440 * s, 750 * s, 400 * s, 44, appear=lambda k: f.on(1, 0.4, delay=0.4 + 0.3 * k), lit=lit, gap=85)
    f.text("... every token it knows", f.cx, 1095 * s, 36 * s, "muted", "semibold", alpha=f.on(1, delay=1.8))
    if lit == 0:
        f.glow(640 * s, 750 * s, 180 * s, "accent", 0.25 * f.on(2, 0.5))


def short_loop(f: Frame):
    """4. A loop writes the answer: planet is added, the function is called again; temperature."""
    s = f.u
    prompt = "The aliens come from another"
    full = "The aliens come from another planet, far beyond our galaxy."  # the words after planet only illustrate
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "A loop writes the answer", f.on(0), 200, size=56)
        picked = f.on(0, 0.5, delay=0.6, easing=pop)
        added = f.on(0, 0.4, delay=1.8)
        if f.t >= f.cue(2).start:
            line = typed(full, 0.6 + 0.4 * f.on(2, 2.6, easing=lambda x: x))
        else:
            line = prompt + (" planet" if added > 0.5 else "")
        f.text(line, f.cx, 330 * s, 50 * s, "text", "semibold", alpha=f.on(0), max_width=760 * s)
        f.arrow(f.cx, 420 * s, f.cx, 500 * s, "muted", 5 * s, f.on(0))
        model_box(f, 340 * s, 510 * s, 400 * s, 140 * s, "the function", alpha=f.on(0))
        f.arrow(f.cx, 660 * s, f.cx, 740 * s, "muted", 5 * s, f.on(0), f.on(0, 0.4, delay=0.3))
        f.label("planet", f.cx, 790 * s, 48 * s, "accent", alpha=picked)
        loop = f.on(1, 0.9)
        f.path([(650 * s, 790 * s), (900 * s, 790 * s), (900 * s, 460 * s), (575 * s, 460 * s)], "accent", 6 * s,
               loop, loop)  # fmt: skip
        f.text("again", 920 * s, 625 * s, 40 * s, "accent", "semibold", "left", loop)
        f.label("token after token", f.cx, 960 * s, 48 * s, "accent2", alpha=f.on(2, 0.5, delay=0.4, easing=pop))

    b = phase(f, 3)
    with f.group(alpha=b):
        title(f, "Temperature", f.on(3), 200)
        hot = f.on(4, 1.0)
        value = 0.15 + 0.7 * hot
        cx, cy, r = f.cx, 520 * s, 200 * s
        arc = [(cx + r * math.cos(math.pi + k / 30 * math.pi), cy + r * math.sin(math.pi + k / 30 * math.pi))
               for k in range(31)]  # fmt: skip
        f.path(arc, "border", 20 * s, f.on(3))
        f.path(arc[: max(2, round(31 * value))], "accent4" if value < 0.5 else RED, 20 * s, f.on(3))
        angle = math.pi + value * math.pi
        f.line(cx, cy, cx + r * 0.8 * math.cos(angle), cy + r * 0.8 * math.sin(angle), "text", 8 * s, f.on(3))
        f.circle(cx, cy, 18 * s, fill="text", alpha=f.on(3))
        f.text("low", cx - r, cy + 50 * s, 34 * s, "muted", "semibold", alpha=f.on(3))
        f.text("high", cx + r, cy + 50 * s, 34 * s, "muted", "semibold", alpha=f.on(3))
        lit = 1 if (f.t >= f.cue(4).start + 0.8 and (f.t * 0.8) % 2 < 1) else 0
        prob_bars(f, 440 * s, 730 * s, 420 * s, 40, f.on(3, delay=0.6), lit=lit, gap=70, items=BARS[:3])
        for k, ending in enumerate(("...another planet.", "...another galaxy.")):
            f.text(ending, f.cx, (1000 + 64 * k) * s, 42 * s, "text", "semibold", alpha=f.on(4, 0.4, delay=0.8 + 0.6 * k))


def short_memory(f: Frame):
    """5. Its memory is an illusion: no memory; the app resends the whole conversation; Your name is Anna."""
    s = f.u
    a = phase(f, 0, 2)
    with f.group(alpha=a):
        title(f, "A function has no memory", f.on(0), 200, size=56)
        model_box(f, 290 * s, 330 * s, 500 * s, 200 * s, "the function", "no memory", alpha=f.on(0))
        for k in range(2):
            f.text(f"call {k + 1}: from scratch", f.cx, (620 + 70 * k) * s, 42 * s, "muted", "semibold",
                   alpha=f.on(0, 0.4, delay=1.6 + 0.6 * k))  # fmt: skip
        bubble(f, "What is my name?", 1000 * s, 790 * s, 46 * s, "right", "accent2", INK, f.on(1))
        f.text("?", 200 * s, 850 * s, 130 * s, "accent4", alpha=f.on(1, delay=0.8))

    b = phase(f, 2)
    with f.group(alpha=b):
        title(f, "The whole conversation, every time", f.on(2), 200, size=46)
        growing = f.since(f.cue(2).start, max(0.5, f.cue(2).end - f.cue(2).start), lambda x: x)
        count = 5 if f.t >= f.cue(3).start else (1 if growing < 0.34 else 3 if growing < 0.67 else 5)
        y = 270 * s
        for who, text in CHAT[:count]:
            side, x = ("right", 1000 * s) if who == "user" else ("left", 80 * s)
            fill, colour = ("accent2", INK) if who == "user" else ("surface", "text")
            _, h = bubble(f, text, x, y, 32 * s, side, fill, colour, 1.0, max_w=640 * s)
            y += h + 14 * s
        f.text(f"{count} message{'s' if count > 1 else ''} sent", f.cx, 775 * s, 40 * s, "accent4", "semibold",
               alpha=f.on(2))  # fmt: skip
        model_box(f, 80 * s, 830 * s, 380 * s, 140 * s, "the function", alpha=f.on(3))
        f.arrow(470 * s, 900 * s, 550 * s, 900 * s, "muted", 5 * s, f.on(3, delay=0.8), f.on(3, 0.4, delay=0.8))
        bubble(f, "Your name is Anna.", 570 * s, 865 * s, 38 * s, "left", "surface", GREEN,
               f.on(3, 0.5, delay=1.2, easing=pop))  # fmt: skip
        f.label("an illusion: a longer input", f.cx, 1080 * s, 46 * s, "accent", alpha=f.on(4, 0.5, delay=0.6, easing=pop))


def short_file(f: Frame):
    """6. A file of numbers: the parameters, 7B = 7,000,000,000, about 4 GB at 4 bits; a program beside it."""
    s = f.u
    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "The model is a file", f.on(0), 200, size=56)
        f.glow(f.cx, 500 * s, 300 * s, "accent", 0.25 * f.on(1))
        file_icon(f, 340 * s, 260 * s, 400 * s, 480 * s, "", "accent", f.on(0, delay=0.5))
        number_grid(f, 372 * s, 370 * s, 3, 7, 30 * s, colour="accent", appear=f.on(1, 2.2))
        f.text("the parameters", f.cx, 800 * s, 50 * s, "accent", alpha=f.on(1, delay=2.0))
        f.text("7B = 7,000,000,000", f.cx, 890 * s, 56 * s, "text", alpha=f.on(2))
        f.text("about 4 GB at 4 bits", f.cx, 970 * s, 44 * s, "accent3", "semibold", alpha=f.on(2, delay=2.2))

    b = phase(f, 3)
    with f.group(alpha=b):
        title(f, "A file, and a program", f.on(3), 200, size=56)
        file_icon(f, 110 * s, 300 * s, 330 * s, 420 * s, "", "accent")
        number_grid(f, 140 * s, 410 * s, 2, 6, 30 * s, colour="accent")
        f.text("the numbers", 275 * s, 770 * s, 42 * s, "accent", "semibold")
        gear(f, 770 * s, 510 * s, 120 * s, f.on(3, delay=1.0), turn=f.t * 0.8)
        f.text("a program", 770 * s, 770 * s, 42 * s, "accent4", "semibold", alpha=f.on(3, delay=1.0))
        joined = f.on(3, 0.6, delay=2.2)
        f.arrow(275 * s, 810 * s, 500 * s, 930 * s, "muted", 5 * s, joined, joined)
        f.arrow(770 * s, 810 * s, 580 * s, 930 * s, "muted", 5 * s, joined, joined)
        f.label("the next token", f.cx, 1000 * s, 50 * s, "accent2", alpha=f.on(3, 0.5, delay=2.8, easing=pop))


def short_decoder(f: Frame):
    """7. Inside: an encoder that reads, a decoder that writes; Hello World → Ciao Mondo; chat models: the decoder."""
    s = f.u
    first = f.on(1, 0.5)
    second = f.on(1, 0.5, delay=2.2)
    dim = f.on(3, 0.6)
    model_box(f, 80 * s, 400 * s, 400 * s, 180 * s, "Encoder", "reads", "accent3", first * (1 - 0.75 * dim))
    if dim:
        cross(f, 450 * s, 410 * s, 70 * s, alpha=f.on(3, 0.4, delay=0.4))
    f.glow(800 * s, 490 * s, 260 * s, "accent2", 0.25 * dim)
    model_box(f, 600 * s, 400 * s, 400 * s, 180 * s, "Decoder", "writes, token by token", "accent2", second)

    a = phase(f, 0, 3)
    with f.group(alpha=a):
        title(f, "The first Transformer", f.on(0), 200, size=56)
        f.text("two halves", f.cx, 290 * s, 44 * s, "muted", "semibold", alpha=f.on(0, delay=0.8))
        f.arrow(490 * s, 490 * s, 590 * s, 490 * s, "muted", 5 * s, second, second)
        f.label("Hello World", 280 * s, 730 * s, 46 * s, "text", alpha=f.on(2, 0.4, delay=0.6))
        f.arrow(280 * s, 690 * s, 280 * s, 595 * s, "muted", 5 * s, f.on(2, delay=0.6), f.on(2, 0.4, delay=0.8))
        f.arrow(800 * s, 595 * s, 800 * s, 690 * s, "muted", 5 * s, f.on(2, delay=1.8), f.on(2, 0.4, delay=1.8))
        f.label("Ciao Mondo", 800 * s, 730 * s, 46 * s, "accent2", alpha=f.on(2, 0.4, delay=2.2, easing=pop))
        f.text("a translator", f.cx, 860 * s, 44 * s, "accent4", "semibold", alpha=f.on(2))

    b = phase(f, 3)
    with f.group(alpha=b):
        title(f, "Chat models: only the decoder", f.on(3), 200, size=52)
        bubble(f, "What is a token?", 1000 * s, 660 * s, 40 * s, "right", "accent2", INK, f.on(4))
        reply = typed("A token is a piece of text...", f.on(4, 1.6, delay=1.4, easing=lambda x: x))
        if reply:
            bubble(f, reply, 80 * s, 790 * s, 40 * s, "left", "surface", "text", 1.0, max_w=800 * s)
        f.label("it continues the text", f.cx, 1060 * s, 46 * s, "accent", alpha=f.on(4, 0.5, delay=2.4, easing=pop))


def short_end(f: Frame):
    """8. A function, a file, a loop; the full video on the channel."""
    s = f.u
    title(f, "What an LLM is", f.on(0), 190, size=56)
    rows = [(0, 0.3), (1, 0.2), (1, 1.8)]
    texts = [("a function", "that predicts the next token", "accent"), ("a file of numbers", "billions of parameters",
             "accent2"), ("a program", "that runs it in a loop", "accent4")]  # fmt: skip
    for k, ((line, delay), (big, small, colour)) in enumerate(zip(rows, texts)):
        shown = f.on(line, 0.5, delay=delay)
        y = (360 + 250 * k) * s
        if k == 0:
            f.rect(150 * s, y - 60 * s, 150 * s, 120 * s, 20 * s, fill="surface", stroke=colour, width=5 * s, alpha=shown)
            f.text("f(x)", 225 * s, y, 44 * s, colour, alpha=shown, mono=True)
        elif k == 1:
            file_icon(f, 175 * s, y - 75 * s, 110 * s, 150 * s, "", colour, shown)
        else:
            gear(f, 225 * s, y, 58 * s, shown, turn=f.t * 0.8)
        f.text(big, 360 * s, y - 25 * s, 54 * s, colour, "bold", "left", shown)
        f.text(small, 360 * s, y + 38 * s, 36 * s, "muted", "semibold", "left", shown)
    f.label("Full video on the channel", f.cx, 1080 * s, 50 * s, "accent3", alpha=f.on(2, 0.5, delay=0.4, easing=pop))


# ------------------------------------------------------------------------------------------------ thumbnails


def thumbnail(f: Frame):
    """The long video: a glowing file of numbers where the mind should be; Not a mind. A file of numbers."""
    s = f.u
    f.glow(470 * s, 520 * s, 460 * s, "accent", 0.35)
    file_icon(f, 190 * s, 170 * s, 560 * s, 700 * s, "", "accent")
    number_grid(f, 230 * s, 330 * s, 4, 9, 30 * s, colour="accent")
    f.text("Not a mind.", 900 * s, 280 * s, 120 * s, "muted", "bold", "left")
    strike(f, "Not a mind.", 900 * s + f.measure("Not a mind.", 120 * s) / 2, 280 * s, 120 * s)
    f.text("A file of", 900 * s, 470 * s, 160 * s, "text", "bold", "left")
    f.text("numbers.", 900 * s, 650 * s, 170 * s, "accent", "bold", "left")


def short_thumbnail(f: Frame):
    """The short: ChatGPT is a function; text in, the next token out."""
    s = f.u
    f.glow(f.cx, 760 * s, 560 * s, "accent", 0.25)
    f.text("ChatGPT", f.cx, 480 * s, 170 * s, "text")
    f.text("is just", f.cx, 660 * s, 120 * s, "muted")
    f.text("a function.", f.cx, 840 * s, 160 * s, "accent")
    f.label("text", 170 * s, 1150 * s, 56 * s, "text")
    f.arrow(250 * s, 1150 * s, 320 * s, 1150 * s, "muted", 7 * s, head=26 * s)
    f.rect(330 * s, 1070 * s, 240 * s, 160 * s, 26 * s, fill="surface", stroke="accent", width=7 * s)
    f.text("f", 450 * s, 1150 * s, 100 * s, "accent", mono=True)
    f.arrow(580 * s, 1150 * s, 695 * s, 1150 * s, "muted", 7 * s, head=26 * s)
    f.label("next token", 860 * s, 1150 * s, 52 * s, "accent2")


THUMBNAIL = {"long": thumbnail, "short": short_thumbnail}

SCENES = {
    "long": {
        1: mind_or_file,
        2: one_model_per_problem,
        3: a_function,
        4: temperature,
        5: memory,
        6: tokens,
        7: parameters,
        8: encoder_decoder,
        9: base_and_chat,
        10: recap,
    },
    "short": {
        1: short_function,
        2: short_tokens,
        3: short_predict,
        4: short_loop,
        5: short_memory,
        6: short_file,
        7: short_decoder,
        8: short_end,
    },
}
