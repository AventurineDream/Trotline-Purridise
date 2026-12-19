"""The quest places made real on the water: the Reed Passage's reed bed and the marks and buoys.

Pip & Pebble send Bot to three openings along the reed edge, and the passage they find runs
through a real reed bed: reeds and cattails fill Little Briar's reed zone, and a clear channel
runs in from each of the three reed-edge waypoints to the middle, so each mark sits in a gap in
the reed wall, and a thin stake with a red pennant (their map's pin) stands in each mouth.

Every other quest waypoint is something you can see as well: Cedar's practice buoys, the
yellow drift buoys, the lamp buoys round the Marked Pool, and on Crater Caldera the survey spar
and the green cove buoys; the expansion's snags, posts and Doc's old stakes. Each mark is a few
boxes at the water line (y = 0), built once with the lake. They are scenery only: nothing here
collides or changes a rule, and the positions come from lakes.json, so a mark and its quest
place always agree.

What the save changes is drawn apart (`state_faces`, B3/B4): the things Bot can bring up (the blue
jug wedged on the riprap, Pebble's crayon tin, Bea's stones, Astra's survey rings), which stand
until `v2.placed` says they were taken, and every item the Skipper has set at a mark, whose lamps
light at dusk. A riddle spot (C3) has nothing on it.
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


SNAG = (.34, .29, .23)
STONE = (.46, .45, .42)
PALE = (.80, .78, .72)
PAPER = (.94, .88, .76)
ROPE = (.70, .60, .42)


def _snag(x, z):
    """A heron-road snag: a grey dead trunk standing out of the water with one broken branch."""
    return _boxes(x, z, (
        (0.0, 1.0, 0.0, (.34, 2.4, .34), SNAG),
        (.32, 1.7, 0.0, (.7, .12, .12), SNAG),
        (-.1, 2.3, .08, (.18, .5, .18), SNAG),
    ))


def _post(x, z):
    """A wooden post standing in the water: a dock piling, the bathhouse walk, a mooring."""
    return _boxes(x, z, (
        (0.0, .7, 0.0, (.24, 1.8, .24), WOOD),
        (0.0, 1.62, 0.0, (.3, .06, .3), DARK),
    ))


def _old_stake(x, z):
    """One of Doc's old landmarks: a leaning grey stake with a faded white rag."""
    return _boxes(x, z, (
        (0.0, .8, 0.0, (.1, 2.0, .1), SNAG),
        (.16, 1.6, 0.0, (.26, .2, .03), PALE),
    ))


# Each quest waypoint, and each area that is marked in the water, by id prefix. None marks a place
# whose prop belongs to the save instead (`state_faces`): a thing Bot can take, or nothing yet.
MARK_STYLES = (
    ("reed_edge_", _stake),
    ("practice_buoy_stray", None),
    ("practice_buoy_", _practice),
    ("drift_buoy_", _drift),
    ("lamp_buoy_", _lamp),
    ("survey_marker", _survey),
    ("safe_cove_", _cove),
    ("snag_", _snag),
    ("dock_lantern_", _post),
    ("bath_lantern_", _post),
    ("your_lantern", _post),
    ("garden_mooring", _post),
    ("doc_route_", _old_stake),
)
# Areas that need no buoy of their own: the landing's edge, the pool the lamp buoys ring, and
# the Nebula's calm reflection, which is the water itself.
UNMARKED_AREAS = frozenset({"briar:landing_edge", "cedar:marked_pool", "nebula:calm_reflection",
                            "cedar:old_jug_spot"})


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


# --- what the save changes (B3, B4) -----------------------------------------------------------

def _tin(x, z, lit=False):
    """Pebble's crayon tin, lid just out of the water, on a little red and white float."""
    return _boxes(x, z, (
        (0.0, .03, 0.0, (.34, .14, .24), GREEN),
        (.36, .08, 0.0, (.14, .16, .14), RED),
        (.36, .2, 0.0, (.1, .08, .1), WHITE),
    ))


def _cap(x, z, lit=False):
    """Freya's lens cap, floating black side up, its strap trailing."""
    return _boxes(x, z, (
        (0.0, .03, 0.0, (.18, .05, .18), DARK),
        (.18, .02, 0.0, (.2, .02, .04), DARK),
    ))


def _pumice(x, z, lit=False):
    """A pumice stone, pale and riding high, the way only pumice can."""
    return _boxes(x, z, (
        (0.0, .1, 0.0, (.42, .22, .34), PALE),
        (.12, .2, -.05, (.2, .1, .18), PALE),
    ))


def _stone(x, z, lit=False):
    """One of Basalt Bea's stones: a flat grey stone on the shallows."""
    return _boxes(x, z, (
        (0.0, .08, 0.0, (.52, .2, .4), STONE),
        (.1, .2, .04, (.24, .08, .2), STONE),
    ))


def _light_reed(x, z, lit=False):
    """A humming light-reed: tall and pale, its tip glowing faintly at night."""
    faces = _boxes(x, z, ((0.0, 1.2, 0.0, (.06, 2.4, .06), GREEN),))
    tip = _boxes(x, z, ((0.0, 2.45, 0.0, (.12, .2, .12), LAMP),))
    return faces + _glow(tip, lit)


def _rings(x, z, lit=False):
    """One of Astra's survey rings: eight orange floats in a ring around a white one."""
    parts = [(1.3 * math.cos(a * math.pi / 4), .12, 1.3 * math.sin(a * math.pi / 4), (.26, .24, .26), ORANGE)
             for a in range(8)]
    return _boxes(x, z, parts + [(0.0, .16, 0.0, (.3, .3, .3), WHITE)])


def _jug_at(x, z, lit=False):
    return _jug(x, z)


def _stray(x, z, lit=False):
    return _practice(x, z)


def _glow(faces, lit):
    """Lamp faces that light at dusk (the existing night-lighting: an emissive face)."""
    from dataclasses import replace
    return [replace(face, emissive=1.0) for face in faces] if lit else faces


def _birdhouse(x, z, lit=False):
    """One of Silas's birdhouses, on top of its snag."""
    return _boxes(x, z, (
        (0.0, 2.72, 0.0, (.36, .36, .32), WOOD),
        (0.0, 2.96, 0.0, (.46, .1, .42), RED),
        (0.0, 2.72, .17, (.1, .1, .02), DARK),
    ))


def _hung_lantern(colour):
    def build(x, z, lit=False):
        frame = _boxes(x, z, ((0.0, 1.78, 0.0, (.04, .14, .04), DARK),))
        light = _boxes(x, z, ((0.0, 1.6, 0.0, (.26, .3, .26), colour),))
        return frame + _glow(light, lit)
    return build


def _shackle(x, z, lit=False):
    """Sparky's new shackle on the mended buoy."""
    return _boxes(x, z, ((0.0, 1.02, 0.0, (.16, .1, .06), STONE),))


def _refilled(x, z, lit=False):
    """The lamp buoy's lamp, full again: it lights with the others' hour."""
    return _glow(_boxes(x, z, ((0.0, .86, 0.0, (.28, .28, .28), LAMP),)), lit)


def _crumbs(x, z, lit=False):
    """Biscuit's crumbs, scattered on the cool water of the seep."""
    return _boxes(x, z, [(.6 * math.cos(a * 2.4), .01, .6 * math.sin(a * 2.4) * (1 + a % 3) / 2,
                          (.07, .02, .07), PAPER) for a in range(9)])


def _raft(x, z, lit=False):
    """Selene's moon-garden raft, tied fast to the mooring post."""
    return _boxes(x, z, (
        (2.2, .08, 0.0, (2.2, .16, 1.6), WOOD),
        (1.0, .55, 0.0, (2.0, .04, .04), ROPE),
        (2.4, .3, .3, (.3, .3, .3), GREEN),
        (2.0, .3, -.4, (.24, .36, .24), PALE),
    ))


# What stands at a mark from the start until it is taken (B3), by place reference. A riddle spot,
# the treasure under one and the jug's new mark stand empty.
STANDING = {
    "briar:crayon_tin": _tin,
    "cedar:practice_buoy_stray": _stray,
    "cedar:blue_jug": _jug_at,
    "flathead:lens_cap": _cap,
    "crater:pumice_float": _pumice,
    "nebula:hum_reed": _light_reed,
    "briar:bea_stone": _stone,
    "cedar:bea_stone": _stone,
    "flathead:bea_stone": _stone,
    **{f"nebula:survey_ring_{i}": _rings for i in (1, 2, 3)},
}
# Waypoints with nothing on them until the save sets something there, by design: the Reed Passage's
# ends and Marigold's seep (the channels are the mark), the jug's new place, and the riddle spots
# with the treasure under the last one (C3: real but unmarked).
OPEN_WATER = frozenset({"briar:reed_seep", "briar:reed_passage_south", "briar:reed_passage_north",
                        "cedar:jug_mark", "cedar:patch_treasure", "cedar:quill_glint",
                        *(f"cedar:patch_riddle_{i}" for i in (1, 2, 3)), "nebula:three_stars"})
# What an item looks like once it is set at a mark (B4).
PLACED = {
    "birdhouse": _birdhouse,
    "dock_lantern": _hung_lantern(LAMP),
    "paper_lantern": _hung_lantern(PAPER),
    "your_lantern": _hung_lantern((1.0, .78, .42)),
    "mended_buoy": _shackle,
    "lamp_oil": _refilled,
    "blue_jug": _jug_at,
    "crumb_sack": _crumbs,
    "mooring_line": _raft,
}
# Lamps light when the night is this far in (the fireflies' threshold, ambient.py).
LIT_NIGHT = 0.25


def state_faces(state, world, light=None) -> list:
    """World faces for what the save has put on this lake or still leaves standing there.

    Rebuilt only when `v2.placed` or the lamps' lit state changes; the list is kept on the world.
    """
    from .lakes import place
    from .placing import placed
    if world.placeholder:
        return []
    found = placed(state)
    lit = bool(light is not None and light.get("night", 0.0) > LIT_NIGHT)
    key = (tuple(sorted((ref, item) for ref, item in found.items() if ref.startswith(world.id + ":"))), lit)
    cache = world.__dict__.get("_state_props")
    if cache is not None and cache[0] == key:
        return cache[1]
    faces = []
    for ref, build in STANDING.items():
        if ref.partition(":")[0] == world.id and ref not in found:
            row = place(ref)
            if row is not None:
                faces += build(float(row[1]["x"]), float(row[1]["z"]), lit)
    for ref, value in found.items():
        item_id, _, species = value.partition(":") if isinstance(value, str) else ("", "", "")
        build = PLACED.get(item_id)
        if species and item_id.endswith("lantern"):
            from .handoff import species_colour
            build = _hung_lantern(species_colour(species, (1.0, .78, .42)))
        row = place(ref) if ref.partition(":")[0] == world.id else None
        if build is not None and row is not None and "x" in row[1]:
            faces += build(float(row[1]["x"]), float(row[1]["z"]), lit)
    world.__dict__["_state_props"] = (key, faces)
    return faces
