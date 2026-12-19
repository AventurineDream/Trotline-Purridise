"""B4: setting a quest item at a mark, where it stays; and its reverse, a thing taken off the water.

A `place` step names an item and its marks. With the item in the satchel and the boat within 8 m of
a mark not yet set, the hail key (when no cat is in range) shows the item's prompt ("Hang the
birdhouse", `content.PLACE_PROMPTS`) and pressing it sends a `quest.place` event; the quest engine
takes the item from the satchel and records the mark. Outside the step's window the prompt says
"After dark" and the key does nothing, so the item waits.

`v2.placed` keeps the result for the rest of the game, by "<lake>:<waypoint>": the item set there
("your_lantern:rainbow_trout" when it takes the colour of a fish a cat saw, B1), or None where
something that stood there was taken away (a retrieve, B3: Bot brings up the blue jug;
Astra's survey rings are collected). `questprops.state_faces` draws both from it, so a placed thing
is still there after a reload or a trip. Nothing here collides or changes a rule.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from .lakes import place as find_place
from .uistrings import ui_text

# Metres from the mark's centre within which the prompt shows (B4).
PLACE_REACH = 8.0


def placed(state) -> dict:
    """The save's `v2.placed`, cleaned of anything malformed."""
    raw = state.v2.get("placed")
    if not isinstance(raw, dict):
        raw = state.v2["placed"] = {}
    for ref in [ref for ref, item in raw.items() if not isinstance(ref, str)
                or not (item is None or isinstance(item, str))]:
        del raw[ref]
    return raw


def put(state, ref: str, item_id: str) -> None:
    placed(state)[ref] = item_id


def take_away(state, ref: str) -> None:
    """Whatever stood at the mark is gone (a retrieve or a collect)."""
    placed(state)[ref] = None


def item_at(state, ref: str) -> str | None:
    """The item set at a mark (without the colour a shown fish gave it), or None."""
    value = placed(state).get(ref)
    return value.partition(":")[0] if isinstance(value, str) else None


def taken(state, ref: str) -> bool:
    found = placed(state)
    return ref in found and found[ref] is None


@dataclass(frozen=True)
class Spot:
    """A mark the boat is at where the satchel's item can be set now, or after dark."""

    quest_id: str
    ref: str
    item_id: str
    open: bool
    distance: float


def spot(state, world, content) -> Spot | None:
    """The nearest unset mark of a current `place` step within reach, with its item in the satchel."""
    from . import satchel
    from .quests import _window_contains, current_step, current_task
    best = None
    for quest_id, definition in content.quests.items():
        if "tasks" not in definition:
            continue
        progress = state.narrative.quests.get(quest_id)
        if progress is None or progress.status != "active" or current_task(definition, progress) is None:
            continue
        step, data = current_step(definition, progress)
        if not isinstance(step, dict) or step.get("type") != "place":
            continue
        item_id = step["item_id"]
        if satchel.count(state, item_id) < 1:
            continue
        done = data.get("placed") if isinstance(data, dict) else None
        windows = step.get("windows")
        is_open = not windows or any(_window_contains(w, state.game_minutes) for w in windows)
        for ref in step["waypoint_ids"]:
            if ref.partition(":")[0] != world.id or (isinstance(done, list) and ref in done):
                continue
            found = find_place(ref)
            if found is None:
                continue
            row = found[1]
            distance = math.hypot(state.x - float(row["x"]), state.z - float(row["z"]))
            if distance <= PLACE_REACH and (best is None or distance < best.distance):
                best = Spot(quest_id, ref, item_id, is_open, distance)
    return best


def prompt(found: Spot | None) -> str:
    """The HUD prompt for a spot: "{key}  Hang the birdhouse", or "Hang the lantern · After dark"."""
    if found is None:
        return ""
    from .content import PLACE_PROMPTS
    label = ui_text(PLACE_PROMPTS[found.item_id])
    if not found.open:
        return f"{label} · {ui_text('ui.place.after_dark')}"
    return "{key}  " + label


def act(state, world, content) -> bool:
    """The hail key at a mark: set the item if its window is open. True if the key was used here."""
    found = spot(state, world, content)
    if found is None:
        return False
    if found.open:
        state.emit_quest_event({"type": "quest.place", "lake_id": world.id, "waypoint_id": found.ref,
                                "item_id": found.item_id, "game_minute": state.game_minutes})
    else:
        from .barks import say
        say(state, "bark.place.window", direct=True)  # every place window is after dark
    return True
