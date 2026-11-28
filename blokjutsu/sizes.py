"""Exact-ratio size presets on a multiple-of-16 grid, and the size-step choices."""
from __future__ import annotations

from fractions import Fraction
from math import gcd

ASPECTS = ("16:9", "3:2", "4:3", "1:1", "3:4", "2:3", "9:16")
STEPS = (16, 32, 64, 128, 256, 512, 1024, 2048)
DEFAULT_STEP = 128
MIN_SIDE = 128                    # px: the shorter side, at least
MAX_AREA = 2048 * 2048            # px: about 4.2 MP, a practical limit (time, memory, quality), not the model's


def ratio(aspect):
    a, b = map(int, aspect.split(":"))
    return a, b


def presets(aspect):
    """Every size of this exact shape with both sides multiples of 16, the shorter side at least MIN_SIDE and the
    area at most MAX_AREA, smallest first."""
    return same_shape(*ratio(aspect))


def same_shape(width, height):
    """Every size of exactly the shape width:height on the 16-pixel grid, within MIN_SIDE and MAX_AREA."""
    g = gcd(width, height)
    a, b = width // g, height // g
    unit_w, unit_h = 16 // gcd(a, 16), 16 // gcd(b, 16)     # smallest m with a·m and b·m multiples of 16
    unit = unit_w * unit_h // gcd(unit_w, unit_h)
    out, m = [], unit
    while a * m * b * m <= MAX_AREA:
        if min(a, b) * m >= MIN_SIDE:
            out.append((a * m, b * m))
        m += unit
    return out


def aspect_of(width, height):
    """The listed aspect ratio that (width, height) matches exactly, else None."""
    g = gcd(width, height)
    reduced = f"{width // g}:{height // g}"
    return reduced if reduced in ASPECTS else None


def label(width, height):
    """Megapixels to one decimal place, always shown (1.0 MP), so the stepper's text holds still while it steps;
    two places below 0.1 MP, where one would read 0.0."""
    mp = width * height / 1e6
    return f"{mp:.2f} MP" if mp < 0.095 else f"{mp:.1f} MP"


def ratio_label(width, height):
    """The listed aspect if (width, height) matches one exactly, else the ratio rounded to two places, e.g. 1.37:1."""
    return aspect_of(width, height) or f"{width / height:.2f}:1"


FACTORS = (Fraction(1, 2), Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(3), Fraction(4))


def factor_label(width, height, base_width):
    """Megapixels, and the scale from a starting width when it is a round one: 2.4 MP (×1.5)."""
    k = Fraction(width, base_width) if base_width else None
    return f"{label(width, height)} (×{float(k):g})" if k in FACTORS else label(width, height)
