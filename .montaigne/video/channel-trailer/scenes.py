"""
The scenes of the Code4Projects channel trailer, drawn with video_kit: one function per scene of script.md.

A board of 14 × 4 cells, shared by scenes 1, 2 and 5: every piece is a piece of the author's path, the last one,
in the logo's blue, fills the gap and opens on the logo. Shapes, colours and board are the video's own.
"""

import math
import sys
from pathlib import Path

from video_kit import Frame, ease, ease_out, pop

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trailer_timing as timing  # noqa: E402

LOGO = "assets/img/code4projects-logo.png"
LOGO_BLUE = "#2067ae"
LOGO_WHITE = "#fefefe"  # the background of the logo's file
INK = "#0c1016"
YOUTUBE_RED = "#e11d2e"

CELL = 110
COLS = 14
LEFT = (1920 - COLS * CELL) / 2
FLOOR = 940

# name: (cells as (column, row from the floor), colour)
PIECES = {
    "1991": ([(4, 0), (5, 0), (6, 0), (7, 0)], "accent4"),
    "Programming": ([(10, 0), (11, 0), (12, 0), (13, 0)], "accent6"),
    "Java": ([(0, 0), (1, 0), (0, 1), (1, 1)], "accent3"),
    "Python": ([(2, 0), (3, 0), (2, 1), (2, 2)], "accent2"),
    "Kotlin": ([(8, 0), (9, 0), (9, 1), (10, 1)], "accent5"),
    "HTML & CSS": ([(4, 1), (5, 1), (6, 1), (4, 2)], "accent6"),
    "JavaScript": ([(11, 1), (12, 1), (13, 1), (12, 2)], "accent3"),
    "Node.js": ([(3, 1), (3, 2), (2, 3), (3, 3)], "accent4"),
    "Games": ([(7, 1), (8, 1), (8, 2), (9, 2)], "accent3"),
    "Cloud": ([(10, 2), (11, 2), (9, 3), (10, 3)], "accent4"),
    "Architecture": ([(13, 2), (11, 3), (12, 3), (13, 3)], "accent2"),
    "DevOps": ([(5, 2), (6, 2), (4, 3), (5, 3)], "accent5"),
    "AI": ([(0, 2), (1, 2), (0, 3), (1, 3)], "accent"),
}
LABEL_AT = {  # the label's centre, in cells from the left and rows from the floor
    "Programming": (12.0, 0.5),
    "Java": (1, 1),
    "Python": (3.0, 0.5),
    "Kotlin": (9.0, 0.5),
    "HTML & CSS": (5.5, 1.5),
    "JavaScript": (12.5, 1.5),
    "Node.js": (3.0, 3.5),
    "Games": (8.0, 1.5),
    "Cloud": (11.0, 2.5),
    "Architecture": (12.5, 3.5),
    "DevOps": (6.0, 2.5),
    "AI": (1, 3),
}
LABEL_SIZE = {
    "Programming": 58, "Java": 62, "Python": 54, "Kotlin": 56, "HTML & CSS": 48, "JavaScript": 56, "Node.js": 48,
    "Games": 54, "Cloud": 62, "Architecture": 48, "DevOps": 50, "AI": 120,
}  # fmt: skip
LAST = [(6, 3), (7, 3), (8, 3), (7, 2)]
HOVER = 3  # where the last piece waits, in cells above its place
TOPICS = [  # name, colour, the line that names it, the delay from its start
    ("Architecture", "accent3", 0, 1.3),
    ("Programming", "accent2", 0, 2.0),
    ("DevOps & Cloud", "accent5", 1, 0.5),
    ("Games", "accent6", 2, 0.1),
    ("AI", "accent", 2, 1.3),
]


# ------------------------------------------------------------------------------------------------ the board


def corner(f: Frame, col, row, lift=0.0):
    """The top left corner of a cell; lift raises it, in cells."""
    s = f.u
    return (LEFT + col * CELL) * s, (FLOOR - (row + 1 + lift) * CELL) * s


def board(f: Frame, alpha=1.0):
    s = f.u
    for c in range(COLS + 1):
        x = (LEFT + c * CELL) * s
        f.line(x, 100 * s, x, FLOOR * s, "border", 1.5 * s, 0.35 * alpha)
    for r in range(8):
        y = (FLOOR - r * CELL) * s
        f.line(LEFT * s, y, (LEFT + COLS * CELL) * s, y, "border", 1.5 * s, 0.35 * alpha)
    f.line(LEFT * s, FLOOR * s, (LEFT + COLS * CELL) * s, FLOOR * s, "muted", 5 * s, 0.8 * alpha)


def cells(f: Frame, where, colour, lift=0.0, alpha=1.0, flash=0.0):
    s = f.u
    for col, row in where:  # joined to the neighbours of the same piece, so a label crosses no gap
        x, y = corner(f, col, row, lift)
        f.rect(x + 3 * s, y + 3 * s, (CELL - 6) * s, (CELL - 6) * s, 14 * s, fill=colour, alpha=alpha)
        if (col + 1, row) in where:
            f.rect(x + 60 * s, y + 3 * s, CELL * s, (CELL - 6) * s, fill=colour, alpha=alpha)
        if (col, row + 1) in where:
            f.rect(x + 3 * s, y - 60 * s, (CELL - 6) * s, CELL * s, fill=colour, alpha=alpha)
        if {(col + 1, row), (col, row + 1), (col + 1, row + 1)} <= set(where):
            f.rect(x + 60 * s, y - 60 * s, CELL * s, CELL * s, fill=colour, alpha=alpha)
    for col, row in where:
        x, y = corner(f, col, row, lift)
        f.rect(x + 14 * s, y + 13 * s, (CELL - 28) * s, 9 * s, 4 * s, fill="#ffffff", alpha=0.35 * alpha)
        if flash > 0:
            f.rect(x + 3 * s, y + 3 * s, (CELL - 6) * s, (CELL - 6) * s, 14 * s, fill="#ffffff", alpha=flash * alpha)


def piece(f: Frame, name, lift=0.0, alpha=1.0, flash=0.0):
    s = f.u
    where, colour = PIECES[name]
    cells(f, where, colour, lift, alpha, flash)
    if name == "1991":  # a digit in each cell
        for (col, row), digit in zip(where, name):
            x, y = corner(f, col, row, lift)
            f.text(digit, x + CELL * s / 2, y + CELL * s / 2 + 5 * s, 84 * s, INK, alpha=alpha)
        return
    col, row = LABEL_AT[name]
    x, y = (LEFT + col * CELL) * s, (FLOOR - (row + lift) * CELL) * s
    f.text(name, x, y + 5 * s, LABEL_SIZE.get(name, 56) * s, INK, alpha=alpha)


def now(f: Frame, scene):
    """The second of the video, for what follows the music."""
    return timing.STORY[scene][0] + f.t


def hop(at, turn=0):
    """How high a piece at rest jumps, in cells: up on its beat and down before the next; turn 1 is the off-beat."""
    beats = at / timing.BEAT
    if int(beats) % 2 != turn:
        return 0.0
    return 0.1 * math.sin(math.pi * min(1.0, (beats % 1) / 0.75))


def dance(f: Frame, scene, names=None, flash=0.0):
    """The pieces that have landed hop to the beat, half of them on one beat and half on the next."""
    at = now(f, scene)
    for k, name in enumerate(PIECES):
        if (names is None or name in names) and at >= timing.LANDS[name]:
            rests = at - timing.LANDS[name]
            piece(f, name, hop(at, k % 2) if rests > timing.BEAT else 0.0, flash=max(flash, 0.6 * (1 - ease_out(rests / 0.35))))


def drop(f: Frame, name, at):
    """A piece comes down one row every sixteenth, and lands on its eighth."""
    rows = math.ceil((timing.LANDS[name] - at) / (timing.STEP / 2) - 1e-6)
    if 0 < rows <= 9:
        piece(f, name, rows)


def gap(f: Frame, alpha):
    s = f.u
    for col, row in LAST:
        x, y = corner(f, col, row)
        f.rect(x + 8 * s, y + 8 * s, (CELL - 16) * s, (CELL - 16) * s, 12 * s, stroke="text", width=4 * s,
               alpha=alpha, dash=(14 * s, 12 * s))  # fmt: skip


# ------------------------------------------------------------------------------------------------ scenes


def falling_block(f: Frame):
    """1991 comes down a row at a time and lands on its word; then the shapes of the pieces to come."""
    s = f.u
    board(f)
    at = now(f, 1)
    rows = math.ceil((timing.LANDS["1991"] - at) / timing.BEAT - 1e-6)
    if rows > 0:  # one row on every beat
        piece(f, "1991", min(6, rows))
    else:
        dance(f, 1, ["1991"])
    shapes = [
        (0.6, [(0, 0), (1, 0), (0, 1), (1, 1)], "accent6"),
        (4.2, [(0, 0), (1, 0), (2, 0), (2, 1)], "accent2"),
        (8.0, [(0, 0), (1, 0), (1, 1), (2, 1)], "accent3"),
        (11.8, [(0, 0), (0, 1), (1, 0)], "accent"),
    ]
    for k, (col, shape, colour) in enumerate(shapes):
        shown = f.on(1, 0.5, delay=0.35 * k)
        sway = f.since(f.cue(1).start + 0.35 * k, 3.0)
        for c, r in shape:
            x, y = corner(f, col + c * 0.8, 0)
            y = (300 + 90 * sway - r * CELL * 0.8 - 2.5 * CELL * hop(at, k % 2)) * s
            f.rect(x, y, CELL * 0.76 * s, CELL * 0.76 * s, 12 * s, fill=colour, stroke=colour, width=4 * s, alpha=0.55 * shown)


def last_piece_waits(f: Frame, start):
    """The last piece comes in upside down on the left, moves a column on every beat, turns, and stops over the gap."""
    first = math.ceil((timing.STORY[2][0] + start) / timing.BEAT) * timing.BEAT
    if now(f, 2) < first:
        return
    moves = min(5, int((now(f, 2) - first) / timing.BEAT + 1e-6))
    where = LAST if moves >= 3 else [(6, 2), (7, 2), (8, 2), (7, 3)]
    cells(f, [(c - 5 + moves, r) for c, r in where], LOGO_BLUE, HOVER, alpha=f.since(start, 0.2))


def the_pieces(f: Frame):
    """Each piece lands with its word and leaves one gap, and the last piece moves over it."""
    board(f)
    ai, fit = f.cue(4), f.cue(5).start
    x, y = corner(f, 1, 2)
    f.glow(x, y, 420 * f.u, "accent", 0.45 * f.since(ai.start + 0.9, 0.6))
    at = now(f, 2)
    dance(f, 2)
    for name in PIECES:
        drop(f, name, at)
    beat = 1 - 0.6 * ((at / timing.BEAT) % 1)
    gap(f, f.since(fit, 0.4) * beat)
    last_piece_waits(f, fit + 0.3)


def drawing(f: Frame, name, x, y, colour, alpha):
    """The drawing of a topic, about 220 wide, centred on (x, y): layers, code, a cloud, blocks, a network."""
    s = f.u
    if name == "Architecture":
        for k in range(3):
            f.rect(x - 100 * s, y + (k * 72 - 100) * s, 200 * s, 56 * s, 12 * s, fill=colour, alpha=alpha * (1 - 0.28 * k))
    elif name == "Programming":
        for k, (indent, long) in enumerate([(0, 130), (35, 150), (35, 100), (70, 120), (0, 80)]):
            f.rect(x + (indent - 100) * s, y + (k * 42 - 94) * s, long * s, 20 * s, 10 * s,
                   fill=colour if k % 2 == 0 else "muted", alpha=alpha)  # fmt: skip
    elif name == "DevOps & Cloud":
        with f.group(alpha):
            for dx, dy, r in ((-55, -30, 42), (0, -58, 56), (58, -28, 40)):
                f.circle(x + dx * s, y + dy * s, r * s, fill=colour)
            f.rect(x - 96 * s, y - 32 * s, 194 * s, 44 * s, 22 * s, fill=colour)
        for k in range(3):
            f.rect(x + (k * 66 - 94) * s, y + 48 * s, 56 * s, 56 * s, 8 * s, stroke=colour, width=5 * s, alpha=alpha)
    elif name == "Games":
        for c, r, shade in ((-1.5, 1, 1), (-0.5, 1, 1), (0.5, 1, 1), (-0.5, 0, 1), (0.5, -1.4, 0.5), (1.5, -1.4, 0.5)):
            f.rect(x + (c * 56 - 28) * s, y + r * 56 * s, 52 * s, 52 * s, 9 * s, fill=colour, alpha=alpha * shade)
    else:
        layers = [[(-90, -60), (-90, 60)], [(0, -90), (0, 0), (0, 90)], [(90, 0)]]
        for left, right in zip(layers, layers[1:]):
            for ax, ay in left:
                for bx, by in right:
                    f.line(x + ax * s, y + ay * s, x + bx * s, y + by * s, "muted", 4 * s, 0.6 * alpha)
        for layer in layers:
            for px, py in layer:
                f.circle(x + px * s, y + py * s, 23 * s, fill=colour, alpha=alpha)


def what_you_find(f: Frame):
    """The channel's topics, one column each, appearing with their words; then they light up in turn."""
    s = f.u
    f.text("What you find here", f.cx, 190 * s, 80 * s, alpha=f.on(0, 0.5))
    w, space = 324, 28
    left = (1920 - 5 * w - 4 * space) / 2
    for k, (name, colour, line, delay) in enumerate(TOPICS):
        shown = f.on(line, 0.5, delay=delay)
        lit = f.on(3, 0.35, delay=0.4 * k)
        x, y = left + k * (w + space), 330 + 40 * (1 - shown)
        f.rect(x * s, y * s, w * s, 460 * s, 26 * s, fill="surface", stroke="border", width=3 * s, alpha=shown)
        f.rect(x * s, y * s, w * s, 460 * s, 26 * s, stroke=colour, width=8 * s, alpha=lit)
        drawing(f, name, (x + w / 2) * s, (y + 185 - 140 * hop(now(f, 3), k % 2)) * s, colour, shown)
        f.text(name, (x + w / 2) * s, (y + 385) * s, 36 * s, alpha=shown)
    f.text("Step by step, in plain English", f.cx, 900 * s, 48 * s, "muted", "semibold", alpha=f.on(3, 0.5))


def icon(f: Frame, name, x, y, colour, alpha):
    """A small drawing for a project, centred on (x, y): a chat, a long line made short, blocks."""
    s = f.u
    if name == "ChatterPy":
        f.rect(x - 55 * s, y - 50 * s, 80 * s, 48 * s, 14 * s, fill=colour, alpha=alpha)
        f.rect(x - 25 * s, y + 8 * s, 80 * s, 48 * s, 14 * s, stroke=colour, width=5 * s, alpha=alpha)
    elif name == "FastURL":
        f.line(x - 55 * s, y - 30 * s, x + 55 * s, y - 30 * s, "muted", 12 * s, alpha)
        f.arrow(x, y - 8 * s, x, y + 20 * s, colour, 5 * s, alpha, head=15 * s)
        f.line(x - 18 * s, y + 45 * s, x + 18 * s, y + 45 * s, colour, 12 * s, alpha)
    else:
        for c, r in ((-1.5, 0), (-0.5, 0), (0.5, 0), (-0.5, -1)):
            f.rect(x + c * 38 * s, y + r * 38 * s, 35 * s, 35 * s, 6 * s, fill=colour, alpha=alpha)


def real_projects(f: Frame):
    """Three projects with code, then the two agents with their own pictures, then where the code is."""
    s = f.u
    f.text("Real projects", f.cx, 125 * s, 76 * s, alpha=f.on(0, 0.5))
    builds = [
        ("ChatterPy", "Python + LangChain", "accent2", f.on(1, 0.5)),
        ("FastURL", "FastAPI", "accent4", f.on(2, 0.5)),
        ("Droids", "Android, in Kotlin", "accent6", f.on(2, 0.5, delay=1.5)),
    ]
    for k, (name, what, colour, shown) in enumerate(builds):
        x, y = 150 + 550 * k, 215 + 30 * (1 - shown)
        f.rect(x * s, y * s, 520 * s, 190 * s, 24 * s, fill="surface", stroke=colour, width=4 * s, alpha=shown)
        icon(f, name, (x + 95) * s, (y + 95) * s, colour, shown)
        f.text(name, (x + 180) * s, (y + 70) * s, 52 * s, align="left", alpha=shown)
        f.text(what, (x + 180) * s, (y + 128) * s, 33 * s, "muted", "semibold", "left", shown)
    agents = [
        (150, "assets/img/pheidippides-ai-running-coach-hero.jpg", f.on(3, 0.5)),
        (975, "assets/img/montaigne-ai-agent-blog-workflow-hero.svg", f.on(3, 0.5, delay=0.6)),
    ]
    for k, (x, picture, shown) in enumerate(agents):
        y = 445 + 30 * (1 - shown)
        said = f.on(4, 0.4, delay=1.0 * k)
        f.image(picture, x * s, y * s, 795 * s, 410 * s, shown, "cover", 24 * s)
        f.rect(x * s, y * s, 795 * s, 410 * s, 24 * s, stroke="border", width=4 * s, alpha=shown)
        f.rect(x * s, y * s, 795 * s, 410 * s, 24 * s, stroke="accent", width=8 * s, alpha=said)
    f.label("github.com/sasadangelo", f.cx, 950 * s, 46 * s, "accent3", alpha=f.on(5, 0.5))


def last_piece(f: Frame):
    """The last piece falls into the gap, the rows light up, and the light opens on the logo."""
    s = f.u
    lands = timing.LOGO_AFTER
    opening = f.since(lands + 0.12, 0.55, ease)
    if opening < 1:
        board(f)
        lit = f.since(lands, 0.12)
        dance(f, 5, flash=0.8 * lit)
        rows = max(0, math.ceil((lands - f.t) / timing.STEP - 1e-6))  # one row every eighth
        cells(f, LAST, LOGO_BLUE, min(HOVER, rows), flash=0.8 * lit)
    if opening > 0:
        x, y = corner(f, 7.5, 2)
        f.circle(x, y, 1500 * s * opening, fill=LOGO_WHITE)
    logo = f.since(lands + 0.45, 0.4)
    size = 1000 * (0.94 + 0.06 * logo)
    f.image(LOGO, f.cx - size / 2 * s, (390 - size / 2) * s, size * s, size * s, logo)
    call = f.on(2, 0.5, easing=pop)
    if call > 0:
        with f.group(min(1.0, call), f.cx, 850 * s, max(0.01, call)):
            f.rect(-190 * s, -50 * s, 380 * s, 100 * s, 50 * s, fill=YOUTUBE_RED)
            f.text("Subscribe", 0, 2 * s, 54 * s, "#ffffff")
    f.text("code4projects.org", f.cx, 960 * s, 42 * s, LOGO_BLUE, "semibold", alpha=f.on(2, 0.5, delay=0.4))


SCENES = {"long": {1: falling_block, 2: the_pieces, 3: what_you_find, 4: real_projects, 5: last_piece}}


# ------------------------------------------------------------------------------------------------ thumbnail


def thumbnail(f: Frame):
    """The board with its gap, the last piece above it, and the logo's words."""
    s = f.u
    x, y = corner(f, 7.5, 2, 3)
    f.glow(x, y, 480 * s, LOGO_BLUE, 0.7)
    for name in PIECES:
        piece(f, name)
    gap(f, 0.9)
    cells(f, LAST, LOGO_BLUE, 2.1)
    f.text("35 years", 240 * s, 190 * s, 170 * s, "accent4", align="left")
    f.text("of coding", 240 * s, 360 * s, 120 * s, align="left")
    f.text("Shared.", 1680 * s, 190 * s, 140 * s, align="right")


THUMBNAIL = {"long": thumbnail}
