"""Bot's Field Sketches as pencil strokes (expansion C1, M14).

Each drawing is a tuple of strokes in a unit box (x right, y down), in the order Bot draws them,
the same way as the Skipper's Star-Whale (`finale.SKETCH`, which the whale's page reuses). The
box is drawn about twice as wide as it is tall. A sound is drawn as whoever makes it: a loon on
the water, a frog on its pad, larches leaning in the wind, a drum under the hull.

Crater's stars on the water hold one star more than the sky does (B-MECHANICS §5). A survey
marker drawn in fog or mist is its own drawing, the post broken by the fog's bands. A witness
scene's drawing ends on the good part (the Guardian's whiskers), so a page left with a gap
(`GAP`) is missing exactly that.
"""

from __future__ import annotations

import math
from functools import lru_cache

GAP = 0.7  # how much of a skipped witness drawing is on its page until Bot finishes it


def _ellipse(cx, cy, rx, ry, n=14, a0=0.0, a1=2 * math.pi):
    return tuple((round(cx + rx * math.cos(a0 + (a1 - a0) * k / n), 4),
                  round(cy + ry * math.sin(a0 + (a1 - a0) * k / n), 4)) for k in range(n + 1))


def _wave(x0, x1, y, amp, waves, n=16):
    return tuple((round(x0 + (x1 - x0) * k / n, 4),
                  round(y + amp * math.sin(2 * math.pi * waves * k / n), 4)) for k in range(n + 1))


def _star(x, y, r=0.025):
    """A small pencil star: two crossing strokes (half as wide, the box being twice as wide)."""
    return (((x - r / 2, y), (x + r / 2, y)), ((x, y - r), (x, y + r)))


def _dot(x, y):
    return ((x, y), (x + 0.006, y))


def _call(cx, cy, side):
    """Two arcs of sound coming off a call: side -1 to the left, +1 to the right, 0 upward."""
    if side == 0:
        a0, a1 = math.pi + 0.5, 2 * math.pi - 0.5
    else:
        a0, a1 = (2.5, 3.8) if side < 0 else (-0.65, 0.65)
    return (_ellipse(cx, cy, 0.035, 0.07, 6, a0, a1), _ellipse(cx, cy, 0.06, 0.12, 8, a0, a1))


def _heron():
    return (
        ((0.31, 0.50), (0.40, 0.45), (0.54, 0.45), (0.66, 0.50)),            # the back
        ((0.31, 0.50), (0.42, 0.56), (0.56, 0.56), (0.66, 0.50)),            # the belly
        ((0.31, 0.50), (0.27, 0.47), (0.29, 0.43), (0.26, 0.39)),            # the neck, folded back
        ((0.26, 0.39), (0.22, 0.375), (0.21, 0.40), (0.25, 0.415), (0.26, 0.39)),  # the head
        ((0.215, 0.385), (0.10, 0.41), (0.215, 0.40)),                       # the long bill
        ((0.42, 0.46), (0.44, 0.32), (0.52, 0.18), (0.62, 0.14), (0.60, 0.26), (0.56, 0.45)),  # the near wing
        ((0.46, 0.53), (0.52, 0.66), (0.62, 0.74), (0.64, 0.64), (0.58, 0.55)),  # the far wing, down
        ((0.66, 0.50), (0.88, 0.52)), ((0.66, 0.51), (0.87, 0.56)),          # the legs, trailing
        _dot(0.235, 0.39),
        ((0.05, 0.86), (0.40, 0.86)), ((0.55, 0.88), (0.95, 0.88)),          # the water far below
    )


def _fireflies():
    out = [((0.03, 0.82), (0.22, 0.78), (0.45, 0.80), (0.70, 0.76), (0.97, 0.79))]  # the bank
    for x, h in ((0.10, 0.18), (0.16, 0.12), (0.30, 0.20), (0.37, 0.14), (0.55, 0.17), (0.62, 0.11),
                 (0.80, 0.19), (0.88, 0.13)):
        base = 0.80 - 0.02 * math.sin(x * 9)
        out.append(((x, base), (x + 0.012, base - h * 0.6), (x + 0.03, base - h)))
    # The lane they fly along, dashed, and the lights on it.
    lane = _wave(0.08, 0.92, 0.42, 0.10, 1.0, 24)
    out += [lane[k:k + 2] for k in range(0, len(lane) - 1, 3)]
    for x, y in ((0.20, 0.38), (0.33, 0.30), (0.47, 0.46), (0.58, 0.26), (0.70, 0.40), (0.83, 0.33),
                 (0.40, 0.58), (0.76, 0.56)):
        out += _star(x, y, 0.03)
    return tuple(out)


def _loon():
    return (
        ((0.06, 0.64), (0.94, 0.64)),                                        # the water
        ((0.30, 0.62), (0.36, 0.55), (0.50, 0.51), (0.64, 0.52), (0.74, 0.57), (0.80, 0.62)),  # the back
        ((0.34, 0.60), (0.31, 0.50), (0.29, 0.42)),                          # the throat
        ((0.29, 0.42), (0.27, 0.37), (0.23, 0.355), (0.20, 0.37), (0.205, 0.40), (0.24, 0.41), (0.29, 0.42)),
        ((0.255, 0.41), (0.30, 0.47), (0.38, 0.53)),                         # the back of the neck
        ((0.205, 0.385), (0.12, 0.40), (0.205, 0.40)),                       # the bill, open
        _dot(0.235, 0.375),
        ((0.48, 0.55), (0.50, 0.55)), ((0.54, 0.555), (0.56, 0.555)),        # the checks on the back
        ((0.60, 0.565), (0.62, 0.565)), ((0.66, 0.575), (0.68, 0.575)),
        ((0.24, 0.70), (0.38, 0.70)), ((0.58, 0.72), (0.84, 0.72)),          # ripples
        *_call(0.12, 0.40, -1),
    )


def _frog():
    pad = _ellipse(0.50, 0.70, 0.30, 0.12, 18, 0.35, 2 * math.pi - 0.05)
    return (
        pad, (pad[-1], (0.50, 0.70), pad[0]),                                # the lily pad and its notch
        ((0.38, 0.66), (0.40, 0.56), (0.47, 0.50), (0.56, 0.50), (0.62, 0.56), (0.64, 0.66)),  # the frog
        ((0.44, 0.52), (0.45, 0.47), (0.48, 0.47), (0.49, 0.51)),            # the eyes
        ((0.53, 0.51), (0.54, 0.47), (0.57, 0.47), (0.58, 0.52)),
        _dot(0.465, 0.49), _dot(0.555, 0.49),
        ((0.45, 0.56), (0.51, 0.58), (0.57, 0.56)),                          # the mouth
        _ellipse(0.51, 0.615, 0.035, 0.04, 10),                              # the singing throat
        ((0.44, 0.62), (0.42, 0.68), (0.39, 0.69)), ((0.58, 0.62), (0.60, 0.68), (0.63, 0.69)),
        ((0.38, 0.66), (0.32, 0.62), (0.30, 0.68), (0.36, 0.69)),            # the back legs
        ((0.64, 0.66), (0.70, 0.62), (0.72, 0.68), (0.66, 0.69)),
        ((0.05, 0.77), (0.18, 0.77)), ((0.82, 0.77), (0.95, 0.77)),
        *_call(0.51, 0.45, 0),
    )


def _larch_wind():
    out = [((0.03, 0.85), (0.40, 0.82), (0.70, 0.84), (0.97, 0.81))]     # the shore
    for x, top in ((0.22, 0.30), (0.45, 0.22), (0.70, 0.34)):
        base = 0.84
        out.append(((x, base), (x + 0.025, top)))                           # the trunk, leaning
        for k in range(5):
            y = top + 0.06 + k * (base - top - 0.14) / 4
            lean = x + 0.025 * (base - y) / (base - top)
            w = 0.025 + k * 0.016
            out.append(((lean - w, y + 0.05), (lean, y), (lean + w * 1.4, y + 0.035)))  # swept with the wind
    out += [_wave(0.04, 0.36, 0.17, 0.015, 1.5), _wave(0.52, 0.95, 0.12, 0.015, 1.5),
            _wave(0.28, 0.82, 0.42, 0.012, 2.0)]                             # the wind itself
    return tuple(out)


def _reed_wall():
    out = [((0.03, 0.78), (0.97, 0.78))]                                    # the water
    k = 0
    x = 0.06
    while x < 0.95:
        if not 0.45 < x < 0.57:  # the opening in the wall
            h = 0.36 + 0.16 * ((k * 7) % 5) / 4
            lean = 0.012 * ((k * 3) % 3 - 1)
            out.append(((x, 0.78), (x + lean, 0.78 - h)))
            if k % 3 == 0:  # a cattail head
                out.append(_ellipse(x + lean * 0.9, 0.78 - h + 0.07, 0.006, 0.04, 8))
            k += 1
        x += 0.035
    out += [((0.51, 0.80), (0.51, 0.52)), ((0.51, 0.52), (0.56, 0.55), (0.51, 0.58))]  # the pennant stake
    out += [((0.10, 0.83), (0.14, 0.83)), ((0.30, 0.85), (0.35, 0.85)), ((0.70, 0.83), (0.76, 0.83))]
    return tuple(out)


def _survey_marker():
    return (
        ((0.05, 0.78), (0.95, 0.78)),                                        # the water
        ((0.03, 0.55), (0.15, 0.50), (0.30, 0.53), (0.45, 0.48), (0.62, 0.52), (0.80, 0.47), (0.97, 0.51)),
        ((0.50, 0.78), (0.50, 0.30)),                                        # the spar
        ((0.46, 0.40), (0.54, 0.40)),                                        # its cross plate
        _ellipse(0.50, 0.25, 0.025, 0.05, 12),                               # the ring on top
        ((0.50, 0.80), (0.50, 0.84)), ((0.50, 0.87), (0.50, 0.90)),          # its reflection
    )


def _survey_marker_fog():
    return (
        ((0.05, 0.78), (0.95, 0.78)),
        ((0.50, 0.78), (0.50, 0.67)), ((0.50, 0.58), (0.50, 0.47)), ((0.50, 0.39), (0.50, 0.30)),
        _ellipse(0.50, 0.25, 0.025, 0.05, 12),
        _wave(0.05, 0.95, 0.62, 0.012, 3.0), _wave(0.10, 0.90, 0.43, 0.012, 2.5),   # a great deal of fog
        _wave(0.02, 0.70, 0.52, 0.010, 2.0), _wave(0.35, 0.98, 0.71, 0.010, 2.0),
        _wave(0.00, 0.45, 0.33, 0.010, 1.5), _wave(0.58, 1.00, 0.20, 0.010, 1.5),
    )


# The sky over the caldera, and the same sky lying on its water.
SKY_STARS = ((0.10, 0.12), (0.22, 0.24), (0.33, 0.08), (0.47, 0.18), (0.60, 0.10), (0.72, 0.25),
             (0.85, 0.14), (0.93, 0.30))
EXTRA_STAR = (0.40, 0.72)  # in the water, with no star above it


def _sky_reflection():
    out = [((0.02, 0.50), (0.98, 0.50))]                                    # the water's edge
    for x, y in SKY_STARS:
        out += _star(x, y)
    for x, y in SKY_STARS:
        out += _star(x + 0.006, 1.0 - y)                                    # each one again, below
    out += [((0.08, 0.60), (0.16, 0.60)), ((0.55, 0.64), (0.66, 0.64)), ((0.20, 0.84), (0.30, 0.84))]
    out += _star(*EXTRA_STAR)
    return tuple(out)


def _fog():
    return (
        ((0.02, 0.30), (0.18, 0.22), (0.35, 0.27), (0.52, 0.18), (0.70, 0.25), (0.85, 0.20), (0.98, 0.26)),
        ((0.03, 0.84), (0.97, 0.84)),                                        # the water
        ((0.25, 0.84), (0.27, 0.62), (0.29, 0.84)), ((0.23, 0.72), (0.27, 0.68), (0.31, 0.72)),  # drowned pines
        ((0.72, 0.84), (0.735, 0.68), (0.75, 0.84)),
        _wave(0.04, 0.70, 0.40, 0.012, 2.0), _wave(0.30, 0.97, 0.49, 0.012, 2.5),
        _wave(0.02, 0.60, 0.58, 0.012, 2.0), _wave(0.42, 0.98, 0.66, 0.012, 2.0),
        _wave(0.05, 0.85, 0.75, 0.010, 3.0),
    )


def _whiskered_guardian():
    shadow = ((0.40, 0.62), (0.50, 0.69), (0.65, 0.72), (0.80, 0.68), (0.88, 0.63))
    return (
        ((0.03, 0.55), (0.97, 0.55)),                                        # the water
        _ellipse(0.50, 0.56, 0.14, 0.05, 10, 0.15, math.pi - 0.15),          # rings spreading
        _ellipse(0.50, 0.56, 0.24, 0.085, 12, 0.15, math.pi - 0.15),
        *(shadow[k:k + 2] for k in range(0, len(shadow) - 1, 2)),             # the shape below, dashed
        ((0.42, 0.55), (0.45, 0.50), (0.50, 0.485), (0.55, 0.50), (0.58, 0.55)),  # the nose, just up
        _dot(0.53, 0.52),
        # The good part: the whiskers, laid out on the water.
        ((0.44, 0.53), (0.34, 0.56), (0.22, 0.52), (0.10, 0.57)),
        ((0.45, 0.545), (0.33, 0.60), (0.20, 0.62), (0.08, 0.66)),
        ((0.56, 0.53), (0.66, 0.56), (0.78, 0.52), (0.90, 0.57)),
        ((0.55, 0.545), (0.67, 0.60), (0.80, 0.62), (0.92, 0.66)),
    )


def _drum_grunt():
    return (
        ((0.28, 0.18), (0.72, 0.18)), ((0.30, 0.18), (0.36, 0.26), (0.64, 0.26), (0.70, 0.18)),  # the hull
        ((0.03, 0.20), (0.28, 0.20)), ((0.72, 0.20), (0.97, 0.20)),          # the water
        ((0.28, 0.66), (0.34, 0.56), (0.44, 0.50), (0.58, 0.51), (0.70, 0.57), (0.76, 0.62)),  # the hump
        ((0.28, 0.66), (0.36, 0.72), (0.52, 0.74), (0.68, 0.70), (0.76, 0.64)),  # the belly
        ((0.76, 0.62), (0.84, 0.56), (0.83, 0.70), (0.76, 0.64)),            # the tail
        ((0.46, 0.50), (0.52, 0.46), (0.66, 0.50)),                          # the long back fin
        ((0.38, 0.58), (0.37, 0.64), (0.38, 0.69)),                          # the gill
        _dot(0.33, 0.62), ((0.285, 0.67), (0.30, 0.68)),
        ((0.48, 0.73), (0.50, 0.79), (0.54, 0.74)),                          # a fin below
        *_call(0.50, 0.46, 0),                                               # the grunt, going up
    )


def _star_whale():
    from .finale import SKETCH
    return SKETCH


_ART = {
    "heron": _heron, "fireflies": _fireflies, "loon": _loon, "frog": _frog, "larch_wind": _larch_wind,
    "reed_wall": _reed_wall, "survey_marker": _survey_marker, "sky_reflection": _sky_reflection,
    "fog": _fog, "whiskered_guardian": _whiskered_guardian, "star_whale": _star_whale,
    "drum_grunt": _drum_grunt,
}
VARIANTS = {("survey_marker", "fog"): _survey_marker_fog}


@lru_cache(maxsize=None)
def art(subject: str, variant: str | None = None) -> tuple:
    """A subject's drawing (its variant's, if it has that one), as strokes in a unit box."""
    build = VARIANTS.get((subject, variant)) or _ART[subject]
    return tuple(tuple(tuple(point) for point in stroke) for stroke in build())


def subjects() -> tuple:
    return tuple(_ART)


def drawn(strokes, progress: float) -> list:
    """The strokes drawn so far, the last one partly: progress 0..1 over the whole drawing."""
    lengths = [sum(math.dist(a, b) for a, b in zip(s, s[1:])) for s in strokes]
    budget = min(1.0, max(0.0, progress)) * sum(lengths)
    out = []
    for stroke, length in zip(strokes, lengths):
        if budget <= 0.0:
            break
        if budget >= length:
            out.append(list(stroke))
            budget -= length
            continue
        part = [stroke[0]]
        for a, b in zip(stroke, stroke[1:]):
            step = math.dist(a, b)
            if budget >= step:
                part.append(b)
                budget -= step
            else:
                k = budget / step if step else 0.0
                part.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
                budget = 0.0
                break
        out.append(part)
        break
    return out
