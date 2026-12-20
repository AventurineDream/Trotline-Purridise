"""C1 Field Sketches and the Book's Field Notes (B-MECHANICS C1, M14).

Bot carries a sketchbook. When a subject is in view or in earshot, the HUD shows a pencil (and
Bot says so, once a day, when an open task wants that subject) and the Sketch key has Bot draw it, stroke by stroke, in DRAW_S seconds (`sketchart`). One press
starts the drawing and it finishes by itself; a second press stops it, so the key is never held
(hold-to-toggle). A pad reaches Sketch from the pause menu.

The truth rule: Bot sketches only what is there at that moment. Each subject has a check, and
the checks run CHECK_S apart (2 Hz), never every frame. A sight is in view (a heron flying near,
fireflies on the bank after dark, Briar's reed wall, the Crater survey marker, the stars on
Crater's water on a clear night, Crater's fog); a sound is in earshot when it was heard on this
lake in the last HEARD_S seconds (a loon, frogs, the wind in the larches, the drum under the
boat). The witness subjects are a scene's: the Whiskered Guardian while its sighting lasts, the
Star-Whale while it is risen (its scene's "Draw it" choice is the prompt there).

A drawing goes in `v2.sketches[subject] = {lake, game_day}` (and its variant: the survey marker
drawn in fog or mist is drawn differently) and sends `sketch.complete`, which a `sketch` step
takes when its own narrowing holds: its lake, zone, area or waypoint, windows and weather. A
sketch counts toward no species stage. A witness scene left without its sketch still leaves the
drawing on its page, with a gap where the good part goes (`sketchart.GAP`); Bot asks once, later,
to finish it, and the pencil stays up a while for the answer.

While a sketch task for a sound is open, the scheduler makes sure the sound comes: at the step's
place and in its windows, within SLACK_H game hours of the sound's own time, the call plays if
nothing was heard for WAIT_S real seconds or WAIT_GAME_MIN game minutes, so muted play and
captions alone can finish it too. The drum grunts on its own schedule in Cedar's Southern basin
at dusk (`soundscape.PLACE_CALLS`). Nothing here is saved but `v2.sketches`.
"""

from __future__ import annotations

import math

from .content import SKETCH_LAKES, SKETCH_SUBJECTS, SKETCH_WITNESS

SUBJECTS = SKETCH_SUBJECTS
WITNESS = SKETCH_WITNESS
SOUNDS = ("loon", "frog", "larch_wind", "drum_grunt")
CHECK_S = 0.5            # subject checks run at 2 Hz (B-MECHANICS §4, dooracle)
DRAW_S = 3.0             # Bot draws a subject in about three seconds
HOLD_S = 2.0             # the finished drawing stays up this long
HEARD_S = 30.0           # a sound heard this recently is still in earshot
ASK_AFTER_S = 90.0       # a skipped witness drawing: Bot asks this long after, once
FINISH_OPEN_S = 60.0     # and the pencil stays up this long for the answer
WAIT_S = 20.0            # an open sound task's call comes after this long without one, real time
WAIT_GAME_MIN = 20.0     # or this many game minutes, whichever is first
SLACK_H = 2.0            # within 2 game hours of the sound's own time
REED_VIEW_M = 500.0      # Briar's reed wall is seen across the open water
REED_BED_GROW = 2.0      # questprops: the reed bed reaches this far past the reed zone
MARKER_VIEW_M = 700.0    # the survey marker is seen from Caldera Rim Dock, in any weather
MARKER_REF = "crater:survey_marker"
REFLECTION_MIN = 0.5     # caldera.reflection_strength: the stars lie on the water
WHALE_MIN = 0.5          # the Star-Whale is risen
VISIBILITY_M = {"fog": 80.0, "mist": 200.0, "snow_mist": 200.0, "drizzle": 350.0}
# Each sound's own hours (audio.Audio._schedule's), widened by SLACK_H for an open task.
SOUND_HOURS = {
    "loon": ((5.3, 8.3), (17.5, 20.9)),
    "frog": ((20.6, 24.0), (0.0, 5.1)),
    "larch_wind": ((0.0, 24.0),),
    "drum_grunt": ((17.0, 20.5),),
}
assert set(SOUND_HOURS) == set(SOUNDS) and set(SOUNDS) <= set(SUBJECTS)


def _run(state) -> dict:
    """The sketchbook's runtime state on this lake; a new lake starts it afresh."""
    run = getattr(state, "sketch", None)
    if not isinstance(run, dict) or run.get("lake") != state.lake_id:
        heard = run.get("heard", {}) if isinstance(run, dict) else {}
        run = {"lake": state.lake_id, "check_in": 0.0, "checks": 0, "present": [], "offer": None,
               "offer_finish": False, "drawing": None, "ready": set(), "heard": heard, "wait": {},
               "place_at": {}, "finish": None, "gap_seen": {}}
        state.sketch = run
    return run


def sketches(state) -> dict:
    """`v2.sketches`, made a dict if a save had something else there."""
    book = state.v2.get("sketches")
    if not isinstance(book, dict):
        book = state.v2["sketches"] = {}
    return book


def page(state, lake_id: str) -> list:
    """(subject, record) for each drawing on a lake's Field Notes page, in subject order."""
    book = sketches(state)
    return [(subject, book[subject]) for subject in SUBJECTS
            if isinstance(book.get(subject), dict) and book[subject].get("lake") == lake_id]


def heard(state, kind: str) -> None:
    """A sound was heard here now: the mixer played it, or the game cued it."""
    if kind in SOUNDS:
        _run(state)["heard"][kind] = (state.lake_id, float(state.anim))


def _heard_recently(state, run, kind) -> bool:
    row = run["heard"].get(kind)
    return (isinstance(row, tuple) and row[0] == state.lake_id
            and 0.0 <= float(state.anim) - row[1] <= HEARD_S)


def _light(state):
    from .weather import lighting_at
    return lighting_at(state.game_minutes + state.minute_acc, state)


def context(state, world) -> dict:
    """The moment a sketch belongs to, as a step reads it: lake, zone, place, clock and weather."""
    from .calendar import weather_at
    return {"lake_id": world.id, "zone_id": f"{world.id}:{world.zone_at(state.x, state.z)}",
            "x": float(state.x), "z": float(state.z), "game_minute": float(state.game_minutes),
            "weather": weather_at(state)}


def step_holds(step: dict, ctx: dict) -> bool:
    """A `sketch` step's own narrowing holds at this moment (its subject aside)."""
    from . import lakes
    from .quests import _window_contains
    lake = ctx.get("lake_id")
    if lake not in SKETCH_LAKES.get(step.get("subject_id"), ()):
        return False
    if "lake_id" in step and lake != step["lake_id"]:
        return False
    if "zone_id" in step and ctx.get("zone_id") != step["zone_id"]:
        return False
    for key in ("area_id", "waypoint_id"):
        if key in step and not lakes.in_place(step[key], lake, ctx.get("x"), ctx.get("z")):
            return False
    if "windows" in step and not any(_window_contains(w, ctx.get("game_minute")) for w in step["windows"]):
        return False
    if "weather" in step:
        wanted = step["weather"] if isinstance(step["weather"], list) else [step["weather"]]
        if ctx.get("weather") not in wanted:
            return False
    return True


def _reed_wall(state, world, weather) -> bool:
    row = next((row for row in world.zones if row[0] == "reeds"), None)
    if row is None:
        return False
    gap = max(0.0, math.hypot(state.x - row[1], state.z - row[2]) - row[3] - REED_BED_GROW)
    return gap <= min(REED_VIEW_M, VISIBILITY_M.get(weather, math.inf))


def _survey_marker(state) -> bool:
    from .lakes import place
    found = place(MARKER_REF)
    return found is not None and math.hypot(state.x - found[1]["x"], state.z - found[1]["z"]) <= MARKER_VIEW_M


def present(state, world, run=None) -> list:
    """The subjects here at this moment, in subject order: the truth rule's one check."""
    from .calendar import weather_at
    run = _run(state) if run is None else run
    lake = world.id
    out = []
    light = None
    weather = weather_at(state)
    for subject in SUBJECTS:
        if lake not in SKETCH_LAKES[subject]:
            continue
        if subject in SOUNDS:
            here = _heard_recently(state, run, subject)
        elif subject == "heron":
            from .ambient import herons_near
            from .facts import HERON_RADIUS_M
            here = herons_near(state, world, HERON_RADIUS_M)
        elif subject == "fireflies":
            from .ambient import fireflies_near
            light = light or _light(state)
            here = fireflies_near(state, world, light)
        elif subject == "reed_wall":
            here = _reed_wall(state, world, weather)
        elif subject == "survey_marker":
            here = _survey_marker(state)
        elif subject == "sky_reflection":
            from .caldera import reflection_strength
            light = light or _light(state)
            here = reflection_strength(state, light) >= REFLECTION_MIN
        elif subject == "fog":
            here = weather in ("fog", "mist")
        elif subject == "whiskered_guardian":
            from .guardian import in_sight
            here = in_sight(state)
        else:  # the Star-Whale, risen
            here = float((getattr(state, "stage_light", None) or {}).get("whale", 0.0)) >= WHALE_MIN
        if here:
            out.append(subject)
    return out


def open_tasks(state, content) -> list:
    """(quest_id, task, step, data) for each active `sketch` step, in quest order."""
    from .quests import current_step, current_task
    out = []
    for quest_id, definition in content.quests.items():
        if "kind" not in definition:
            continue
        progress = state.narrative.quests.get(quest_id)
        if progress is None or progress.status != "active":
            continue
        step, data = current_step(definition, progress)
        if step and step.get("type") == "sketch":
            out.append((quest_id, current_task(definition, progress) or {}, step, data))
    return out


def variant_for(subject: str, weather) -> str | None:
    """The drawing's variant at this moment: the survey marker in fog or mist."""
    return "fog" if subject == "survey_marker" and weather in ("fog", "mist") else None


def record(state, subject: str, lake_id: str, *, ctx=None, variant=None, gap=False) -> None:
    """Put a drawing on its lake's Field Notes page and send `sketch.complete`."""
    from .calendar import day_number
    row = {"lake": lake_id, "game_day": day_number(state.game_minutes)}
    if variant:
        row["variant"] = variant
    if gap:
        row["gap"], row["asked"] = True, False
    sketches(state)[subject] = row
    event = {"type": "sketch.complete", "subject_id": subject, "lake_id": lake_id,
             "game_minute": float(state.game_minutes)}
    for key in ("zone_id", "x", "z", "game_minute", "weather"):  # the moment it was drawn from
        if key in (ctx or {}):
            event[key] = ctx[key]
    if variant:
        event["variant"] = variant
    state.emit_quest_event(event)


def scene_drawn(state, subject: str) -> None:
    """A witness scene's sketch prompt was taken ("Draw it"): the scene's staging draws it."""
    from .calendar import weather_at
    if subject in WITNESS:
        record(state, subject, state.lake_id, ctx={"weather": weather_at(state)})


def _witnessed_on(state, subject: str):
    """The lake of a witness subject's saved first-hand record (`legendary.record_witnessed`),
    or None if it has none."""
    page = (state.v2.get("legendaries") or {}).get(subject) if isinstance(state.v2, dict) else None
    records = page.get("records") if isinstance(page, dict) else None
    for row in records if isinstance(records, list) else ():
        if isinstance(row, dict) and row.get("witnessed"):
            lake = row.get("lake_id")
            return lake if lake in SKETCH_LAKES[subject] else SKETCH_LAKES[subject][0]
    return None


def offer(state):
    """The subject the pencil would draw now, or None."""
    run = getattr(state, "sketch", None)
    return run.get("offer") if isinstance(run, dict) and run.get("lake") == state.lake_id else None


def drawing(state):
    """The drawing on the page now, or None: {subject, variant, progress, sound, done}."""
    run = getattr(state, "sketch", None)
    if not isinstance(run, dict) or not isinstance(run.get("drawing"), dict):
        return None
    d = run["drawing"]
    start = d.get("start", 0.0)
    progress = start + (1.0 - start) * min(1.0, d["t"] / DRAW_S)
    return {"subject": d["subject"], "variant": d.get("variant"), "progress": progress,
            "sound": d["subject"] in SOUNDS, "done": d.get("done_at") is not None}


def press(state, world, content) -> bool:
    """The Sketch key: start drawing what the pencil offers, or stop the drawing under way."""
    run = _run(state)
    d = run.get("drawing")
    if isinstance(d, dict) and d.get("done_at") is None:
        run["drawing"] = None  # stopped: nothing is kept
        return True
    subject = run.get("offer")
    if subject is None:
        return False
    finishing = bool(run.get("offer_finish"))
    ctx = context(state, world)
    if finishing:
        row = sketches(state).get(subject) or {}
        lake, variant = row.get("lake", state.lake_id), row.get("variant")
    else:
        if subject not in present(state, world, run):  # the truth rule, at the moment of the press
            run["offer"] = None
            return False
        lake, variant = state.lake_id, variant_for(subject, ctx["weather"])
    from .sketchart import GAP
    run["drawing"] = {"subject": subject, "lake": lake, "variant": variant, "t": 0.0, "ctx": ctx,
                      "finish": finishing, "start": GAP if finishing else 0.0, "done_at": None}
    return True


def _claimed(state, content, subject, ctx) -> bool:
    return any(step["subject_id"] == subject and step_holds(step, ctx)
               for _qid, _task, step, _data in open_tasks(state, content))


def _finish(state, content, run) -> None:
    from .barks import say
    d = run["drawing"]
    d["t"], d["done_at"] = DRAW_S, float(state.anim)
    subject = d["subject"]
    if d["finish"]:
        row = sketches(state).get(subject)
        if isinstance(row, dict):
            row.pop("gap", None)
            row.pop("asked", None)
        run["finish"] = None
        say(state, "bark.sketch.done", direct=True)
        return
    claimed = _claimed(state, content, subject, d["ctx"])
    record(state, subject, d["lake"], ctx=d["ctx"], variant=d["variant"])
    if not claimed:  # a task's own done line (or its bark) speaks for a task's sketch
        say(state, "bark.sketch.sound" if subject in SOUNDS else "bark.sketch.done", direct=True)


def _near_hours(hour: float, spans) -> bool:
    return any((hour - (a - SLACK_H)) % 24.0 < (b - a) + 2 * SLACK_H for a, b in spans)


def _jitter(state, lo: float, span: float) -> float:
    """A spread for call spacing from the clock, so runs are repeatable."""
    return lo + (int(float(state.anim) * 7919.0) % 1000) / 1000.0 * span


def _due(state, world, content, run, ctx) -> list:
    """The calls the game plays itself now: place calls on their own schedule, and an open sound
    task's subject when it has been quiet too long near its time (see the module note)."""
    from .data import hour_of_day
    from .soundscape import PLACE_CALLS
    now = float(state.anim)
    hour = hour_of_day(state.game_minutes + state.minute_acc)
    zone = ctx["zone_id"].split(":", 1)[1]
    due = []
    for kind, (lake, place, (h0, h1)) in PLACE_CALLS.items():
        if world.id == lake and zone == place and h0 <= hour < h1:
            at = run["place_at"].get(kind)
            if at is None:
                run["place_at"][kind] = now + _jitter(state, 6.0, 10.0)
            elif now >= at:
                due.append(kind)
                run["place_at"][kind] = now + _jitter(state, 40.0, 40.0)
        else:
            run["place_at"].pop(kind, None)
    waiting = set()
    for _qid, _task, step, _data in open_tasks(state, content):
        subject = step["subject_id"]
        if subject not in SOUNDS or subject in waiting or not step_holds(step, ctx):
            continue
        if subject in PLACE_CALLS and (world.id, zone) != PLACE_CALLS[subject][:2]:
            continue
        if not _near_hours(hour, SOUND_HOURS[subject]):
            continue
        waiting.add(subject)
        since = run["wait"].get(subject)
        if _heard_recently(state, run, subject) or subject in due or since is None:
            run["wait"][subject] = (now, float(state.game_minutes))
        elif now - since[0] >= WAIT_S or state.game_minutes - since[1] >= WAIT_GAME_MIN:
            due.append(subject)
            run["wait"][subject] = (now, float(state.game_minutes))
    for subject in set(run["wait"]) - waiting:
        run["wait"].pop(subject)
    for kind in due:
        heard(state, kind)
    return due


def tick(state, world, content, dt: float, *, playing: bool) -> list:
    """Run the drawing on, and the subject checks at 2 Hz while the lake is in play. Returns the
    calls the game should play now (each already counts as heard)."""
    run = _run(state)
    d = run.get("drawing")
    if isinstance(d, dict):
        if d.get("done_at") is None and playing:
            d["t"] += max(0.0, float(dt))
            if d["t"] >= DRAW_S:
                _finish(state, content, run)
        elif d.get("done_at") is not None and float(state.anim) - d["done_at"] >= HOLD_S:
            run["drawing"] = None
    if not playing:
        return []
    run["check_in"] -= max(0.0, float(dt))
    if run["check_in"] > 1e-6:  # frame steps that add up to CHECK_S count as reaching it
        return []
    run["check_in"] = CHECK_S
    run["checks"] += 1
    return _check(state, world, content, run)


def _check(state, world, content, run) -> list:
    from .barks import say
    from .calendar import day_number
    now = float(state.anim)
    ctx = context(state, world)
    due = _due(state, world, content, run, ctx)
    before, here = run["present"], present(state, world, run)
    run["present"] = here
    book = sketches(state)
    d = run.get("drawing")
    drawing_now = d["subject"] if isinstance(d, dict) and d.get("done_at") is None else None
    for subject in WITNESS:
        # A witness scene that ended without its sketch: the drawing is on its page anyway. The
        # scene's saved record stands in for having watched it end, so a sighting cut short by
        # a quit (its runtime state gone, and never shown again) still leaves its drawing.
        if subject in here or subject == drawing_now or subject in book:
            continue
        if subject in before:
            record(state, subject, world.id, ctx=ctx, variant=None, gap=True)
        else:
            seen = _witnessed_on(state, subject)
            if seen is not None:
                record(state, subject, seen, ctx={"weather": ctx["weather"]}, variant=None, gap=True)
    tasks = open_tasks(state, content)
    for _qid, _task, step, _data in tasks:
        if step["subject_id"] in WITNESS and step["subject_id"] in book:
            # Already drawn (or drawn with a gap) when the scene came: the page is the sketch.
            state.emit_quest_event({"type": "sketch.complete", "subject_id": step["subject_id"],
                                    "lake_id": book[step["subject_id"]].get("lake"), "from_book": True,
                                    "game_minute": float(state.game_minutes)})
    choice = next((step["subject_id"] for _qid, _task, step, _data in tasks
                   if step["subject_id"] in here and step_holds(step, ctx)), None)
    finish = run.get("finish")
    finishing = False
    if finish is not None and now >= finish[1]:
        run["finish"] = finish = None
    if choice is None and finish is not None:
        choice, finishing = finish[0], True
    wanted = choice is not None and not finishing  # an open task wants this one
    if choice is None:
        choice = next((subject for subject in here if subject not in book), None)
    run["offer"], run["offer_finish"] = choice, finishing
    # Bot speaks up for a task's subject only; otherwise the pencil comes up without a word, so
    # a first day on the water stays within its Bot-lines budget (pacing, V1-44).
    if wanted and drawing_now is None:
        key = (choice, day_number(state.game_minutes))
        if key not in run["ready"] and say(state, "bark.sketch.ready"):  # once Bot is free to say it
            run["ready"].add(key)
    if choice is None and drawing_now is None:
        for subject, row in book.items():
            if isinstance(row, dict) and row.get("gap") and not row.get("asked"):
                seen = run["gap_seen"].setdefault(subject, now)
                if now - seen >= ASK_AFTER_S and say(state, "bark.sketch.finish"):
                    row["asked"] = True  # asked once, whatever the answer
                    run["finish"] = (subject, now + FINISH_OPEN_S)
                    run["offer"], run["offer_finish"] = subject, True
                break
    return due
