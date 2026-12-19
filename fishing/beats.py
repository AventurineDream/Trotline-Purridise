"""B5: the six scripted moments an observe wait plays once, in the last third of the wait, and
B13's concert light, which plays each time Lyra's concert does.

Each is a few seconds of ambient art built from what the lakes already draw: ambient.py's
heron and firefly motes, the caldera's steam wisps, a glint like a prop light, and rings on
the water. Nothing here is saved. The quest's own step data records that a beat played (the
M3 "beat played" key for the done line), so a reload never plays it twice. Reduced Motion is
the game's "effects off": `crumb_drift` then doesn't play at all, so its line stays silent,
and the others hold one still frame, as the rest of the wildlife does.
"""
from __future__ import annotations

import math

from .content import GATHERING_BEATS, OBSERVE_BEATS

DURATION = 14.0  # real seconds on the state's animation clock
MAX_BEAT_FACES = 32  # ambient.MAX_FACES leaves room for this beside the birds and fireflies


def _reduced(state) -> bool:
    return bool(state.v2.get("settings", {}).get("reduced_motion", False))


def _toward_shore(world, x, z) -> tuple[float, float]:
    """The unit direction the bank lies in (the signed shore distance rises toward it)."""
    d = 2.0
    gx = float(world.shore_sd(x + d, z)) - float(world.shore_sd(x - d, z))
    gz = float(world.shore_sd(x, z + d)) - float(world.shore_sd(x, z - d))
    n = math.hypot(gx, gz)
    return (gx / n, gz / n) if n > 1e-6 else (0.0, 1.0)


def _origin(state, world, beat_id, step) -> tuple[float, float, float, float]:
    """Where the beat happens and its direction, as (x, z, dx, dz)."""
    from . import lakes
    x, z = float(state.x), float(state.z)
    ahead = (math.sin(state.yaw), math.cos(state.yaw))
    ref = step.get("waypoint_id") or step.get("area_id")
    found = lakes.place(ref) if isinstance(ref, str) else None
    centre = (found[1]["x"], found[1]["z"]) if found and "x" in found[1] else None
    if beat_id == "heron_flight_north":
        return x - 10.0, z - 14.0, 0.0, 1.0
    if beat_id == "crumb_drift":
        if centre and math.hypot(centre[0] - x, centre[1] - z) < 15.0:
            x, z = centre  # where the crumbs were scattered
        return (x, z, *_toward_shore(world, x, z))
    if beat_id == "firefly_lane":
        sx, sz = _toward_shore(world, x, z)
        return x + sx * 6.0, z + sz * 6.0, -sz, sx  # along the bank, between the boat and the reeds
    if beat_id == "spring_steam":
        vents = list((world.environment or {}).get("thermal", ())) if getattr(world, "caldera", False) else []
        near = min(vents, key=lambda v: math.hypot(v[0] - x, v[1] - z), default=None)
        if near is not None and math.hypot(near[0] - x, near[1] - z) < 150.0:
            vx, vz = float(near[0]), float(near[1])
            sx, sz = _toward_shore(world, vx, vz)
            return vx, vz, -sx, -sz  # out over the caldera, away from the bank
        return x + ahead[0] * 8.0, z + ahead[1] * 8.0, ahead[0], ahead[1]
    if beat_id == "concert_light" and getattr(world, "slip", None) is not None:
        # Out past the landing's slip, where the concert's audience is looking (B13).
        slip = world.slip
        lx, lz = slip.world(-slip.water_ext - 10.0, 0.0)
        ox, oz = slip.world(-slip.water_ext - 11.0, 0.0)
        return float(lx), float(lz), float(ox - lx), float(oz - lz)
    if beat_id == "marker_glint" and centre and math.hypot(centre[0] - x, centre[1] - z) < 60.0:
        return centre[0], centre[1], ahead[0], ahead[1]
    return x + ahead[0] * 14.0, z + ahead[1] * 14.0, ahead[0], ahead[1]


def play(state, beat_id: str, step: dict) -> bool:
    """Start `beat_id` by the boat. False when it doesn't play: an unknown beat, no lake loaded,
    or `crumb_drift` with effects off."""
    world = getattr(state, "_world", None)
    if beat_id not in OBSERVE_BEATS + GATHERING_BEATS or world is None:
        return False
    if beat_id == "crumb_drift" and _reduced(state):
        return False
    x, z, dx, dz = _origin(state, world, beat_id, step)
    state.beat = {"id": beat_id, "lake_id": world.id, "start": float(state.anim),
                  "x": x, "z": z, "dx": dx, "dz": dz}
    return True


def playing(state) -> str | None:
    """The beat on screen now, or None."""
    beat = getattr(state, "beat", None)
    if not isinstance(beat, dict) or not 0.0 <= state.anim - beat.get("start", -1e9) <= DURATION:
        return None
    return beat.get("id")


def _mote(out, x, y, z, r, color):
    from .ambient import _quad
    _quad(out, [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)], color)
    _quad(out, [(x, y - r, z - r), (x, y - r, z + r), (x, y + r, z + r), (x, y + r, z - r)], color)


def _herons(out, beat, p, t, world):
    """Two herons lift off low and fly north over the reeds, one a little behind the other."""
    from .ambient import _bird
    for i, (side, lag) in enumerate(((0.0, 0.0), (3.0, 0.09))):
        q = max(0.0, p - lag)
        x = beat["x"] + side
        z = beat["z"] + q * DURATION * 5.0
        y = max(0.8 + min(q * DURATION * 0.9, 5.0), float(world.sample_height(x, z)) + 1.0)
        _bird(out, x, y, z, 0.0, "heron", t, 1.3 * i)


def _crumbs(out, beat, p, t, world):
    """Twelve crumbs on the water drift slowly toward the reeds."""
    from .ambient import _quad
    for i in range(12):
        angle = i * 2.399
        spread = 0.4 + (i % 4) * 0.35
        along = p * 5.0 + math.sin(t * 0.7 + i) * 0.15
        x = beat["x"] + math.cos(angle) * spread + beat["dx"] * along
        z = beat["z"] + math.sin(angle) * spread + beat["dz"] * along
        r = 0.08
        _quad(out, [(x - r, 0.025, z - r), (x + r, 0.025, z - r), (x + r, 0.025, z + r), (x - r, 0.025, z + r)],
              (0.86, 0.74, 0.50))


def _lane(out, beat, p, t, world):
    """Fireflies come in along one line over the open water, nearest first."""
    for i in range(14):
        along = (i - 6.5) * 1.8
        if p < 0.15 + 0.03 * abs(i - 6.5):
            continue  # they gather from the middle of the lane outward
        x = beat["x"] + beat["dx"] * along + math.sin(t * 0.8 + i) * 0.25
        z = beat["z"] + beat["dz"] * along + math.cos(t * 0.7 + i) * 0.25
        y = 0.9 + 0.25 * math.sin(t * 1.3 + i)
        pulse = 0.5 + 0.5 * math.sin(t * 1.8 + i * 0.6)
        _mote(out, x, y, z, 0.03 + 0.025 * pulse, (0.98, 0.72 + 0.12 * pulse, 0.14))


def _steam(out, beat, p, t, world):
    """Steam leaves the spring and drifts out low over the caldera."""
    from .ambient import _quad
    for i in range(6):
        age = (p * 1.6 - i * 0.12)
        if not 0.0 <= age <= 1.0:
            continue
        x = beat["x"] + beat["dx"] * age * 16.0 + math.sin(i * 1.7) * 1.2
        z = beat["z"] + beat["dz"] * age * 16.0 + math.cos(i * 1.7) * 1.2
        y, r = 0.6 + age * 1.8, 0.6 + age * 1.6
        shade = 0.78 + age * 0.1
        color = (shade, shade + 0.02, shade + 0.05)
        _quad(out, [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)], color)
        _quad(out, [(x, y - r, z - r), (x, y - r, z + r), (x, y + r, z + r), (x, y + r, z - r)], color)


def _glint(out, beat, p, t, world):
    """The marker's ring catches a star: one bright point that flares and lets go."""
    from .ambient import _quad
    flare = max(0.0, 1.0 - abs(p - 0.5) / 0.18)
    if flare <= 0.0:
        return
    x, y, z = beat["x"], 1.9, beat["z"]
    _mote(out, x, y, z, 0.05 + 0.07 * flare, (1.0, 0.97, 0.86))
    spike, w = 0.15 + 0.6 * flare, 0.012
    color = (0.95, 0.93, 0.85)
    _quad(out, [(x - spike, y - w, z), (x + spike, y - w, z), (x + spike, y + w, z), (x - spike, y + w, z)], color)
    _quad(out, [(x - w, y - spike, z), (x + w, y - spike, z), (x + w, y + spike, z), (x - w, y + spike, z)], color)
    _quad(out, [(x, y - w, z - spike), (x, y - w, z + spike), (x, y + w, z + spike), (x, y + w, z - spike)], color)


def _wobble(out, beat, p, t, world):
    """Rings run out across the calm reflection, as if something keeps bumping the water."""
    from .ambient import _quad
    for ring in range(3):
        age = p * 2.2 - ring * 0.45
        if not 0.0 <= age <= 1.0:
            continue
        radius, w = 0.5 + age * 6.0, 0.06
        shade = 0.92 - age * 0.2
        for j in range(6):
            a, b = j * math.tau / 6, (j + 1) * math.tau / 6
            pts = [(beat["x"] + math.cos(th) * r, 0.03, beat["z"] + math.sin(th) * r)
                   for th, r in ((a, radius), (b, radius), (b, radius + w), (a, radius + w))]
            _quad(out, pts, (shade * 0.85, shade * 0.92, shade))


def _concert(out, beat, p, t, world):
    """In the concert's quiet part, a soft light under the water turns over once and fades: no
    fish, no creature, only light moving under the surface (B13; it sets up the Star-Whale)."""
    from .ambient import _quad
    glow = math.sin(math.pi * min(1.0, max(0.0, p)))
    if glow <= 0.02:
        return
    # One soft oval drifting along under the surface. Turning over, it narrows to a line and
    # widens again; it grows as it brightens and shrinks as it fades.
    turn = p * math.pi
    along = (p - 0.5) * 9.0
    cx = beat["x"] + beat["dx"] * along
    cz = beat["z"] + beat["dz"] * along
    long_r = 2.2 + 1.4 * glow
    short_r = long_r * (0.25 + 0.55 * abs(math.cos(turn)))
    color = (0.42 + 0.40 * glow, 0.62 + 0.33 * glow, 0.78 + 0.22 * glow)
    px, pz = -beat["dz"], beat["dx"]
    segments = 12
    for j in range(segments):
        a, b = j * math.tau / segments, (j + 1) * math.tau / segments
        pts = [(cx, 0.08, cz)]
        for th in (a, b):
            u, v = math.cos(th) * long_r, math.sin(th) * short_r
            pts.append((cx + beat["dx"] * u + px * v, 0.08, cz + beat["dz"] * u + pz * v))
        _quad(out, pts, color)


BUILDERS = {"heron_flight_north": _herons, "crumb_drift": _crumbs, "firefly_lane": _lane,
            "spring_steam": _steam, "marker_glint": _glint, "reflection_wobble": _wobble,
            "concert_light": _concert}
GLOWING = frozenset({"firefly_lane", "marker_glint", "concert_light"})


def faces(state, world) -> list:
    """The beat's faces this frame, for ambient.faces; none once it is over or off this lake."""
    beat = getattr(state, "beat", None)
    if playing(state) is None or beat.get("lake_id") != world.id or beat.get("id") not in BUILDERS:
        return []
    reduced = _reduced(state)
    p = 0.5 if reduced else (state.anim - beat["start"]) / DURATION
    t = 0.0 if reduced else float(state.anim)
    out = []
    BUILDERS[beat["id"]](out, beat, p, t, world)
    if beat["id"] in GLOWING:
        for face in out:
            face.emissive = 1.0
    return out[:MAX_BEAT_FACES]
