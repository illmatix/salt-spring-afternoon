#!/usr/bin/env python3
"""Draw the show's cover: a late afternoon over the Gulf Islands, with a ferry. Writes site/public/cover.jpg."""
from __future__ import annotations

import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3000
HORIZON = 1720
OUT = Path(__file__).resolve().parent / "public" / "cover.jpg"


def font(family: str, size: int) -> ImageFont.FreeTypeFont:
    path = subprocess.run(["fc-match", "-f", "%{file}", family], capture_output=True, text=True).stdout.strip()
    return ImageFont.truetype(path, size)


def lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def vertical_gradient(img: Image.Image, top: int, bottom: int, c1, c2) -> None:
    draw = ImageDraw.Draw(img)
    for y in range(top, bottom):
        draw.line([(0, y), (S, y)], fill=lerp(c1, c2, (y - top) / max(1, bottom - top - 1)))


def ridge(seed: float, base: int, amp: int, bumps: list[tuple[float, float]]) -> list[tuple[int, int]]:
    points = [(0, S)]
    for x in range(0, S + 1, 12):
        u = x / S
        h = sum(a * math.sin(2 * math.pi * (f * u + seed * (i + 1))) for i, (f, a) in enumerate(bumps))
        hump = math.exp(-((u - 0.62) ** 2) / 0.05)  # the island's shoulder rises toward the right
        points.append((x, int(base - amp * (0.55 * hump + 0.25 * h + 0.2))))
    points.append((S, S))
    return points


def main() -> None:
    img = Image.new("RGB", (S, S))
    vertical_gradient(img, 0, HORIZON, (247, 231, 205), (234, 176, 125))
    vertical_gradient(img, HORIZON, S, (61, 112, 134), (24, 55, 70))

    glow = Image.new("L", (S, S), 0)
    ImageDraw.Draw(glow).ellipse([1960, 1140, 2640, 1820], fill=170)
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img.paste(Image.new("RGB", (S, S), (252, 226, 170)), mask=glow)
    ImageDraw.Draw(img).ellipse([2170, 1330, 2430, 1590], fill=(253, 236, 196))

    for seed, base, amp, colour in ((0.13, HORIZON - 40, 320, (150, 168, 166)), (0.41, HORIZON + 10, 420, (104, 132, 134)),
                                    (0.77, HORIZON + 60, 520, (62, 92, 98))):
        layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(ridge(seed, base, amp, [(1.3, 1.0), (3.1, 0.5), (7.0, 0.18)]), fill=colour + (255,))
        img.paste(layer, mask=layer)
    vertical_gradient_layer = Image.new("RGB", (S, S - HORIZON - 140))
    vertical_gradient(vertical_gradient_layer, 0, S - HORIZON - 140, (52, 100, 122), (22, 52, 66))
    img.paste(vertical_gradient_layer, (0, HORIZON + 140))

    sparkle = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sparkle)
    rng = random.Random(7)
    y = HORIZON + 160
    while y < S - 120:
        spread = 70 + (y - HORIZON) * 0.22
        for _ in range(rng.randint(1, 3)):
            cx = 2300 + rng.uniform(-spread, spread) * 0.8
            half = rng.uniform(18, 70) * (1.4 - (y - HORIZON) / S)
            alpha = int(max(25, 170 - (y - HORIZON) * 0.11) * rng.uniform(0.6, 1.0))
            sd.line([(cx - half, y), (cx + half, y)], fill=(252, 226, 170, alpha), width=rng.randint(5, 9))
        y += rng.randint(26, 48)
    img.paste(sparkle, mask=sparkle.filter(ImageFilter.GaussianBlur(2)))

    d = ImageDraw.Draw(img)
    x, y = 700, HORIZON + 250  # a ferry crossing
    d.polygon([(x, y), (x + 520, y), (x + 470, y + 70), (x + 40, y + 70)], fill=(245, 241, 232))
    d.rectangle([x + 20, y + 22, x + 500, y + 34], fill=(40, 70, 90))
    d.rectangle([x + 110, y - 70, x + 400, y], fill=(245, 241, 232))
    d.rectangle([x + 180, y - 120, x + 330, y - 70], fill=(245, 241, 232))
    d.rectangle([x + 245, y - 170, x + 275, y - 120], fill=(40, 70, 90))
    for wx in range(x + 130, x + 390, 40):
        d.rectangle([wx, y - 50, wx + 22, y - 32], fill=(40, 70, 90))
    d.line([(x - 40, y + 82), (x + 560, y + 82)], fill=(230, 236, 236), width=6)
    for i, (wx, wl) in enumerate(((x + 540, 140), (x + 600, 220), (x + 660, 300))):  # wake
        d.line([(wx, y + 82 + i * 14), (wx + wl, y + 82 + i * 14)], fill=(200, 220, 224), width=4)

    ink = (34, 48, 58)
    title = font("Fraunces:style=SemiBold", 330)
    d.text((230, 260), "A Salt Spring", font=title, fill=ink)
    d.text((230, 620), "Afternoon", font=title, fill=ink)
    sub = font("Inter:style=Medium", 92)
    d.text((240, 1040), "CLASSICAL RADIO  ·  WEEKDAYS AT 1 P.M. PACIFIC", font=sub, fill=(143, 74, 30))

    img.resize((1600, 1600), Image.LANCZOS).save(OUT, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
