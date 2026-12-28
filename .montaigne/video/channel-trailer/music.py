#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.26"]
# ///
"""
music.py — the trailer's music, played from code (no recordings), mixed under the voice.

Run it after every render.py, which writes the video with the voice alone:

    uv run .montaigne/video/channel-trailer/music.py

The tunes are original, written for this video. The voice-only video is kept in cache/, so running it again does not add the music twice. The timing comes from the
voice's manifest: a note for each piece that lands, and a bar that starts exactly when the logo opens.
"""

import shutil
import subprocess
from pathlib import Path

import numpy as np

from trailer_timing import BAR, BARS, LANDS, LOGO, STEP, STORY

RATE = 48000
HERE = Path(__file__).resolve().parent
VIDEO = HERE.parents[2] / "videos" / HERE.name / f"{HERE.name}-long.mp4"
VOICE_ONLY = HERE / "cache" / f"{HERE.name}-voice.mp4"
MARK = "voice and music"
MUSIC_ALONE, MUSIC_UNDER = 0.06, 0.021  # the music's RMS level where nobody speaks, and under the voice
# (note, eighths), 0 is a rest: eight bars of 4/4 in G major, two tunes that take turns
TUNES = [
    [(74, 1), (71, 1), (74, 1), (79, 2), (74, 1), (71, 2),
     (69, 1), (74, 1), (78, 1), (81, 2), (78, 1), (74, 2),
     (79, 1), (76, 1), (71, 1), (76, 2), (79, 1), (78, 1), (76, 1),
     (76, 3), (74, 1), (72, 2), (76, 2),
     (74, 1), (71, 1), (74, 1), (79, 2), (81, 1), (83, 2),
     (81, 1), (78, 1), (74, 1), (78, 2), (76, 1), (74, 2),
     (74, 1), (78, 1), (81, 1), (78, 2), (76, 1), (74, 2),
     (79, 3), (74, 1), (79, 2), (0, 2)],
    [(71, 3), (74, 1), (79, 2), (78, 1), (74, 1),
     (69, 3), (74, 1), (78, 2), (76, 1), (74, 1),
     (67, 1), (71, 1), (76, 1), (79, 2), (76, 1), (71, 2),
     (72, 2), (76, 1), (79, 2), (76, 1), (72, 2),
     (71, 3), (74, 1), (79, 2), (81, 1), (83, 1),
     (81, 3), (78, 1), (74, 2), (69, 2),
     (74, 1), (76, 1), (78, 1), (81, 2), (78, 1), (76, 1), (74, 1),
     (79, 3), (74, 1), (79, 2), (0, 2)],
]  # fmt: skip
G, D, E_MINOR, C = (43, 59, 62, 67), (38, 57, 62, 66), (40, 59, 64, 67), (36, 60, 64, 67)
CHORDS = [G, D, E_MINOR, C, G, D, D, G]
SCALE = [67, 69, 71, 74, 76, 79, 81, 83, 86, 88, 91, 93, 95]  # G major pentatonic: one step up for each piece

rng = np.random.default_rng(4)


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def add(track, at, sound, gain=1.0):
    i = round(at * RATE)
    if 0 <= i < len(track):
        n = min(len(sound), len(track) - i)
        track[i : i + n] += gain * sound[:n]


def tone(note, seconds, decay, harmonics, attack=0.004):
    t = np.arange(round(seconds * RATE)) / RATE
    wave = sum(a * np.sin(2 * np.pi * hz(note) * k * t) * np.exp(-t * decay * (1 + 0.4 * (k - 1))) for k, a in harmonics)
    release = np.clip((seconds - t) / 0.03, 0, 1)
    return wave * np.clip(t / attack, 0, 1) * release


def pluck(note):
    return tone(note, 0.9, 5.5, [(1, 1.0), (2, 0.35), (3, 0.18), (5, 0.05)])


def lead(note, seconds):
    """The square wave of an old console, with few harmonics so that it stays soft."""
    return tone(note, seconds, 2.2, [(1, 1.0), (3, 0.3), (5, 0.14), (7, 0.06)], 0.004)


def snare():
    n = round(0.12 * RATE)
    return rng.standard_normal(n) * np.exp(-np.arange(n) / RATE * 38) * 0.5


def bass(note, seconds):
    return tone(note, seconds, 1.6, [(1, 1.0), (2, 0.4), (3, 0.12)], 0.01)


def pad(note, seconds):
    t = np.arange(round(seconds * RATE)) / RATE
    wave = sum(np.sin(2 * np.pi * hz(note) * d * t) for d in (0.997, 1.0, 1.003)) / 3
    return wave * np.clip(t / 0.5, 0, 1) * np.clip((seconds - t) / 0.5, 0, 1)


def kick():
    t = np.arange(round(0.28 * RATE)) / RATE
    return np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 28)))) * np.exp(-t * 15)


def hat():
    n = round(0.05 * RATE)
    return np.diff(rng.standard_normal(n + 1)) * np.exp(-np.arange(n) / RATE * 90) * 0.4


def landing(note):
    return tone(note, 0.7, 7, [(1, 1.0), (2, 0.5), (4, 0.25)], 0.002)


def compose(total, story):
    s2 = story[2][0]
    logo, bars, bar, step = LOGO, BARS, BAR, STEP
    left, right = np.zeros(round(total * RATE)), np.zeros(round(total * RATE))

    def both(at, sound, gain, pan=0.0):
        add(left, at, sound, gain * (1 - pan) ** 0.5)
        add(right, at, sound, gain * (1 + pan) ** 0.5)

    for turn in range(bars // 8):
        at = turn * 8 * bar
        for note, eighths in TUNES[turn % 2]:
            if note:
                both(at, lead(note, eighths * step * 0.92), 0.34, -0.15)
                if turn % 2:  # every other turn a music box doubles the tune
                    both(at, pluck(note + 12), 0.16, 0.4)
            at += eighths * step
    for b in range(bars):
        at, (root, *chord) = b * bar, CHORDS[b % 8]
        full = at >= s2 - bar / 2
        for beat in range(4):
            here = at + 2 * beat * step
            both(here, bass(root if beat % 2 == 0 else root + 7, 1.6 * step), 0.55 if full else 0.3)
            for note in chord:  # the off-beat of a dance
                both(here + step, lead(note, 0.6 * step), 0.09 if full else 0.05, 0.35)
            if full:
                both(here, kick(), 0.55)
                both(here + step, hat(), 0.08, 0.3)
                if beat % 2:
                    both(here, snare(), 0.16)
        if b == bars - 1:  # a roll into the logo
            for k in range(8, 16):
                both(at + k * step / 2, snare(), 0.06 + 0.02 * (k - 8))

    for note in (31, 43, 55, 59, 62, 67, 71, 74):  # the logo: a full chord
        both(logo, tone(note, 4.5, 0.8, [(1, 1.0), (2, 0.3), (3, 0.12)], 0.006), 0.26)
    both(logo, kick(), 0.8)
    at = logo + 2 * bar
    for note, eighths in [*TUNES[0][:6], (67, 4)]:  # the first notes again
        if at < total - 1.7:
            both(at, pluck(note + 12), 0.24, 0.3)
            both(at, lead(note, eighths * step * 0.92), 0.16, -0.15)
        at += eighths * step
    for k, note in enumerate((55, 62, 67, 71, 79)):
        both(total - 1.6 + 0.04 * k, tone(note, 1.5, 1.8, [(1, 1.0), (2, 0.3)]), 0.24)

    out = np.stack([left, right], axis=1)
    delay = round(1.5 * step * RATE)  # a soft echo
    out[delay:] += 0.12 * out[:-delay, ::-1]
    n = round(0.9 * RATE)
    out[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
    return out


def effects(total):
    """A note for each piece, as it lands in scenes.py."""
    track = np.zeros(round(total * RATE))
    for note, at in zip(SCALE, LANDS.values()):
        add(track, at, landing(note), 0.03)
        add(track, at, kick(), 0.06)
    return np.stack([track, track], axis=1)


def talking(total, story):
    """1 while the voice speaks, 0 when it is quiet, with soft edges; the pauses between two lines count as speech."""
    gate = np.zeros(round(total * RATE))
    for _, lines in story.values():
        gate[round((lines[0][0] - 0.1) * RATE) : round((lines[-1][1] + 0.1) * RATE)] = 1
    n = round(0.35 * RATE)
    total_sum = np.cumsum(np.concatenate([np.zeros(n), gate, np.zeros(n)]))
    return (total_sum[2 * n :] - total_sum[: -2 * n])[: len(gate)] / (2 * n)


def run(*command, **kwargs):
    return subprocess.run([str(c) for c in command], check=True, capture_output=True, **kwargs).stdout


def main():
    comment = run("ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "csv=p=0", VIDEO).decode()
    if MARK not in comment:  # a new render: the voice alone
        VOICE_ONLY.parent.mkdir(exist_ok=True)
        shutil.copy2(VIDEO, VOICE_ONLY)
    raw = run("ffmpeg", "-v", "error", "-i", VOICE_ONLY, "-vn", "-ac", 2, "-ar", RATE, "-f", "f32le", "-")
    voice = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    total, story = len(voice) / RATE, STORY

    music = compose(total, story)
    music /= np.sqrt(np.mean(music**2))
    level = MUSIC_ALONE + (MUSIC_UNDER - MUSIC_ALONE) * talking(total, story)
    n = min(len(voice), len(music), len(level))
    behind = music[:n] * level[:n, None] * 0.6 + effects(total)[:n]
    mix = voice[:n] + behind

    make = ["ffmpeg", "-v", "error", "-y", "-i", VOICE_ONLY, "-f", "f32le", "-ar", RATE, "-ac", 2, "-i", "-",
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "alimiter=limit=0.8:level=false:latency=true",
            "-c:a", "aac", "-b:a", "192k", "-ar", RATE, "-metadata", f"comment={MARK}", "-movflags", "+faststart",
            VIDEO]  # fmt: skip
    run(*make, input=mix.astype(np.float32).tobytes())
    print(f"{VIDEO}: music added, {total:.1f} s")
    voiced = talking(total, story)[:n] > 0.99
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x**2)))  # noqa: E731
    print(f"under the voice: voice {db(voice[:n][voiced]):.1f} dB, music and effects {db(behind[voiced]):.1f} dB")


if __name__ == "__main__":
    main()
