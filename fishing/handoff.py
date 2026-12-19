"""B1: livewell hand-offs. A cat looks at a fish you kept (`show_fish`); a fish goes back (`release_fish`).

`show_fish` is a cat's task that needs a livewell fish matching the usual catch filters (`species_id`,
`group` or `any`, and `lake_id` for where it was caught). Hailing that cat with such a fish aboard
offers "Show fish" (`ui.hail.show_fish`); a small picker lists the matching fish, and the one chosen
is shown and stays in the livewell (unless the step says `give: true`, which no task uses yet).
Without one the cat says the task's brief, or the generic "Bring one by" fill (C0 §2), and the task
stays open. The species shown is kept on the quest (`progress.progress["shown"]`), so Fumi's lantern
takes its colour.

`release_fish {zone_id}` is met by letting a livewell fish go while the boat is in that zone: the
livewell shows "Release here" (`ui.livewell.release_here`) on its rows while such a task is open
there. Nothing here takes a fish the player didn't choose.
"""

from __future__ import annotations

from .data import SPECIES_BY_ID

# C0 §2 `fill.show.none` (dlg.fill.show.none.1): a cat asked to look at a fish that isn't aboard.
SHOW_NONE_LINE = "Bring one by when you have it. I'm not going anywhere."


def _current(state, content, kind: str):
    """(quest id, task, step) for each current task whose step is `kind`."""
    from .quests import current_step, current_task
    for quest_id, definition in content.quests.items():
        if "tasks" not in definition:
            continue
        progress = state.narrative.quests.get(quest_id)
        if progress is None or progress.status != "active":
            continue
        task = current_task(definition, progress)
        step, _data = current_step(definition, progress)
        if task is not None and isinstance(step, dict) and step.get("type") == kind:
            yield quest_id, task, step


def fish_matches(step: dict, catch) -> bool:
    """A livewell fish fits a show step's filters (the catch_species ones it uses)."""
    from .quests import _fish_matches
    if "lake_id" in step and catch.lake_id != step["lake_id"]:
        return False
    return _fish_matches(step, catch.species, bool(catch.legendary))


def show_task(state, content, npc_id: str):
    """(quest id, step) of the first current show task this cat takes, or None."""
    for quest_id, _task, step in _current(state, content, "show_fish"):
        if step.get("npc_id") == npc_id:
            return quest_id, step
    return None


def matching(state, step: dict) -> list[int]:
    """Indices of the livewell fish the step would accept, in the livewell's order."""
    return [i for i, catch in enumerate(state.well) if fish_matches(step, catch)]


def show(state, content, npc_id: str, well_index: int) -> bool:
    """Show the chosen livewell fish to the cat. True if a show task took it."""
    found = show_task(state, content, npc_id)
    if found is None or well_index not in matching(state, found[1]):
        return False
    catch = state.well[well_index]
    state.emit_quest_event({"type": "fish.shown", "npc_id": npc_id, "species_id": catch.species,
                            "lake_id": catch.lake_id, "weight_lb": catch.weight,
                            "well_index": well_index, "game_minute": state.game_minutes})
    return True


def release_here(state, world, content) -> bool:
    """A current release task's zone is where the boat is now."""
    zone = f"{world.id}:{world.zone_at(state.x, state.z)}"
    return any(step.get("zone_id") == zone for _q, _t, step in _current(state, content, "release_fish"))


def release(state, world, content, well_index: int) -> bool:
    """Let the chosen livewell fish go here, for an open release task. True if it went."""
    if not release_here(state, world, content) or not 0 <= well_index < len(state.well):
        return False
    catch = state.well.pop(well_index)
    species = SPECIES_BY_ID.get(catch.species)
    name = species.name if species is not None else catch.species.replace("_", " ").title()
    state.toast(f"Released the {name.lower()}. The book still counts it.")
    state.emit_quest_event({"type": "fish.released", "lake_id": world.id,
                            "zone_id": f"{world.id}:{world.zone_at(state.x, state.z)}",
                            "species_id": catch.species, "game_minute": state.game_minutes})
    return True


def lantern_species(state, quest_id: str) -> str | None:
    """The species last shown in a quest (Fumi's lantern colour), kept on its progress."""
    progress = state.narrative.quests.get(quest_id)
    shown = progress.progress.get("shown") if progress is not None else None
    return shown if isinstance(shown, str) else None


def species_colour(species_id: str | None, default):
    """A fish's side colour (its look's `colors.side`), brightened a little for a lantern's paper."""
    from .fishmesh import fish_look
    try:
        look = fish_look(species_id) if species_id else None
    except KeyError:
        look = None
    colours = look.get("colors") if isinstance(look, dict) else None
    side = colours.get("side") if isinstance(colours, dict) else None
    if not (isinstance(side, (list, tuple)) and len(side) == 3):
        return default
    return tuple(min(1.0, 0.35 + 0.75 * float(c)) for c in side)
