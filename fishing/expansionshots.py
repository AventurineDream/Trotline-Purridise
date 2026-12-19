"""The expansion's visuals. PR 2: quest props standing and placed, the scripted beats, Lyra's
concert light and the tortoise by the throttle. PR 3: a neighbor out on a path with the ribbon
(follow and lead) and the keep-up arrow; a riddle spot marked on the chart, the Journal's Ask Bot
and the deduction picker with the right name circled.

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
        # The camera lets screen-edge pins draw (the keep-up arrow, objective markers).
        loaded["ui"].draw(big, state, panel or UIState(mode="play", has_save=True),
                          loaded["renderer"].camera_for(state))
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
    _pr3(world_for, capture, fresh, loaded)
    loaded["renderer"].close()
    print(f"wrote {len(written)} shots to {out}")
    return written


def _pr3(world_for, capture, fresh, loaded):
    """C2 and C3 (M12, M13). The quest rows are authored here, as the tests' are, against the
    real roster and places: the shipped content gains these quests in PR 5."""
    from . import moving, riddles
    from .npcs import NPC, cast
    from .quests import accept_quest
    from .test_tasks import main, task_content

    def out_on(state, world, path_id, mode, npc_id, along):
        m = state.moving = moving._fresh("shots", {"path_id": path_id, "mode": mode}, npc_id, world.id)
        m["running"] = True
        moving._step_along(m, along)
        state.npcs = (NPC(npc_id, cast().names[npc_id], None, moving.anchor(state, world)[1], False, True),)
        return m

    # Follow: the Skipper a little behind Marigold, the ribbon trailing her along the path.
    world = world_for("briar")
    state = fresh(world, DAY)
    m = out_on(state, world, "briar:marigold_swim", "follow", "marigold", 40.0)
    state.x, state.z = moving._behind(m, 16.0)[0]
    state.yaw, state.look = math.atan2(m["x"] - state.x, m["z"] - state.z), -0.14
    capture("moving-follow-marigold", state, world)
    # Turned away from her: the keep-up arrow at the screen edge.
    state.yaw += math.pi * 0.8
    capture("moving-keep-up", state, world)
    # Lead: Professor Astra-9 in a borrowed dory behind the boat; looking back at her, the ribbon
    # runs from her to the boat.
    world = world_for("nebula")
    state = fresh(world, NIGHT)
    m = out_on(state, world, "nebula:astra_home", "lead", "astra_9", 60.0)
    state.x, state.z = m["x"] + math.sin(m["yaw"]) * 18.0, m["z"] + math.cos(m["yaw"]) * 18.0
    state.yaw, state.look = math.atan2(m["x"] - state.x, m["z"] - state.z), -0.14
    capture("moving-lead-astra_9", state, world)
    state.moving = None
    state.npcs = ()

    # C3: Quill's verse after three hints: the spot is on the chart. Then the Journal's Story page.
    world = world_for("cedar")
    riddle = {"objective": {"type": "riddle", "waypoint_ids": ["cedar:quill_glint"]}, "npc_id": "quill",
              "journal": "Solve Quill's verse to find where something blue was seen.",
              "lines": {"hint1": "Bot: I think Quill means a place where the water is loud.",
                        "hint2": "Bot: Loud water and stones. I think it is near Dam riprap. We can look from "
                                 "the safe side.",
                        "hint3": "Bot: I have marked the spot on the chart. I hope Quill does not mind."}}
    content = task_content([main("mq_cedar_3", "dr_alder", [riddle], lake="cedar")])
    loaded["ui"].narrative_content = content
    state = fresh(world, DAY)
    accept_quest(state, content, "mq_cedar_3")
    for _ in range(3):
        riddles.hint(state, content, "mq_cedar_3")
    state.toasts.clear()
    capture("riddle-chart-marked", state, world, UIState(mode="map", has_save=True))
    from .ui import journal_quest_ids
    panel = UIState(mode="journal", has_save=True, journal_page=3)
    panel.journal_quest_i = journal_quest_ids(state, content).index("mq_cedar_3")
    capture("riddle-journal-ask-bot", state, world, panel)
    # Pounce's letter: the picker with Andi circled, and Belle's clue after a wrong pick.
    letter = {"objective": {"type": "deduction", "npc_ids": ["andi", "belle_pecan", "pip_pebble"], "answer": "andi"},
              "npc_id": None,
              "journal": "Work out who the smudged letter is for: a frog stamp, a pecan smell, and very careful "
                         "handwriting.",
              "lines": {"hint1": "Bot: The stamp has a frog on it. People pick a stamp for whoever opens the letter.",
                        "hint2": "Bot: Someone who has never met a frog would love a frog stamp most of all.",
                        "hint3": "Bot: I have circled one name. I think it is the right one. I am fairly sure.",
                        "wrong": {"belle_pecan": "Bot: It smells of her pecans, but it isn't her writing. I think "
                                                 "it was written near her stand, not by her.",
                                  "pip_pebble": "Bot: The handwriting looks like theirs. I think they wrote it. "
                                                "Nobody sends themselves a frog, though."}}}
    content = task_content([main("sq_pounce", "pounce", [letter], kind="side", lake="cedar")])
    loaded["ui"].narrative_content = content
    state = fresh(world, DAY)
    accept_quest(state, content, "sq_pounce")
    for _ in range(3):
        riddles.hint(state, content, "sq_pounce")
    panel = UIState(mode="deduce", has_save=True, journal_page=3, deduce_quest="sq_pounce", deduce_i=1)
    panel.journal_quest_i = journal_quest_ids(state, content).index("sq_pounce")
    panel.deduce_note = riddles.wrong_text(state, content, "sq_pounce", "belle_pecan")
    capture("deduce-picker", state, world, panel)
