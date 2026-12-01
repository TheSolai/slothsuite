#!/usr/bin/env python3
"""Make the Sloth Suite cover and thumbnail.

Two images, built from the repository's own icon:

    docs/cover.png      1200x630   the social card, the Gumroad cover
    docs/thumbnail.png  1200x1200  the square Gumroad thumbnail

The icon is the artwork; the type is set beside it in the app's own palette -
the navy of the icon and the blue of the sloth's hair, not the palette of some
other product.

Run it with any Python that has Pillow:

    python3 scripts/make-cover.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # pragma: no cover
    print("this needs Pillow: pip install pillow", file=sys.stderr)
    raise SystemExit(1)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"

# The app's own colours, out of the icon.
BG_TOP = (22, 31, 70)
BG_BOTTOM = (9, 13, 30)
FG = (232, 237, 246)
DIM = (150, 163, 196)
BLUE = (43, 123, 228)
SOFT = (86, 104, 168)

MONO = [
    "/System/Library/Fonts/SFNSMono.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Supplemental/PTMono.ttc",
]
SANS = [
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def font(paths: list[str], size: int) -> ImageFont.FreeTypeFont:
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def tracked(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
            f: ImageFont.FreeTypeFont, fill: tuple[int, int, int],
            spacing: float) -> int:
    """Draw text with extra letter spacing. Returns the width."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + spacing
    return x - xy[0] - spacing


def gradient(size: tuple[int, int]) -> Image.Image:
    """The navy of the icon, as a background."""
    w, h = size
    top = Image.new("RGB", (w, 1), BG_TOP)
    bottom = Image.new("RGB", (w, 1), BG_BOTTOM)
    grad = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(grad)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)],
               fill=tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3)))
    return grad


def build(width: int, height: int, icon: Image.Image, square: bool) -> Image.Image:
    canvas = gradient((width, height))
    d = ImageDraw.Draw(canvas)

    # A soft glow behind the icon, so it sits in the picture rather than on it.
    icon_size = int(height * (0.86 if not square else 0.62))
    icon = icon.resize((icon_size, icon_size), Image.LANCZOS)
    ix = width - icon_size - (52 if not square else 60)
    iy = (height - icon_size) // 2 + (24 if not square else 0)

    glow = Image.new("RGB", (width, height), BG_BOTTOM)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([ix - icon_size * 0.18, iy - icon_size * 0.10,
                ix + icon_size * 1.18, iy + icon_size * 1.10],
               fill=(30, 46, 104))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    canvas = Image.blend(canvas, glow, 0.55)
    canvas.paste(icon, (ix, iy), icon)
    d = ImageDraw.Draw(canvas)

    mark = font(MONO, 50 if not square else 58)
    headline = font(SANS, 29 if not square else 34)
    small = font(MONO, 17 if not square else 19)

    pad = 64 if not square else 70
    top = 92 if not square else 110

    # ── the mark ──
    tracked(d, (pad, top), "SLOTH SUITE", mark, FG, 5.5)

    # ── a two-colour rule under it ──
    rule_y = top + (68 if not square else 80)
    d.rectangle([pad, rule_y, pad + 62, rule_y + 4], fill=BLUE)
    d.rectangle([pad + 70, rule_y, pad + 112, rule_y + 4], fill=SOFT)

    # ── the headline ──
    y = rule_y + 36
    lines = ["Papers in, executive briefing decks out,",
             "from a local model, on your own machine."]
    if square:
        lines = ["Papers in, executive briefing",
                 "decks out, from a local model,",
                 "on your own machine."]
    for line in lines:
        d.text((pad, y), line, font=headline, fill=(214, 222, 240))
        y += 40 if not square else 46

    # ── the facts ──
    y += 20 if not square else 26
    facts = [("Swift + WebKit", BLUE), ("local models", SOFT), ("MIT", DIM), ("macOS 13+", DIM)]
    x = pad
    for text, colour in facts:
        d.text((x, y), text, font=small, fill=colour)
        x += d.textlength(text, font=small) + 20

    # ── the price, bottom left ──
    price = font(MONO, 26 if not square else 30)
    label = "£7"
    w_lab = d.textlength(label, font=price)
    bx1 = pad + int(w_lab + 34)
    bx0 = pad
    by1 = height - (54 if not square else 70)
    by0 = by1 - 44
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=9, fill=BLUE)
    d.text((bx0 + 17, by0 + 8), label, font=price, fill=(255, 255, 255))

    cap = "the built app"
    cf = font(MONO, 15 if not square else 18)
    d.text((bx1 + 14, by0 + 14), cap, font=cf, fill=DIM)

    return canvas


def main() -> int:
    icon_path = ROOT / "Resources" / "icon_1024.png"
    if not icon_path.exists():
        print("missing", icon_path)
        return 1
    icon = Image.open(icon_path).convert("RGBA")

    OUT.mkdir(parents=True, exist_ok=True)

    cover = build(1200, 630, icon, square=False)
    cover.save(OUT / "cover.png", optimize=True)
    print("wrote", OUT / "cover.png", cover.size)

    thumb = build(1200, 1200, icon, square=True)
    thumb.save(OUT / "thumbnail.png", optimize=True)
    print("wrote", OUT / "thumbnail.png", thumb.size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
