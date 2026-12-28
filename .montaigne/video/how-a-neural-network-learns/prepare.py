#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10"]
# ///
"""
prepare.py — what scenes.py takes from the post's figures, so that the video shows the real run and the real digits.

data.json: the ink of the 3 (28 × 28), and the ten outputs of the network in each of the 44 snapshots of the training
animation, measured on its bars. training.webp: the network's part of each snapshot. digits.png: the batch of ten digits.
Run once: uv run .montaigne/video/how-a-neural-network-learns/prepare.py
"""

import base64
import io
import json
import re
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parents[2] / "assets" / "img"
NAME = "how-a-neural-network-learns"
CROP = (30, 84, 606, 390)  # the network, from the input image to the output neurons
COLUMNS = 4


def main():
    svg = (IMAGES / f"{NAME}-digit-pixels.svg").read_text()
    cells = re.findall(r'width="9\.4" height="9\.4" fill="#(\w\w)', svg)
    digit = [round((255 - int(v, 16)) / (255 - 0x1F), 2) for v in cells]
    assert len(digit) == 784

    animation = Image.open(IMAGES / f"{NAME}-training.webp")
    w, h = CROP[2] - CROP[0], CROP[3] - CROP[1]
    sheet = Image.new("RGB", (w * COLUMNS, h * -(-animation.n_frames // COLUMNS)), "white")
    outputs = []
    for k in range(animation.n_frames):
        animation.seek(k)
        frame = animation.convert("RGB")
        bars = [sum(min(frame.getpixel((x, round(101 + 30.5 * r)))) < 200 for x in range(626, 707)) for r in range(10)]
        outputs.append([round(min(1, b / 80), 2) for b in bars])
        frame.paste("white", (30, 374, 190, 392))  # the title of the boxes under the network
        sheet.paste(frame.crop(CROP), ((k % COLUMNS) * w, (k // COLUMNS) * h))
    outputs[0] = [0.10, 0.33, 0.45, 0.13, 0.83, 0.36, 0.16, 0.57, 0.39, 0.75]  # written in the post
    sheet.save(HERE / "training.webp", quality=82)

    svg = (IMAGES / f"{NAME}-batches.svg").read_text()
    digits = [Image.open(io.BytesIO(base64.b64decode(d))).convert("L") for d in re.findall(r"base64,([^\"]+)", svg)]
    row = Image.new("L", (56 * len(digits), 56), 255)
    for k, d in enumerate(digits):
        row.paste(d.resize((56, 56), Image.Resampling.NEAREST), (56 * k, 0))
    row.save(HERE / "digits.png")
    (HERE / "data.json").write_text(json.dumps({"digit": digit, "outputs": outputs}))
    print(len(digits), "digits,", animation.n_frames, "snapshots")


if __name__ == "__main__":
    main()
