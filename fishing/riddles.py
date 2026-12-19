"""C3 riddle spots and Bot's hint ladder (B-MECHANICS C3, M13).

A `riddle` step names one to three hidden waypoints, found in order: the boat within DISCOVER_M
of the next one finds it. The spot is real but unmarked until then. A task of several riddles
(Patch's) tells each riddle in turn, the first as the task opens and the next as a spot is
found. A `deduction` step is Pounce's letter: the picker (ui.deduce.title) offers three cats,
and a wrong pick gets only that cat's clue line; nothing else changes.

Bot's hints come small to big, each when the player asks (the Journal's Ask Bot) or after
QUIET_S real seconds without progress on the tracked quest's riddle; the first time it comes
by itself, Bot offers (bark.hint.offer) as he gives it. The last hint marks the spot on the
chart, or circles the right name in the picker, so asking three times always solves it.
Each hint the player asks for counts in `v2.hints_used[task_id]`, which the Book reads for
"Solved without help" (ui.book.solved_alone); a hint that comes by itself doesn't count (Aven's
call on #261). No reward depends on it. The quiet clock is runtime only.
"""

from __future__ import annotations

import math

TYPES = ("riddle", "deduction")
DISCOVER_M = 30.0   # a hidden spot is found within this of the boat
QUIET_S = 360.0     # 6 real minutes without progress: Bot's next hint comes by itself


def open_tasks(state, content) -> list:
    """(quest_id, task, step, data) for each active riddle or deduction step, in quest order."""
    from .quests import current_step, current_task
    out = []
    for quest_id, definition in content.quests.items():
        if "kind" not in definition:
            continue
        progress = state.narrative.quests.get(quest_id)
        if progress is None or progress.status != "active":
            continue
        step, data = current_step(definition, progress)
        if step and step.get("type") in TYPES:
            out.append((quest_id, current_task(definition, progress) or {}, step, data))
    return out


def task_of(state, content, quest_id):
    """The open riddle or deduction of `quest_id`, or None."""
    return next((row for row in open_tasks(state, content) if row[0] == quest_id), None)


def spot(step: dict, data: dict) -> int:
    """The index of the spot being looked for: how many are found so far."""
    found = data.get("found")
    count = len(step.get("waypoint_ids") or ())
    return found if type(found) is int and 0 <= found <= count else 0


def _level(data: dict) -> int:
    level = data.get("hint")
    return level if type(level) is int and level >= 0 else 0


def ladder(task: dict, step: dict, data: dict) -> list:
    """The hints for the current spot, small to big, as (line id, bubbles); the last marks it.

    A one-spot riddle and a deduction use the task's hint1..hint3. Several spots use each
    spot's own hint1 (and hint2), then the task's shared hint3. A missing line still counts as
    a rung, said as nothing, so the mark always comes."""
    lines = task.get("lines") or {}
    tid = task.get("id", "")
    spots = lines.get("spots") if step.get("type") == "riddle" else None
    if isinstance(spots, list):
        k = spot(step, data)
        row = spots[k] if k < len(spots) and isinstance(spots[k], dict) else {}
        out = [(f"{tid}.r{k + 1}.{key}", row[key]) for key in ("hint1", "hint2") if row.get(key)]
    else:
        out = [(f"{tid}.{key}", lines[key]) for key in ("hint1", "hint2") if lines.get(key)]
    out.append((f"{tid}.hint3", lines.get("hint3")))
    return out


def hints_used(state, task_id: str) -> int:
    raw = state.v2.get("hints_used")
    used = raw.get(task_id) if isinstance(raw, dict) else None
    return used if type(used) is int and used >= 0 else 0


def _count(state, task_id: str) -> None:
    raw = state.v2.get("hints_used")
    if not isinstance(raw, dict):
        raw = state.v2["hints_used"] = {}
    raw[task_id] = hints_used(state, task_id) + 1


def _speaker(content, task: dict, step: dict, quest_id: str) -> str:
    definition = content.quests.get(quest_id) or {}
    who = task.get("npc_id") or definition.get("giver_id") or ""
    return content.name(who) if who else ""


def _say(state, value, speaker: str = "") -> None:
    """Toast a line's bubbles now: Bot's as written, anyone else's after their name."""
    from . import facts
    from .botidentity import format_text
    for text in facts.resolve(state, value) if value else ():
        shown = text if text.startswith("Bot:") or not speaker else f"{speaker}: {text}"
        state.toast(format_text(shown, state))


def hint(state, content, quest_id: str, asked: bool = True) -> bool:
    """Bot's next hint on the quest's riddle or deduction. True if a new one was given. Only an
    `asked` one counts in hints_used; once all are given, asking again repeats the last and
    counts nothing."""
    row = task_of(state, content, quest_id)
    if row is None:
        return False
    _qid, task, step, data = row
    rungs = ladder(task, step, data)
    level = _level(data)
    if level >= len(rungs):
        _say(state, rungs[-1][1])
        return False
    data["hint"] = level + 1
    if asked:
        _count(state, task.get("id", quest_id))
    _say(state, rungs[level][1])
    if level + 1 == len(rungs):
        # The last rung: the spot goes on the chart, or the right name is circled.
        if step["type"] == "riddle":
            data["marked"] = spot(step, data)
        else:
            data["circled"] = True
    state.riddle_quiet = None
    return True


def marked_spot(step: dict, data: dict) -> str | None:
    """The hidden waypoint Bot has marked on the chart (hint 3), while it's still to find."""
    k = spot(step, data)
    refs = step.get("waypoint_ids") or ()
    return refs[k] if data.get("marked") == k and k < len(refs) else None


def circled(step: dict, data: dict) -> str | None:
    """The name Bot circled in the picker (hint 3), or None."""
    return step.get("answer") if data.get("circled") is True else None


def _tell(state, content, quest_id: str, task: dict, step: dict, data: dict) -> None:
    """A task of several riddles tells the current one once, in its cat's words."""
    spots = (task.get("lines") or {}).get("spots")
    k = spot(step, data)
    told = data.get("told")
    told = told if type(told) is int else 0
    if not isinstance(spots, list) or k >= len(spots) or told > k:
        return
    data["told"] = k + 1
    row = spots[k] if isinstance(spots[k], dict) else {}
    _say(state, row.get("riddle"), _speaker(content, task, step, quest_id))


def tick(state, world, content, dt: float) -> None:
    """Tell riddles, find spots near the boat, and run the quiet clock (each frame in play)."""
    from .lakes import place
    for quest_id, task, step, data in open_tasks(state, content):
        if step["type"] != "riddle":
            continue
        _tell(state, content, quest_id, task, step, data)
        k = spot(step, data)
        refs = step["waypoint_ids"]
        if k >= len(refs) or refs[k].partition(":")[0] != world.id:
            continue
        found = place(refs[k])
        if found is None:
            continue
        row = found[1]
        if math.hypot(state.x - float(row["x"]), state.z - float(row["z"])) <= DISCOVER_M:
            state.emit_quest_event({"type": "riddle.found", "lake_id": world.id, "waypoint_id": refs[k],
                                    "quest_id": quest_id, "game_minute": state.game_minutes})
    _quiet(state, world, content, dt)


def _quiet(state, world, content, dt: float) -> None:
    """After QUIET_S real seconds with no find and no hint on the tracked quest's riddle (on
    this lake) or deduction, Bot's next hint comes; the first time, he offers as he gives it."""
    from .barks import say
    from .questmarks import tracked_quest_id
    quest_id = tracked_quest_id(state, content)
    row = task_of(state, content, quest_id) if quest_id else None
    if row is not None and row[2]["type"] == "riddle":
        refs = row[2]["waypoint_ids"]
        k = spot(row[2], row[3])
        if k >= len(refs) or refs[k].partition(":")[0] != world.id:
            row = None
    if row is None or _level(row[3]) >= len(ladder(row[1], row[2], row[3])):
        state.riddle_quiet = None
        return
    _qid, task, step, data = row
    key = (quest_id, task.get("id"), spot(step, data), _level(data))
    quiet = state.riddle_quiet if isinstance(state.riddle_quiet, dict) else None
    if quiet is None or quiet.get("key") != key:
        quiet = state.riddle_quiet = {"key": key, "s": 0.0}
    quiet["s"] += max(0.0, float(dt))
    if quiet["s"] < QUIET_S:
        return
    if data.get("offered") is not True:
        data["offered"] = True
        say(state, "bark.hint.offer", direct=True)
    hint(state, content, quest_id, asked=False)


def found(state, content, quest_id: str, step: dict, data: dict, event: dict) -> bool:
    """A `riddle.found` for the spot being looked for: on to the next riddle, or done."""
    from .barks import say
    from .quests import _bot_bubble, current_task
    refs = step["waypoint_ids"]
    k = spot(step, data)
    if k >= len(refs) or event.get("waypoint_id") != refs[k]:
        return False
    data["found"] = k + 1
    data["hint"] = 0
    data.pop("marked", None)
    state.riddle_quiet = None
    task = current_task(content.quests.get(quest_id) or {}, state.narrative.quests.get(quest_id)) or {}
    lines = task.get("lines") or {}
    last = k + 1 == len(refs)
    done = lines.get("done")
    first_done = done[0] if isinstance(done, list) and done else done
    if last and lines.get("found"):
        _say(state, lines["found"], _speaker(content, task, step, quest_id))
    elif not (last and _bot_bubble(first_done)):
        # A spot with no line of its own; Bot's own done line says it for the last one.
        say(state, "bark.hint.found", direct=True)
    if not last:
        _tell(state, content, quest_id, task, step, data)
    return last


def picked(state, content, quest_id: str, step: dict, event: dict) -> bool:
    """A `deduction.pick`: the answer solves it; a wrong pick says its clue and changes nothing."""
    from .quests import current_task
    who = event.get("npc_id")
    if who not in step.get("npc_ids", ()):
        return False
    if who == step.get("answer"):
        return True
    task = current_task(content.quests.get(quest_id) or {}, state.narrative.quests.get(quest_id)) or {}
    wrong = (task.get("lines") or {}).get("wrong")
    if isinstance(wrong, dict):
        _say(state, wrong.get(who), _speaker(content, task, step, quest_id))
    return False


def wrong_text(state, content, quest_id: str, npc_id: str) -> str:
    """The clue line a wrong pick gets, as the picker shows it (Bot's words), or ""."""
    from . import facts
    from .botidentity import format_text
    row = task_of(state, content, quest_id)
    if row is None or npc_id == row[2].get("answer"):
        return ""
    wrong = (row[1].get("lines") or {}).get("wrong")
    value = wrong.get(npc_id) if isinstance(wrong, dict) else None
    texts = facts.resolve(state, value) if value else []
    return format_text(" ".join(texts), state) if texts else ""


def pick(state, content, quest_id: str, npc_id: str) -> bool:
    """The picker's choice: True if it solved the deduction."""
    state.emit_quest_event({"type": "deduction.pick", "quest_id": quest_id, "npc_id": npc_id,
                            "game_minute": state.game_minutes})
    return task_of(state, content, quest_id) is None


def solved_alone(state, content, quest_id: str) -> bool:
    """True when the quest has a finished riddle or deduction and no hint was used on any."""
    from .quests import task_done
    definition = content.quests.get(quest_id) or {}
    puzzles = [task for task in definition.get("tasks", ())
               if (task.get("objective") or {}).get("type") in TYPES]
    return bool(puzzles) and all(task_done(state, content, task["id"]) and hints_used(state, task["id"]) == 0
                                 for task in puzzles)


def journal_note(state, content, quest_id: str) -> str | None:
    """The Journal's Bot line for an open riddle: the last hint given, else the riddle itself."""
    from . import facts
    from .botidentity import format_text
    row = task_of(state, content, quest_id)
    if row is None:
        return None
    _qid, task, step, data = row
    rungs = ladder(task, step, data)
    level = min(_level(data), len(rungs))
    if level:
        value = rungs[level - 1][1]
    else:
        spots = (task.get("lines") or {}).get("spots")
        k = spot(step, data)
        value = spots[k].get("riddle") if (isinstance(spots, list) and k < len(spots)
                                           and isinstance(spots[k], dict)) else None
        if value:
            texts = facts.resolve(state, value)
            who = _speaker(content, task, step, quest_id)
            return format_text(f"{who}: {texts[0]}", state) if texts else None
    texts = facts.resolve(state, value) if value else []
    return format_text(texts[-1], state) if texts else None
