"""B2: the satchel, where story things ride along with a quest.

A quest item (`content_v2/quest_items.json`) is given by a cat (`talk_to` with `grants`), found by
Bot (`scout_report` with `grants`), paid by a task's reward (`quest_items`), or cooked at the stove
while a task wants it (an item `made_from` that dish, or the dish itself, carried as a gift). It is
handed over by a `talk_to` that `consumes` it, set at a mark (`place`), or given back at turn-in,
which clears the quest's items.

The satchel is a save list, `v2.satchel`, of `{"item_id", "quest_id", "count"}`. It has no weight,
never counts toward the livewell, and no sale, drop, spoil or catnap path touches it, so nothing in
it is ever lost. If a save has a task open but not the item it needs (a bug), the cat who gave it
gives it again on the next hail.
"""

from .uistrings import ui_text


def entries(state) -> list:
    """The satchel, cleaned of anything malformed, in the save's own list."""
    raw = state.v2.get("satchel")
    if not isinstance(raw, list):
        raw = state.v2["satchel"] = []
    kept = [entry for entry in raw
            if isinstance(entry, dict) and isinstance(entry.get("item_id"), str)
            and type(entry.get("count")) is int and entry["count"] > 0]
    if len(kept) != len(raw):
        raw[:] = kept
    return raw


def count(state, item_id: str, quest_id: str | None = None) -> int:
    return sum(entry["count"] for entry in entries(state)
               if entry["item_id"] == item_id and (quest_id is None or entry.get("quest_id") == quest_id))


def name(content, item_id: str) -> str:
    """A quest item's name (ui.item.<id>.name), or a carried dish's."""
    row = getattr(content, "quest_items", {}).get(item_id)
    if row is not None:
        return row["name"]
    from .data import DISHES
    dish = DISHES.get(item_id)
    return dish.name if dish is not None else item_id


def _toast(state, content, label: str, item_id: str) -> None:
    # The item's name sits beside the UI string, never inside it (C0 §4).
    state.toast(f"{ui_text(label)} · {name(content, item_id)}")


def add(state, content, quest_id, item_id: str, n: int = 1) -> None:
    """Put `n` of an item in the satchel for `quest_id`, with the "Added to the satchel" toast."""
    if type(n) is not int or n <= 0:
        return
    for entry in entries(state):
        if entry["item_id"] == item_id and entry.get("quest_id") == quest_id:
            entry["count"] += n
            break
    else:
        entries(state).append({"item_id": item_id, "quest_id": quest_id, "count": n})
    _toast(state, content, "ui.satchel.added", item_id)


def has(state, wanted: dict) -> bool:
    return all(count(state, item_id) >= n for item_id, n in wanted.items())


def take(state, content, wanted: dict, quest_id=None, *, quiet=False) -> bool:
    """Hand over every listed item, or nothing if any is short. This quest's own go first. A placed
    item (B4) goes `quiet`: the prop appearing at the mark says it."""
    if not has(state, wanted):
        return False
    for item_id, n in wanted.items():
        rows = sorted((e for e in entries(state) if e["item_id"] == item_id),
                      key=lambda e: e.get("quest_id") != quest_id)
        for entry in rows:
            used = min(n, entry["count"])
            entry["count"] -= used
            n -= used
            if not n:
                break
        if not quiet:
            _toast(state, content, "ui.satchel.given", item_id)
    entries(state)  # drop the emptied rows
    return True


def clear_quest(state, content, quest_id: str) -> None:
    """A finished quest's items go back to its cats ("Handed over"), once."""
    for entry in [e for e in entries(state) if e.get("quest_id") == quest_id]:
        _toast(state, content, "ui.satchel.given", entry["item_id"])
        entry["count"] = 0
    entries(state)


def quest_items(state, quest_id: str) -> list[tuple[str, int]]:
    """(item id, count) this quest holds: the Journal's Satchel strip."""
    out = {}
    for entry in entries(state):
        if entry.get("quest_id") == quest_id:
            out[entry["item_id"]] = out.get(entry["item_id"], 0) + entry["count"]
    return list(out.items())


def step_needs(state, step: dict, data: dict | None = None) -> dict:
    """What a step takes from the satchel: a delivery's `consumes`, or one item per mark still to place."""
    if not isinstance(step, dict):
        return {}
    if step.get("type") == "talk_to" and isinstance(step.get("consumes"), dict):
        return dict(step["consumes"])
    if step.get("type") == "place" and isinstance(step.get("item_id"), str):
        placed = (data or {}).get("placed")
        left = len(step.get("waypoint_ids", ())) - (len(placed) if isinstance(placed, list) else 0)
        # Each mark takes one.
        return {step["item_id"]: left} if left > 0 else {}
    return {}


def sources(definition: dict, before: int) -> dict:
    """item id -> who gives it in this quest's earlier tasks: a cat's `talk_to` grants it, else the
    quest's giver hands it back (Bot's finds, task rewards, cooked gifts)."""
    out = {}
    giver = definition.get("giver_id")
    for task in definition.get("tasks", ())[:before]:
        step = task.get("objective") or {}
        for key in ("grants",):
            for item_id in (step.get(key) or {}):
                out[item_id] = step.get("npc_id", giver) if step.get("type") == "talk_to" else giver
        for item_id in ((task.get("reward") or {}).get("quest_items") or {}):
            out.setdefault(item_id, giver)
    for item_id in ((definition.get("on_accept") or {}).get("quest_items") or {}):
        out.setdefault(item_id, giver)
    return out


def regrant(state, content, npc_id: str) -> None:
    """B2 soft-lock rule: a task that needs an item the satchel lacks gets it again from its giver's hail."""
    from .quests import current_step, current_task
    for quest_id, definition in content.quests.items():
        if "tasks" not in definition:
            continue
        progress = state.narrative.quests.get(quest_id)
        task = current_task(definition, progress)
        if task is None:
            continue
        step, data = current_step(definition, progress)
        made = {row.get("made_from"): iid for iid, row in getattr(content, "quest_items", {}).items()}
        given = sources(definition, progress.progress.get("step", 0))
        for item_id, n in step_needs(state, step, data).items():
            short = n - count(state, item_id)
            if short > 0 and given.get(item_id) == npc_id and item_id not in made.values():
                add(state, content, quest_id, item_id, short)


def cooked(state, content, dish_id: str) -> None:
    """A dish cooked while a current task wants it, or an item made from it, goes in the satchel too."""
    from .quests import current_step, current_task
    made = [iid for iid, row in getattr(content, "quest_items", {}).items() if row.get("made_from") == dish_id]
    for quest_id, definition in content.quests.items():
        if "tasks" not in definition:
            continue
        progress = state.narrative.quests.get(quest_id)
        if current_task(definition, progress) is None:
            continue
        step, data = current_step(definition, progress)
        wanted = step_needs(state, step, data)
        if step.get("type") == "attend_event" and step.get("bring") in (dish_id, "dish_any"):
            wanted = {dish_id: 1}
        for item_id in [dish_id] + made:
            if item_id in wanted and count(state, item_id) < wanted[item_id]:
                add(state, content, quest_id, item_id, 1)
                return
