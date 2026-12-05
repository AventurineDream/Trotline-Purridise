"""The objective marker: a gold diamond hovering over where the tracked quest wants you.

In play, the places the HUD's quest asks for next (questmarks: the unfinished, next marks
on this lake) each get a diamond floating a few metres over the water, with the distance
from the boat beneath it in feet or metres (the Units setting). A place off screen or
behind the camera is pinned to the screen's edge with an arrow pointing the way to turn.
Inside a place's radius the distance reads "here".

A step with no set place has no marker. That covers a step that names no place at all
("catch any fish") and one whose place is a ring of water around where the Skipper
already is ("set a line anywhere near the landing"). A ring has no spot to point at, so
while the boat is inside it there is no marker. Out beyond it, the marker stands on the
ring's near edge, the way back into it, and never on its centre.

The marker is screen paint over the 3D frame, drawn before the HUD so the panels stay on
top; it reads the frame's own camera, so first and third person, a turned view and a
staged camera all place it right. Settings → Objective marker turns it off.
"""

from __future__ import annotations

import math

import numpy as np

from . import units
from .questmarks import marks, tracked_quest_id

HOVER_M = 5.0          # metres above the water the diamond floats
BOB_M = 0.35           # metres of gentle bob (none with Reduced motion)
MAX_TARGETS = 3        # an unordered step can ask for many places: show the nearest three
EDGE_INSET = 0.035     # share of the width kept clear at the side for a pinned marker
EDGE_BAND = (0.33, 0.6)  # the height band pins keep to: clear of the HUD's top and bottom panels
GOLD = (255, 205, 96)
INK = (24, 30, 30)


def enabled(state) -> bool:
    v2 = getattr(state, "v2", None)
    settings = v2.get("settings") if isinstance(v2, dict) else None
    return not isinstance(settings, dict) or settings.get("objective_marker", True) is not False


def targets(state, world, content) -> list:
    """The marks to hover over now, nearest first: the HUD quest's next places on this lake.

    The quest the HUD tracks leads; when it has nothing here (its places are on another
    water), the first quest in journal order that does takes its place.
    """
    pending = [m for m in marks(state, world, content)
               if m.next and not m.done and m.lake_id == world.id
               and marker_point(state, m) is not None]
    if not pending:
        return []
    tracked = tracked_quest_id(state, content)
    quest = tracked if any(m.quest_id == tracked for m in pending) else pending[0].quest_id
    chosen = [m for m in pending if m.quest_id == quest]
    chosen.sort(key=lambda m: distance_to(state, m))
    return chosen[:MAX_TARGETS]


def marker_point(state, mark) -> tuple[float, float] | None:
    """Where on the water the marker for `mark` stands, or None when it has none.

    A place's own point, except for a ring ("somewhere near"): none while the boat is
    within it, else the nearest point of its outer edge.
    """
    if not mark.around:
        return mark.x, mark.z
    dx, dz = state.x - mark.x, state.z - mark.z
    d = math.hypot(dx, dz)
    if d <= mark.radius:
        return None
    return mark.x + dx / d * mark.radius, mark.z + dz / d * mark.radius


def distance_to(state, mark) -> float:
    """Metres from the boat to the place's edge (0 inside it)."""
    return max(0.0, math.hypot(mark.x - state.x, mark.z - state.z) - float(mark.radius))


def distance_label(state, mark) -> str:
    metres = distance_to(state, mark)
    return "here" if metres <= 0.0 else units.distance(metres, units.state_units(state))


def screen_place(camera, x, y, z, width, height):
    """Where a world point lands on a width×height frame.

    Returns:
        (sx, sy, on_screen, (dx, dy)): the pixel, whether it is inside the frame, and for a
        point off screen or behind the camera, the unit direction from the frame's centre
        toward it (screen axes, y down), along which the marker is pinned to the edge.
    """
    cam = camera.world_to_cam(np.array([[x, y, z]], np.float32))[0]
    cx, cy, cz = (float(v) for v in cam)
    if cz > 0.25:
        sx = (cx / cz / camera.tanx * 0.5 + 0.5) * width
        sy = (1.0 - (cy / cz / camera.tany * 0.5 + 0.5)) * height
        if 0.0 <= sx < width and 0.0 <= sy < height:
            return sx, sy, True, (0.0, 0.0)
        dx, dy = sx - width * 0.5, sy - height * 0.5
    else:
        # Behind: the sideways sense still holds (behind-right is "turn right"), and it
        # sinks to the bottom edge, the way back. Both in half-frame (NDC) units.
        dx = cx / max(1e-6, camera.tanx)
        dy = (abs(cz) + 1.0) / max(1e-6, camera.tany)
    n = math.hypot(dx, dy) or 1.0
    return None, None, False, (dx / n, dy / n)


def edge_side(direction) -> int:
    """-1 to pin on the left edge, 1 on the right: the way to turn toward the place."""
    return -1 if direction[0] < 0 else 1


def edge_point(direction, width, height, slot=0, spacing=0.0):
    """Where an off-screen marker is pinned: on the left or right edge, the way to turn.

    Pins keep to the clear band between the HUD's top and bottom panels (EDGE_BAND of the
    height), stacked from the band's top in `slot` order (nearest first), `spacing` px apart.
    """
    side = edge_side(direction)
    x = width * (0.5 + side * (0.5 - EDGE_INSET))
    top, bottom = height * EDGE_BAND[0], height * EDGE_BAND[1]
    return x, min(bottom, top + slot * spacing)


def _triangle(frame, points, rgb):
    """Fill a triangle given its three (x, y) corners."""
    h, w = frame.shape[:2]
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, x1 = max(0, int(min(xs))), min(w, int(math.ceil(max(xs))) + 1)
    y0, y1 = max(0, int(min(ys))), min(h, int(math.ceil(max(ys))) + 1)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    (ax, ay), (bx, by), (qx, qy) = points

    def side(px, py, ex, ey, fx, fy):
        return (fx - ex) * (py - ey) - (fy - ey) * (px - ex)

    d1, d2, d3 = side(xx, yy, ax, ay, bx, by), side(xx, yy, bx, by, qx, qy), side(xx, yy, qx, qy, ax, ay)
    inside = ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))
    frame[y0:y1, x0:x1][inside] = np.array(rgb, np.uint8)


def _arrow(frame, x, y, direction, size, rgb):
    """An arrowhead at (x, y) pointing along `direction`, with a dark edge."""
    dx, dy = direction
    px, py = -dy, dx
    for grow, colour in ((1.5, INK), (0.0, rgb)):
        s = size + grow
        tip = (x + dx * s * 1.6, y + dy * s * 1.6)
        left = (x + px * s - dx * s * 0.2, y + py * s - dy * s * 0.2)
        right = (x - px * s - dx * s * 0.2, y - py * s - dy * s * 0.2)
        _triangle(frame, (tip, left, right), colour)


def draw(painter, frame, state, world, content, camera) -> list:
    """Paint the objective markers on `frame`; returns [(x, y, label)] drawn, for tests.

    `painter` is the UI: its _shape, _text, _measure, _size and cell primitives.
    """
    if camera is None or not enabled(state) or not hasattr(camera, "world_to_cam"):
        return []
    found = targets(state, world, content)
    if not found:
        return []
    h, w = frame.shape[:2]
    v2 = getattr(state, "v2", {})
    settings = v2.get("settings", {}) if isinstance(v2, dict) else {}
    bob = 0.0 if settings.get("reduced_motion") else BOB_M * math.sin(float(getattr(state, "anim", 0.0)) * 1.7)
    size = max(7, min(14, h // 60))
    text_size = painter._size(frame, "small")
    text_h = painter.cell(text_size)[1]
    drawn = []
    slots = {-1: 0, 1: 0}
    spacing = size * 2 + text_h + 10
    for mark in found:
        label = distance_label(state, mark)
        mx, mz = marker_point(state, mark)
        sx, sy, on_screen, direction = screen_place(camera, mx, HOVER_M + bob, mz, w, h)
        if on_screen:
            # Under a HUD panel (last frame's, the layout holds still) it slides down to just
            # below the panel, still on its stem, so a high third-person view keeps it readable.
            for px, py, pw, ph in getattr(painter, "_last_hud_rects", ()) or ():
                if px - size <= sx <= px + pw + size and py - size - text_h <= sy <= py + ph + size:
                    sy = py + ph + size + 4
            # A dotted stem down to the water, so the diamond reads as standing over its place.
            foot = screen_place(camera, mx, 0.0, mz, w, h)
            if foot[2]:
                top, bottom = int(sy) + size + 2, int(foot[1])
                for py in range(top, min(h, bottom), 4):
                    if 0 <= int(sx) < w and py >= 0:
                        frame[py:py + 2, max(0, int(sx)):int(sx) + 1] = np.array(GOLD, np.uint8)
            x, y = sx, sy
        else:
            side = edge_side(direction)
            x, y = edge_point(direction, w, h, slots[side], spacing)
            slots[side] += 1
            # The arrow points out past the edge: turn this way.
            x -= side * (size + 2)
            _arrow(frame, x + side * (size + 4), y, (float(side), 0.0), max(4, size - 2), GOLD)
        painter._shape(frame, "diamond", x, y, size, GOLD)
        painter._shape(frame, "diamond ring", x, y, max(2, size - 4), INK)
        text_w = painter._measure(label, text_size, "sans")
        tx = int(min(w - text_w - 4, max(4, x - text_w / 2)))
        ty = int(y + size + 4)
        if ty + text_h > h - 4:
            ty = int(y - size - 4 - text_h)
        painter._text(frame, label, tx, ty, text_size, GOLD, True, "sans")
        drawn.append((x, y, label))
    return drawn
