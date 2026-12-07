"""Renders favicon.ico and assets/apple-touch-icon.png from the shapes in assets/favicon.svg.

    python tools/icons.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
BG, INK = (23, 35, 44, 255), (131, 223, 202, 255)
SCALE = 16  # supersampling factor over the 64-unit SVG grid


def cubic(p0, p1, p2, p3, steps=24):
    for i in range(1, steps + 1):
        t = i / steps
        u = 1 - t
        yield tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d
                    for a, b, c, d in zip(p0, p1, p2, p3))


M = [(10, 44), (10, 20), (19, 32), (28, 20), (28, 44)]
D = [(34, 20), (34, 44), (41, 44)]
D += list(cubic((41, 44), (50, 44), (54, 39), (54, 32)))
D += list(cubic((54, 32), (54, 25), (50, 20), (41, 20)))
D.append((34, 20))


def render(rounded):
    size = 64 * SCALE
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if rounded:
        draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=12 * SCALE, fill=BG)
    else:
        draw.rectangle((0, 0, size, size), fill=BG)
    r = 2 * SCALE
    for path in (M, D):
        pts = [(x * SCALE, y * SCALE) for x, y in path]
        draw.line(pts, fill=INK, width=4 * SCALE, joint="curve")
        for x, y in pts:
            draw.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    return img


render(True).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
render(False).resize((180, 180), Image.LANCZOS).convert("RGB").save(ROOT / "assets" / "apple-touch-icon.png", optimize=True)
print("wrote favicon.ico and assets/apple-touch-icon.png")
