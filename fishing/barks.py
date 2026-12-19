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


def task_done(state, task: dict) -> None:
    """A finished task with no done line of its own: its step type's bark, if it has one."""
    bark = DONE_BARKS.get((task.get("objective") or {}).get("type"))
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
