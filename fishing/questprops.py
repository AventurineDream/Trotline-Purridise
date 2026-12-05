"""The quest places made real on the water: the Reed Passage's reed bed and the marks and buoys.

Pip & Pebble send Bot to three openings along the reed edge, and the passage they find runs
through a real reed bed: reeds and cattails fill Little Briar's reed zone, and a clear channel
runs in from each of the three reed-edge waypoints to the middle, so each mark sits in a gap in
the reed wall, and a thin stake with a red pennant (their map's pin) stands in each mouth.

Every other quest waypoint is something you can see as well: Cedar's practice buoys, the
yellow drift buoys and the blue jug they lead to, the lamp buoys round the Marked Pool, and on
Crater Caldera the survey spar and the green cove buoys. Each mark is a few boxes at the water
line (y = 0), built once with the lake. They are scenery only: nothing here collides or changes
a rule, and the positions come from lakes.json, so a mark and its quest place always agree.
"""

from __future__ import annotations

import math

import numpy as np

from .lakes import LAKES

# The reed bed: the reed zone's circle grown a little, with a wavy edge.
REED_BED_GROW = 2.0        # metres beyond the reed zone's radius, before the wave
REED_EDGE_WAVE = (4.0, 2.0)  # metres of the edge's 3- and 7-lobed waves
REED_SPACING = 2.4         # metres between clump rows
REED_JITTER = 0.9          # metres each clump strays from its row
CHANNEL_HALF = 4.5         # metres from a passage's centreline to the reeds either side
MOUTH_FLANK = 13.0         # metres either side of a mouth that the reed wall reaches out to
REED_SEED = 52011
# The reed-edge waypoints of the Reed Passage, whose mouths open the channels.
REED_OPENINGS = ("reed_edge_1", "reed_edge_2", "reed_edge_3")

# Colours are linear 0-1, as world faces take them.
RED = (.70, .16, .12)
WHITE = (.90, .89, .84)
YELLOW = (.93, .74, .16)
BLUE = (.16, .38, .78)
DARK = (.12, .20, .18)
LAMP = (1.0, .92, .62)
ORANGE = (.92, .44, .12)
GREEN = (.16, .48, .30)
WOOD = (.45, .33, .21)

UP = (0.0, 1.0, 0.0)
X_AXIS = (1.0, 0.0, 0.0)
Z_AXIS = (0.0, 0.0, 1.0)


def _segment_distance(px, pz, ax, az, bx, bz) -> float:
    dx, dz = bx - ax, bz - az
    t = ((px - ax) * dx + (pz - az) * dz) / max(1e-9, dx * dx + dz * dz)
    t = min(1.0, max(0.0, t))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def reed_passage(world):
    """(centre x, z, bed radius, openings [(x, z)]) for the lake's Reed Passage, or None."""
    rows = [(x, z, r) for name, x, z, r in world.zones if name == "reeds"]
    points = {row["id"]: row for row in LAKES.get(world.id, {}).get("waypoints", ())}
    if not rows or not all(ref in points for ref in REED_OPENINGS) or world.nebula:
        return None
    cx, cz, r = rows[0]
    openings = [(float(points[ref]["x"]), float(points[ref]["z"])) for ref in REED_OPENINGS]
    return float(cx), float(cz), float(r) + REED_BED_GROW, openings


def in_channel(passage, x, z) -> bool:
    """Whether (x, z) lies in the open water of a passage channel (no reeds there)."""
    cx, cz, _r, openings = passage
    return any(_segment_distance(x, z, ox, oz, cx, cz) < CHANNEL_HALF for ox, oz in openings)


def reed_passage_props(world, prop) -> list:
    """The reed bed's clumps: `prop(kind, x, z, h, shade)` rows for World.props.

    Clumps stand on a jittered grid inside the bed's wavy edge, out of the channels and off the
    bank. Beside each mouth the wall reaches out to the waypoint, so the mark sits in a gap.
    """
    passage = reed_passage(world)
    if passage is None:
        return []
    cx, cz, radius, openings = passage
    rng = np.random.default_rng(REED_SEED)
    out = []
    reach = radius + max(math.hypot(ox - cx, oz - cz) - radius for ox, oz in openings) + 6.0
    steps = np.arange(-reach, reach + 1e-6, REED_SPACING)
    for gx in steps:
        for gz in steps:
            jx, jz = rng.uniform(-REED_JITTER, REED_JITTER, 2)
            kind_roll, h_roll, shade = rng.random(), rng.random(), rng.uniform(.82, 1.0)
            x, z = cx + gx + jx, cz + gz + jz
            d = math.hypot(x - cx, z - cz)
            theta = math.atan2(z - cz, x - cx)
            edge = radius + REED_EDGE_WAVE[0] * math.sin(3 * theta + 1.3) + REED_EDGE_WAVE[1] * math.sin(7 * theta)
            if d > edge and not _flanks_mouth(passage, x, z):
                continue
            if in_channel(passage, x, z):
                continue
            if float(world.shore_sd(x, z)) > -1.0 or world.slip.contains(x, z):
                continue
            if kind_roll < 0.35:
                out.append(prop("cattail", x, z, 1.9 + 0.7 * h_roll, shade))
            else:
                out.append(prop("reed", x, z, 2.3 + 0.8 * h_roll, shade))
    return out


def _flanks_mouth(passage, x, z) -> bool:
    """Beside a mouth, out as far as its waypoint: the reed wall either side of the opening."""
    cx, cz, _r, openings = passage
    for ox, oz in openings:
        length = math.hypot(ox - cx, oz - cz)
        ux, uz = (ox - cx) / length, (oz - cz) / length
        along = (x - cx) * ux + (z - cz) * uz
        side = abs(-(x - cx) * uz + (z - cz) * ux)
        if length - 18.0 <= along <= length + 1.5 and side <= MOUTH_FLANK:
            return True
    return False


# --- the marks ------------------------------------------------------------------------------

def _boxes(x, z, parts):
    """World faces for `parts`: (dx, y, dz, size (w, h, d), colour) boxes at (x, z)."""
    from .world import _box
    faces = []
    for dx, y, dz, size, colour in parts:
        faces += _box((x + dx, y, z + dz), X_AXIS, UP, Z_AXIS, size, colour)
    return faces


def _stake(x, z):
    """Pip & Pebble's pin: a thin stake with a red pennant and a white tie."""
    return _boxes(x, z, (
        (0.0, 0.85, 0.0, (.08, 2.3, .08), WOOD),
        (.26, 1.78, 0.0, (.46, .28, .03), RED),
        (0.0, 1.42, 0.0, (.12, .06, .12), WHITE),
    ))


def _practice(x, z):
    """A red can buoy with a white band: the practice course."""
    return _boxes(x, z, (
        (0.0, .32, 0.0, (.62, .95, .62), RED),
        (0.0, .52, 0.0, (.66, .18, .66), WHITE),
        (0.0, .88, 0.0, (.36, .18, .36), RED),
    ))


def _drift(x, z):
    """A yellow drift buoy on a short staff with a flag."""
    return _boxes(x, z, (
        (0.0, .18, 0.0, (.72, .58, .72), YELLOW),
        (0.0, .95, 0.0, (.06, 1.2, .06), DARK),
        (.18, 1.38, 0.0, (.32, .2, .03), ORANGE),
    ))


def _jug(x, z):
    """The blue jug, floating on its side a little, cap up: what the drift buoys lead to."""
    return _boxes(x, z, (
        (0.0, .16, 0.0, (.46, .5, .4), BLUE),
        (0.0, .48, 0.0, (.18, .16, .18), BLUE),
        (0.0, .6, 0.0, (.2, .08, .2), WHITE),
        (.3, .3, 0.0, (.06, .3, .16), BLUE),
    ))


def _lamp(x, z):
    """A lamp buoy: a dark float, a little cage and a pale lamp on top."""
    return _boxes(x, z, (
        (0.0, .28, 0.0, (.6, .8, .6), DARK),
        (.12, .82, .12, (.04, .4, .04), DARK),
        (-.12, .82, -.12, (.04, .4, .04), DARK),
        (0.0, .86, 0.0, (.26, .26, .26), LAMP),
        (0.0, 1.04, 0.0, (.34, .06, .34), DARK),
    ))


def _survey(x, z):
    """A tall orange and white survey spar with a cross plate."""
    return _boxes(x, z, (
        (0.0, .7, 0.0, (.36, 1.8, .36), ORANGE),
        (0.0, .55, 0.0, (.4, .22, .4), WHITE),
        (0.0, 1.15, 0.0, (.4, .22, .4), WHITE),
        (0.0, 1.72, 0.0, (.7, .1, .1), ORANGE),
        (0.0, 1.72, 0.0, (.1, .1, .7), ORANGE),
    ))


def _cove(x, z):
    """A green can buoy with a white band: a safe cove."""
    return _boxes(x, z, (
        (0.0, .32, 0.0, (.62, .95, .62), GREEN),
        (0.0, .62, 0.0, (.66, .16, .66), WHITE),
    ))


# Each quest waypoint, and each area that is marked in the water, by id prefix.
MARK_STYLES = (
    ("reed_edge_", _stake),
    ("practice_buoy_", _practice),
    ("drift_buoy_3", _jug),
    ("drift_buoy_", _drift),
    ("lamp_buoy_", _lamp),
    ("survey_marker", _survey),
    ("safe_cove_", _cove),
)
# Areas that need no buoy of their own: the landing's edge, the pool the lamp buoys ring, and
# the Nebula's calm reflection, which is the water itself.
UNMARKED_AREAS = frozenset({"briar:landing_edge", "cedar:marked_pool", "nebula:calm_reflection"})


def style_for(place_id: str):
    """The mark builder for a waypoint or area id (no lake prefix), or None."""
    return next((build for prefix, build in MARK_STYLES if place_id.startswith(prefix)), None)


def quest_mark_faces(world) -> list:
    """World faces for every waypoint and marked area on this lake."""
    lake = LAKES.get(world.id, {})
    faces = []
    for group in ("waypoints", "areas"):
        for row in lake.get(group, ()):
            build = style_for(row["id"])
            if build is not None and "x" in row:
                faces += build(float(row["x"]), float(row["z"]))
    return faces
