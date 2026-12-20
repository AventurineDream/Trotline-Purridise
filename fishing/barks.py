"""Bot's generic barks for the expansion's mechanics (docs/v1/expansion C0 §1).

Word for word from the script. A bark is a fallback: a task's own line, when it has one, says it
instead. Bot speaks at most once per 20 real seconds except in direct response (05 §5), and the
same bark waits longer still before it repeats, so a condition that holds frame after frame
(going too fast, lines still out) never nags. Nothing here is saved: the clock is the state's
animation clock, in real seconds.
"""
from __future__ import annotations

BARKS = {
    "bark.retrieve.done": "Bot: Got it. It is wet. Most things out here are.",
    "bark.place.done": "Bot: There. It looks like it has always been there.",
    "bark.place.window": "Bot: This one wants the dark. We can come back after sunset.",
    "bark.show.none": "Bot: We have nothing to show yet. The livewell is very empty and very clean.",
    "bark.release.done": "Bot: Back it goes. Swim well.",
    "bark.lines_out.remaining": "Bot: There are still lines in the water. I can hear them tugging.",
    "bark.slow.over": "Bot: A little slower, please. We are being slow on purpose today.",
    "bark.observe.start": "Bot: I will be quiet now. Mostly.",
    "bark.observe.drift": "Bot: We drifted out a little. That is all right. The watching keeps.",
    "bark.cook_bait.done": "Bot: Bait is ready. It smells like a plan.",
    "bark.soak.short": "Bot: That line was not in long enough for this one. The patient fish are still thinking.",
    "bark.gathering.early": "Bot: We are early. Everyone will come at the right time. We can wait here, or come back.",
    # C2 moving neighbors and C3 riddles (M12, M13).
    # C0 §1's bark.follow.behind and bark.lead.behind are not said: a waiting cat's own line
    # is the only one (Aven's call on #261).
    "bark.follow.restart": "Bot: We lost our friend earlier, so they went back to start again. That is all right.",
    "bark.race.start": "Bot: Ready? I am. I was built ready.",
    "bark.hint.offer": "Bot: Would you like a hint? I have small ones and bigger ones.",
    "bark.hint.found": "Bot: There is something here. I think this is the place.",
    # C1 Field Sketches (M14).
    "bark.sketch.ready": "Bot: I could draw that. If you like.",
    "bark.sketch.done": "Bot: Drawn. It is in the back of the book now, with the other notes.",
    "bark.sketch.sound": "Bot: Drawn. You cannot draw a sound, so I drew whoever was making it.",
    "bark.sketch.finish": "Bot: Shall I finish the drawing? I left a gap where the good part goes.",
}

# C0 §2: generic fills a neighbor says when their task has no line of its own.
FILLS = {
    "fill.wait": "I'll wait here! Take your time.",  # a moving cat waiting (C2)
}

QUIET_S = 20.0  # 05 §5: Bot's notes at most once per 20 real seconds
REPEAT_S = 90.0  # the same bark, unprompted, waits this long before it comes again

# A finished task's step type -> the bark said when the task has no done line of its own.
DONE_BARKS = {"retrieve": "bark.retrieve.done", "place": "bark.place.done",
              "release_fish": "bark.release.done", "cook_bait": "bark.cook_bait.done"}


def _clock(state) -> dict:
    last = getattr(state, "bark_last", None)
    if not isinstance(last, dict):
        last = {}
        state.bark_last = last
    return last


def say(state, bark_id: str, *, direct: bool = False) -> bool:
    """Toast the bark unless Bot spoke too recently. `direct` answers the player's own act (the
    hail key, a choice), so the 20-second rule doesn't hold it back. True if it was said."""
    from .botidentity import format_text
    text = BARKS.get(bark_id)
    if text is None:
        return False
    last = _clock(state)
    now = float(state.anim)
    if not direct and (now - last.get("", -1e9) < QUIET_S or now - last.get(bark_id, -1e9) < REPEAT_S):
        return False
    last[""] = last[bark_id] = now
    state.toast(format_text(text, state))
    return True


def say_line(state, line_id: str, speaker: str, value) -> bool:
    """A cat's own task line in place of a bark (C0 §0.5): each bubble as "<speaker>: <text>".
    The 20-second rule is Bot's own, but the same line still waits REPEAT_S before it comes
    again, so a condition that holds frame after frame never nags. True if it was said."""
    from . import facts
    from .botidentity import format_text
    last = _clock(state)
    now = float(state.anim)
    if now - last.get(line_id, -1e9) < REPEAT_S:
        return False
    texts = facts.resolve(state, value) if value else []
    if not texts:
        return False
    last[line_id] = now
    for text in texts:
        state.toast(format_text(f"{speaker}: {text}", state))
    return True


def task_done(state, task: dict) -> None:
    """A finished task with no done line of its own: its step type's bark, if it has one."""
    objective = task.get("objective") or {}
    bark = DONE_BARKS.get(objective.get("type"))
    if objective.get("type") == "sketch":  # C1: a sight, or a sound drawn as whoever made it
        from .sketches import SOUNDS
        bark = "bark.sketch.sound" if objective.get("subject_id") in SOUNDS else "bark.sketch.done"
    if bark is not None and not (task.get("lines") or {}).get("done"):
        say(state, bark, direct=True)


def gathering_early(state, world, content) -> bool:
    """At a gathering's landing on its lake, up to six hours before its window opens: once a day."""
    from .data import hour_of_day
    from .kitchen import at_landing
    from .quests import gathering_steps
    if not at_landing(state, world):
        return False
    now = hour_of_day(state.game_minutes) * 60.0
    for _quest_id, step in gathering_steps(state, content, world.id):
        start = step["window"][0]
        ahead = (start - now) % 1440
        if 0 < ahead <= 360:
            day = int(state.game_minutes // 1440)
            told = _clock(state).get("gathering.early.day")
            if told != day and say(state, "bark.gathering.early"):
                _clock(state)["gathering.early.day"] = day
                return True
    return False
