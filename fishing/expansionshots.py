"""The expansion's PR 2 visuals: quest props standing and placed, the scripted beats, Lyra's
concert light and the tortoise by the throttle.

python -m fishing --shots shots/expansion --expansion [--software]
"""

from __future__ import annotations

import math
from pathlib import Path

from .imageops import resize_rgb
from .platform import Text
from .pngsave import write_png
from .render import Renderer
from .sim import State
from .ui import UI, UIState
from .world import World

DAY, DUSK, NIGHT = 300, 780, 900  # 11:00, 19:00 and 21:00
# (beat, lake, the place it is watched from, clock minute)
BEATS = (("heron_flight_north", "briar", "briar:reed_edge_1", DAY),
         ("crumb_drift", "briar", "briar:reed_seep", DAY),
         ("firefly_lane", "briar", "briar:reed_edge_2", NIGHT),
         ("spring_steam", "crater", "crater:bath_lantern_1", DAY),
         ("marker_glint", "crater", "crater:survey_marker", NIGHT),
         ("reflection_wobble", "nebula", "nebula:three_stars", NIGHT),
         ("concert_light", "nebula", None, DUSK))


def _ref_xz(ref):
    from .lakes import place
    found = place(ref)
    if found is None or "x" not in found[1]:
        return None
    return float(found[1]["x"]), float(found[1]["z"])


def _face(state, world, x, z, back=14.0, height_look=-0.12):
    """Put the boat `back` metres from (x, z) on open water, looking at it."""
    for k in range(16):
        angle = k * math.tau / 16
        bx, bz = x + math.sin(angle) * back, z + math.cos(angle) * back
        if world.navigable(bx, bz):
            state.x, state.z = bx, bz
            state.yaw = math.atan2(x - bx, z - bz)
            state.look = height_look
            return True
    return False


def shots(dest, *, software=False):
    from . import beats, placing
    from .questprops import PLACED, STANDING
    out = Path(dest)
    out.mkdir(parents=True, exist_ok=True)
    text = Text()
    written = []
    loaded = {}  # one lake and its renderer at a time

    def world_for(lake):
        if loaded.get("lake") != lake:
            if "renderer" in loaded:
                loaded["renderer"].close()
            world = World(lake)
            loaded.update(lake=lake, world=world, renderer=Renderer(world, 1280, 720, software=software),
                          ui=UI(text, world))
        return loaded["world"]

    def capture(name, state, world, panel=None):
        low = loaded["renderer"].render(state)
        big = resize_rgb(low, 1280, 720)
        loaded["ui"].draw(big, state, panel or UIState(mode="play", has_save=True))
        write_png(out / f"{name}.png", big)
        written.append(name)

    def fresh(world, minute):
        state = State.new(world, seed=723)
        state.v2["story"]["chapter"] = 5
        state.toasts.clear()
        state.game_minutes = minute
        state.light = minute >= DUSK
        state.speed, state.anchored = 0.0, True
        return state

    # Standing props: what a lake shows before anything is set or taken away.
    order = ("briar", "cedar", "flathead", "crater", "nebula")
    for ref in sorted(STANDING, key=lambda r: order.index(r.partition(":")[0])):
        lake = ref.partition(":")[0]
        world = world_for(lake)
        state = fresh(world, DAY)
        spot = _ref_xz(ref)
        if spot and _face(state, world, *spot):
            capture(f"standing-{ref.replace(':', '-')}", state, world)
    # Every placed item, at Briar's marks, by day and with the lamps lit at night.
    world = world_for("briar")
    from .lakes import waypoints
    marks = [f"briar:{row['id']}" for row in waypoints("briar")]
    for minute, when in ((DAY, "day"), (NIGHT, "night")):
        for ref, item_id in zip(marks, PLACED):
            state = fresh(world, minute)
            for other, other_item in zip(marks, PLACED):
                placing.put(state, other, other_item)
            spot = _ref_xz(ref)
            if spot and _face(state, world, *spot, back=10.0):
                capture(f"placed-{item_id}-{when}", state, world)
    # Each beat halfway through, and the concert light off Cosmic Drift Station at dusk.
    for beat, lake, ref, minute in BEATS:
        world = world_for(lake)
        state = fresh(world, minute)
        spot = _ref_xz(ref) if ref else None
        if spot:
            _face(state, world, *spot, back=4.0)
        else:
            slip = world.slip
            state.x, state.z = (float(v) for v in slip.world(-slip.water_ext + 2.0, 0.0))
            lx, lz = slip.world(-slip.water_ext - 10.0, 0.0)
            state.yaw = math.atan2(float(lx) - state.x, float(lz) - state.z)
            state.look = -0.18
        step = {"waypoint_id": ref} if ref else {}
        state.anim = 100.0
        if beats.play(state, beat, step):
            state.anim += beats.DURATION / 2
            capture(f"beat-{beat}", state, world)
    # The tortoise by the throttle while a slow task counts (B9), on the last lake loaded.
    world = loaded["world"]
    state = fresh(world, DAY)
    state.anchored = False
    state.slow_cap = 0.5
    state.speed = 0.4 * max(state.max_speed(), 0.1)
    state.throttle_setting = state.throttle = 0.4
    capture("hud-tortoise", state, world)
    loaded["renderer"].close()
    print(f"wrote {len(written)} shots to {out}")
    return written
