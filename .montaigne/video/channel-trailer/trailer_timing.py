"""
trailer_timing.py — the beat of the music and when each piece lands, shared by scenes.py and music.py.

Everything comes from the voice's manifest, so the pieces and the music stay together when a line changes.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAD, PAUSE, TAIL = 0.35, 0.35, 0.6  # as in render.py
LOGO_AFTER = 0.62  # the logo opens this long after scene 5 begins

# the piece, the line of scene 2 that names it, the word it lands on
DROPS = [
    ("Programming", 0, "Programming"), ("Java", 0, "Java"), ("Python", 0, "Python"), ("Kotlin", 0, "Kotlin"),
    ("HTML & CSS", 1, "HTML"), ("JavaScript", 1, "JavaScript"), ("Node.js", 1, "Node"),
    ("Games", 2, "games"), ("Cloud", 2, "Cloud"), ("Architecture", 3, "architecture"), ("DevOps", 3, "DevOps"),
    ("AI", 4, "artificial"),
]  # fmt: skip
CUES = json.loads((HERE / "audio" / "manifest-long.json").read_text())["cues"]


def _scenes():
    """Each scene's start and its lines' (start, end), in seconds of the video."""
    clock, result = 0.0, {}
    for number in sorted({c["scene"] for c in CUES}):
        at, lines = clock + LEAD, []
        for cue in (c for c in CUES if c["scene"] == number):
            lines.append((at, at + cue["seconds"]))
            at += cue["seconds"] + PAUSE
        result[number] = (clock, lines)
        clock = at - PAUSE + TAIL
    return result


STORY = _scenes()
LOGO = STORY[5][0] + LOGO_AFTER
BARS = 8 * round(LOGO / (8 * 1.55))  # whole tunes before the logo, near 155 beats a minute
BAR = LOGO / BARS
BEAT, STEP = BAR / 4, BAR / 8  # a quarter and an eighth


def on_grid(at, grid=STEP):
    return round(at / grid) * grid


def _landings():
    """The second of the video when each piece lands: the eighth nearest to its word."""
    texts = [c["text"] for c in CUES if c["scene"] == 2]
    result = {"1991": on_grid(STORY[1][1][0][1] - 1.0, BEAT)}
    for name, line, word in DROPS:
        start, end = STORY[2][1][line]
        result[name] = on_grid(start + 0.2 + texts[line].index(word) / len(texts[line]) * (end - start))
    return result


LANDS = _landings()
