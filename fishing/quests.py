"""Event-driven progress for the optional side quests.

The quest manager observes existing gameplay transitions. It does not alter
fishing, movement or NPC schedules. The twelve V3 quests keep their contract
evaluation unchanged; the V1.0 quests (rows with a `kind`, V1-31) are evaluated
step by step from `02 §12.3`.

The expansion's main and side quests (docs/v1/expansion B6) are lists of tasks, each one
step with its own cat, `obj:` line, reward and lines. They run on the same steps: progress
stays {"step", "data"}, and the tasks before `step` are the done ones. A cat's favors are the
tasks that name them (B11); the friendship ledger, Ripples and Keepsakes read that table.
"""

from __future__ import annotations

import math
import re

from . import lakes
from .content import BOOK_STAGE_ORDER, LINE_TIER_ORDER, TASK_KINDS
from .data import LAKE_SPECIES_IDS, SPECIES_BY_ID, band_of
from .narrative import deployment_id


def _finite_number(value) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


CLOCK_START = 360  # game minute 0 is 06:00 on the clock


def _window_contains(window, game_minute: float) -> bool:
    """Windows are local clock minutes, not elapsed game minutes (docs/narrative/CONTENT.md)."""
    if not isinstance(window, list) or len(window) != 2 or not _finite_number(game_minute):
        return False
    minute = (game_minute + CLOCK_START) % 1440
    start, end = window
    return start <= minute < end if start < end else minute >= start or minute < end


def _window_minutes(windows, start: float, end: float) -> float:
    """How many of game minutes [start, end) fall inside any of the clock `windows`, counted once."""
    if not (_finite_number(start) and _finite_number(end)) or end <= start:
        return 0.0
    pieces = []
    first, last = math.floor((start + CLOCK_START) / 1440) - 1, math.floor((end + CLOCK_START) / 1440) + 1
    for window in windows:
        if not isinstance(window, list) or len(window) != 2:
            continue
        a, b = window
        for lo, hi in ([(a, b)] if a < b else [(a, 1440), (0, b)]):
            for day in range(first, last + 1):
                base = day * 1440 - CLOCK_START
                lo_at, hi_at = max(start, base + lo), min(end, base + hi)
                if hi_at > lo_at:
                    pieces.append((lo_at, hi_at))
    total, cursor = 0.0, start
    for lo, hi in sorted(pieces):
        lo = max(lo, cursor)
        if hi > lo:
            total += hi - lo
            cursor = hi
    return total


def brought_dish(state, step: dict, quest_id) -> str | None:
    """B13: the cooked dish aboard for a `bring` (this quest's first), or None."""
    from .data import DISHES
    from .satchel import entries
    rows = sorted((e for e in entries(state) if e["item_id"] in DISHES
                   and (step["bring"] == "dish_any" or e["item_id"] == step["bring"])),
                  key=lambda e: e.get("quest_id") != quest_id)
    return rows[0]["item_id"] if rows else None


def gathering_steps(state, content, lake_id: str) -> list:
    """B13: (quest id, step) for each current task's gathering on `lake_id`, in or out of its window."""
    out = []
    for quest_id, definition in content.quests.items():
        progress = state.narrative.quests.get(quest_id)
        if "kind" not in definition or progress is None or progress.status != "active":
            continue
        step, _data = current_step(definition, progress)
        if (step is not None and step.get("type") == "attend_event" and step.get("event") == "gathering"
                and step.get("lake_id") == lake_id):
            out.append((quest_id, step))
    return out


def gathering_now(state, content, lake_id: str, minute: float) -> list:
    """B13: the gatherings under way on `lake_id` at game `minute`. They repeat daily until done."""
    return [(quest_id, step) for quest_id, step in gathering_steps(state, content, lake_id)
            if _window_contains(step["window"], minute)]


def gathering_cats(content, quest_id: str, step: dict) -> list:
    """B13: who comes to a quest's gathering: its host, giver and every task's cat, in that order."""
    definition = content.quests[quest_id]
    who = [step.get("host"), definition.get("giver_id")] + [task.get("npc_id") for task in definition.get("tasks", ())]
    return list(dict.fromkeys(npc for npc in who if isinstance(npc, str)))


def lines_out_met(state, step: dict) -> bool:
    """B12: no more than `max` lines set on the step's lake. Every set line is on the loaded lake
    (they come aboard before any tow), and the step never takes one up itself."""
    on_lake = len(state.lines) if state.lake_id == step["lake_id"] else 0
    return on_lake <= step.get("max", 0)


def _too_fast(state, content, event: dict) -> None:
    """B9: the task cat's own wait line when it has one (Rigel's), else Bot's bark."""
    from .barks import say, say_line
    from .npcs import cast
    quest_id = event.get("_quest_id")
    definition = content.quests.get(quest_id) or {}
    task = current_task(definition, state.narrative.quests.get(quest_id)) or {}
    wait = (task.get("lines") or {}).get("wait")
    who = task.get("npc_id") or definition.get("giver_id")
    if wait and isinstance(who, str):
        say_line(state, f"{task.get('id')}.wait", cast().names.get(who, who), wait)
    else:
        say(state, "bark.slow.over")


def _ref_lake(step: dict) -> str | None:
    """The lake of a step's zone, area or waypoint."""
    for key in ("zone_id", "area_id", "waypoint_id"):
        if isinstance(step.get(key), str):
            return step[key].split(":", 1)[0]
    return step.get("lake_id")


def _slow_enough(step: dict, event: dict) -> bool:
    """B9: a step with `max_speed` counts only at that fraction of the boat's top speed or less."""
    if "max_speed" not in step:
        return True
    fraction = event.get("speed_fraction")
    return _finite_number(fraction) and fraction <= step["max_speed"] + 1e-6


def slow_cap(state, content) -> float | None:
    """B9: the lowest `max_speed` of an active task's current step, or None."""
    caps = []
    for quest_id, definition in content.quests.items():
        progress = state.narrative.quests.get(quest_id)
        if "kind" not in definition or progress is None or progress.status != "active":
            continue
        step, _data = current_step(definition, progress)
        if step is not None and _finite_number(step.get("max_speed")):
            caps.append(step["max_speed"])
    return min(caps) if caps else None


def _observe_here(step: dict, event: dict) -> bool:
    """B5: the boat is in the step's zone, or inside its area or waypoint (the place's own radius)."""
    if "zone_id" in step:
        return event.get("zone_id") == step["zone_id"]
    ref = step.get("area_id") or step.get("waypoint_id")
    return isinstance(ref, str) and lakes.in_place(ref, event.get("lake_id"), event.get("x"), event.get("z"))


def _observe_minutes(step: dict, event: dict) -> float:
    """The part of one anchor sample that counts: in the step's weather (a state or a list) and
    inside its windows. A long sample (a catnap) crosses forecast changes; its spans run in order
    and end at the sample's `game_minute`."""
    elapsed, now = event.get("elapsed_game_minutes"), event.get("game_minute")
    if not (_finite_number(elapsed) and _finite_number(now)) or elapsed <= 0:
        return 0.0
    wanted = step.get("weather")
    wanted = None if wanted is None else {wanted} if isinstance(wanted, str) else set(wanted)
    spans = event.get("weather_spans")
    if not isinstance(spans, list) or not spans:
        spans = [[event.get("weather"), elapsed]]
    total, cursor = 0.0, now - elapsed
    for span in spans:
        if not isinstance(span, list) or len(span) != 2 or not _finite_number(span[1]):
            continue
        weather, minutes = span
        end = cursor + max(0.0, minutes)
        if wanted is None or weather in wanted:
            total += _window_minutes(step["windows"], cursor, end) if "windows" in step else end - cursor
        cursor = end
    return total


class QuestManager:
    """Apply one named game event to every active, validated quest objective."""

    def __init__(self, content):
        self.content = content

    def handle_event(self, state, event: dict) -> None:
        if not isinstance(event, dict):
            return
        autostart_story(state, self.content)
        kind = event.get("type")
        for quest_id, definition in self.content.quests.items():
            if "kind" in definition:
                continue  # a V1.0 quest; see _handle_v2
            progress = state.narrative.quests[quest_id]
            if (progress.status != "active"
                    or not self._prerequisites_met(state, definition)
                    or not self._after_acceptance(progress, event)):
                continue
            objective = definition["objective"]
            objective_type = objective["type"]
            if kind == "line.set" and objective_type in ("line_scout", "line_check", "line_scout_check"):
                self._line_set(progress, objective, event)
            elif kind == "bot.scout_complete":
                self._scout_complete(state, definition, progress, objective, event)
            elif kind == "line.check" and objective_type in ("line_check", "line_scout_check"):
                self._line_check(state, definition, progress, objective, event)
            elif kind == "fish.enter_livewell" and objective_type == "fish_livewell":
                self._fish_entered(state, definition, progress, objective, event)
            elif kind == "anchor.sample" and objective_type == "anchor_idle":
                self._anchor_sample(state, definition, progress, objective, event)
            elif kind == "boat.move" and objective_type == "travel_distance":
                self._boat_moved(state, definition, progress, objective, event)
            elif kind == "zone.enter":
                if objective_type == "visit_zones":
                    self._visited(state, definition, progress, objective, event)
                elif objective_type == "visit_sequence":
                    self._visited_in_sequence(state, definition, progress, objective, event)
        self._handle_v2(state, event)

    @staticmethod
    def _after_acceptance(progress, event) -> bool:
        accepted = progress.accepted_game_minute
        event_time = (event.get("entry_game_minute") if event.get("type") == "fish.enter_livewell"
                      else event.get("game_minute"))
        return (_finite_number(accepted) and _finite_number(event_time)
                and event_time >= accepted)

    @staticmethod
    def _bait_sections_match(event: dict, required_bait: str) -> bool:
        if "bait_sections" in event:
            sections = event.get("bait_sections")
            if not isinstance(sections, list) or not 1 <= len(sections) <= 3:
                return False
        else:
            # Legacy line events carried only one bait_id.
            sections = [event.get("bait_id")]
        return all(isinstance(bait, str) and bait == required_bait
                   for bait in sections)

    @staticmethod
    def _prerequisites_met(state, definition: dict) -> bool:
        return all(state.narrative.quests[quest_id].status == "completed"
                   for quest_id in definition.get("prerequisites", []))

    @staticmethod
    def _ready(state, definition: dict, progress) -> None:
        if progress.status != "active" or not QuestManager._prerequisites_met(state, definition):
            return
        progress.status = "ready"
        state.toast(f"{definition['title']} is ready to turn in.")

    @staticmethod
    def _attempts(progress) -> dict:
        attempts = progress.progress.get("deployments")
        if not isinstance(attempts, dict):
            attempts = {}
            progress.progress["deployments"] = attempts
        return attempts

    def _line_set(self, progress, objective: dict, event: dict) -> None:
        line_id = deployment_id(event.get("line_id"))
        if line_id is None:
            return
        if (event.get("zone_id") != objective.get("zone_id")
                or event.get("tier_id") != objective.get("tier_id")
                or event.get("hook_count") != objective.get("hook_count")
                or not self._bait_sections_match(event, objective.get("bait_id"))):
            return
        if "set_window" in objective and not _window_contains(objective["set_window"], event.get("game_minute")):
            return
        if not _finite_number(event.get("active_game_minute")):
            return
        attempts = self._attempts(progress)
        attempts.setdefault(line_id, {
            "set": {
                "lake_id": event.get("lake_id"),
                "zone_id": event["zone_id"],
                "tier_id": event["tier_id"],
                "hook_count": event["hook_count"],
                "bait_id": objective["bait_id"],
                "bait_sections": list(event.get("bait_sections", [event.get("bait_id")])),
                "game_minute": event["game_minute"],
                "active_game_minute": event["active_game_minute"],
            },
            "scouted": False,
            "checked": False,
        })

    def _scout_complete(self, state, definition: dict, progress, objective: dict, event: dict) -> None:
        if event.get("report_delivered") is not True:
            return
        if event.get("zone_id") != objective.get("zone_id"):
            return
        if objective["type"] == "scout_report":
            if event.get("depth_class") not in {"skinny", "middling", "deep"}:
                return
            self._ready(state, definition, progress)
            return
        # Bot captures the nearest eligible line (strictly inside the authored
        # range) at launch. The report can arrive after the boat has moved, so
        # its arrival-time distance must not be used to re-evaluate that rule.
        line_id = deployment_id(event.get("target_line_id"))
        attempt = self._attempts(progress).get(line_id)
        if line_id is None or not isinstance(attempt, dict):
            return
        set_data = attempt.get("set")
        if (not isinstance(set_data, dict)
                or set_data.get("zone_id") != objective.get("zone_id")
                or set_data.get("lake_id") != event.get("lake_id")):
            return
        attempt["scouted"] = True
        attempt["scout"] = {"zone_id": event["zone_id"], "game_minute": event["game_minute"]}
        if objective["type"] == "line_scout":
            self._ready(state, definition, progress)

    def _line_check(self, state, definition: dict, progress, objective: dict, event: dict) -> None:
        line_id = deployment_id(event.get("line_id"))
        attempts = self._attempts(progress)
        attempt = attempts.get(line_id)
        if line_id is None or not isinstance(attempt, dict):
            return
        set_data = attempt.get("set")
        if not isinstance(set_data, dict):
            return
        if (event.get("lake_id") != set_data.get("lake_id")
                or event.get("zone_id") != set_data.get("zone_id")
                or event.get("zone_id") != objective.get("zone_id")):
            return
        current = event.get("active_game_minute")
        start = set_data.get("active_game_minute")
        if not (_finite_number(current) and _finite_number(start)):
            return
        soaked = max(0.0, current - start)
        attempt_recorded = attempt.get("active_soak_game_minutes", 0.0)
        if not _finite_number(attempt_recorded) or attempt_recorded < 0:
            attempt_recorded = 0.0
        attempt["active_soak_game_minutes"] = max(attempt_recorded, soaked)
        recorded = progress.progress.get("active_soak_game_minutes", 0.0)
        if not _finite_number(recorded) or recorded < 0:
            recorded = 0.0
        progress.progress["active_soak_game_minutes"] = max(recorded, soaked)
        if soaked < objective.get("active_soak_game_minutes", math.inf):
            return
        if objective.get("scout_before_check") is True and attempt.get("scouted") is not True:
            return
        attempt["checked"] = True
        self._ready(state, definition, progress)

    def _fish_entered(self, state, definition: dict, progress, objective: dict, event: dict) -> None:
        expected_lake = objective.get("zone_id", "").split(":", 1)[0]
        if (event.get("lake_id") != expected_lake
                or event.get("species_id") != objective.get("species_id")
                or event.get("source_zone_id") != objective.get("zone_id")
                or event.get("bait_id") != objective.get("bait_id")
                or not self._bait_sections_match(event, objective.get("bait_id"))
                or not deployment_id(event.get("source_line_id"))):
            return
        entry = event.get("entry_game_minute")
        if not _window_contains(objective.get("entry_window"), entry):
            return
        progress.progress["fish_entered_livewell"] = {
            "species_id": event["species_id"],
            "source_line_id": event["source_line_id"],
            "lake_id": event["lake_id"],
            "source_zone_id": event["source_zone_id"],
            "bait_id": event["bait_id"],
            "bait_sections": list(event.get("bait_sections", [event.get("bait_id")])),
            "catch_game_minute": event.get("catch_game_minute"),
            "entry_game_minute": entry,
        }
        self._ready(state, definition, progress)

    def _anchor_sample(self, state, definition: dict, progress, objective: dict, event: dict) -> None:
        valid = (event.get("zone_id") == objective.get("zone_id")
                 and event.get("anchored") is True and event.get("engine_idle") is True)
        if not valid:
            progress.progress["continuous_game_minutes"] = 0.0
            return
        elapsed = event.get("elapsed_game_minutes", 0.0)
        if not _finite_number(elapsed) or elapsed < 0:
            return
        current = progress.progress.get("continuous_game_minutes", 0.0)
        if not _finite_number(current) or current < 0:
            current = 0.0
        current += elapsed
        progress.progress["continuous_game_minutes"] = current
        if current >= objective.get("continuous_game_minutes", math.inf):
            self._ready(state, definition, progress)

    def _boat_moved(self, state, definition: dict, progress, objective: dict, event: dict) -> None:
        distance = event.get("distance_m")
        if (event.get("zone_id") != objective.get("zone_id")
                or event.get("lake_id") != objective["zone_id"].split(":", 1)[0]
                or event.get("player_controlled") is not True
                or event.get("propulsion") not in objective.get("propulsion", [])
                or not _finite_number(distance) or distance <= 0):
            return
        current = progress.progress.get("distance_m", 0.0)
        if not _finite_number(current) or current < 0:
            current = 0.0
        current += distance
        progress.progress["distance_m"] = current
        if current >= objective.get("distance_m", math.inf):
            self._ready(state, definition, progress)

    def _visited(self, state, definition: dict, progress, objective: dict, event: dict) -> None:
        zone_id = event.get("zone_id")
        if zone_id not in objective.get("zone_ids", []):
            return
        visited = progress.progress.get("visited_zones", [])
        if not isinstance(visited, list):
            visited = []
        if zone_id not in visited:
            visited.append(zone_id)
        progress.progress["visited_zones"] = visited
        if set(objective["zone_ids"]).issubset(visited):
            self._ready(state, definition, progress)

    def _visited_in_sequence(self, state, definition: dict, progress, objective: dict, event: dict) -> None:
        if (event.get("movement_cause") != objective.get("movement_cause")
                or event.get("player_controlled") is not objective.get("player_controlled")):
            return
        zones = objective["zone_ids"]
        index = progress.progress.get("sequence_index", 0)
        if type(index) is not int or not 0 <= index < len(zones):
            return
        if event.get("zone_id") == zones[index]:
            index += 1
            progress.progress["sequence_index"] = index
            progress.progress["visited_sequence"] = zones[:index]
            if index == len(zones):
                self._ready(state, definition, progress)

    # --- V1.0 quests (V1-31) ---------------------------------------------------

    def _handle_v2(self, state, event: dict) -> None:
        types = _STEP_EVENTS.get(event.get("type"))
        if not types:
            return
        if event.get("type") == "npc.hail" and isinstance(event.get("npc_id"), str):
            from .satchel import regrant
            regrant(state, self.content, event["npc_id"])  # B2: a missing item comes back on its giver's hail
        if event.get("type") == "cook_dish" and isinstance(event.get("dish_id"), str):
            from .satchel import cooked
            cooked(state, self.content, event["dish_id"])  # B2: a dish a task wants rides along as a gift
        for quest_id, definition in self.content.quests.items():
            if "kind" not in definition:
                continue
            progress = state.narrative.quests.get(quest_id)
            if (progress is None or progress.status != "active"
                    or not self._after_acceptance(progress, event)):
                continue
            step, data = current_step(definition, progress)
            if step is None or step["type"] not in types:
                continue
            if getattr(self, "_v2_" + step["type"])(state, step, data, {**event, "_quest_id": quest_id}):
                self._advance(state, definition, progress, event, data)

    def begin_step(self, state, quest_id: str) -> None:
        """Start the current step. A goal on the book already met completes at once:
        N entries at a stage, or a legendary's record, caught or witnessed (02 §12.3)."""
        definition = self.content.quests.get(quest_id)
        progress = state.narrative.quests.get(quest_id)
        if definition is None or progress is None or progress.status != "active":
            return
        step, _data = current_step(definition, progress)
        if step is None:
            return
        if ((step["type"] == "book_stage" and book_goal_met(state, step))
                or (step["type"] == "lines_out" and state.lake_id == step["lake_id"] and lines_out_met(state, step))
                or (step["type"] == "catch_species" and set(step) == {"type", "species_id"}
                    and legendary_recorded(state, step["species_id"]))):
            self._advance(state, definition, progress)

    def _advance(self, state, definition: dict, progress, event: dict | None = None,
                 data: dict | None = None) -> None:
        done = progress.progress.get("step", 0)
        npc = None
        if "tasks" in definition and type(done) is int and 0 <= done < len(definition["tasks"]):
            finish_task(state, self.content, definition, progress, done, event, data)
            npc = definition["tasks"][done].get("npc_id")
        index = done + 1
        if isinstance((data or {}).get("shown"), str):
            progress.progress["shown"] = data["shown"]  # B1: the species a cat saw (Fumi's lantern colour)
        if index >= len(steps_of(definition)):
            progress.status = "ready"
            state.toast(f"{definition['title']} is ready to turn in.")
        else:
            owed = progress.progress.get("owed")
            shown = progress.progress.get("shown")
            progress.progress = {"step": index, "data": {}}
            if owed:
                progress.progress["owed"] = owed  # lines a cat still has to say carry across tasks
            if isinstance(shown, str):
                progress.progress["shown"] = shown
        if isinstance(npc, str):
            from .dialogue import queue_letter
            queue_letter(state, self.content, npc)  # now that the task counts as done (B11)
        if index < len(steps_of(definition)):
            self.begin_step(state, definition["id"])

    def _line_set_matches(self, step: dict, event: dict) -> bool:
        if deployment_id(event.get("line_id")) is None or not _finite_number(event.get("active_game_minute")):
            return False
        tier = event.get("tier_id")
        return ((("zone_id" not in step) or event.get("zone_id") == step["zone_id"])
                and (("area_id" not in step)
                     or lakes.in_place(step["area_id"], event.get("lake_id"), event.get("x"), event.get("z")))
                and (("tier_id" not in step) or tier == step["tier_id"])
                and (("min_tier" not in step) or _tier_rank(tier) >= _tier_rank(step["min_tier"]))
                and (("hook_count" not in step) or event.get("hook_count") == step["hook_count"])
                and (("bait_id" not in step) or self._bait_sections_match(event, step["bait_id"]))
                and (("set_window" not in step) or _window_contains(step["set_window"], event.get("game_minute")))
                and (not step.get("in_cold_band") or event.get("in_cold_band") is True)
                and (("depth_ft" not in step) or (_finite_number(event.get("depth_ft"))
                                                  and step["depth_ft"][0] <= event["depth_ft"] <= step["depth_ft"][1])))

    def _v2_line(self, state, step: dict, data: dict, event: dict) -> bool:
        kind = event["type"]
        attempts = data.get("deployments")
        if not isinstance(attempts, dict):
            attempts = data["deployments"] = {}
        if kind == "line.set":
            if self._line_set_matches(step, event):
                attempts.setdefault(event["line_id"], {
                    "set": {"lake_id": event.get("lake_id"), "zone_id": event.get("zone_id"),
                            "game_minute": event.get("game_minute"),
                            "active_game_minute": event["active_game_minute"]},
                    "scouted": False})
            return False
        line_id = deployment_id(event.get("target_line_id" if kind == "bot.scout_complete" else "line_id"))
        attempt = attempts.get(line_id) if line_id is not None else None
        if not isinstance(attempt, dict) or not isinstance(attempt.get("set"), dict):
            return False
        set_data = attempt["set"]
        if event.get("lake_id") != set_data.get("lake_id"):
            return False
        if kind == "bot.scout_complete":
            if event.get("report_delivered") is not True:
                return False
            attempt["scouted"] = True
            return step["type"] == "line_scout"
        if step["type"] == "line_scout" or event.get("zone_id") != set_data.get("zone_id"):
            return False
        current, start = event.get("active_game_minute"), set_data.get("active_game_minute")
        if not (_finite_number(current) and _finite_number(start)):
            return False
        soaked = max(0.0, current - start)
        attempt["active_soak_game_minutes"] = max(_amount(attempt.get("active_soak_game_minutes")), soaked)
        data["active_soak_game_minutes"] = max(_amount(data.get("active_soak_game_minutes")), soaked)
        if soaked < step.get("active_soak_game_minutes", 0):
            return False
        return step["type"] == "line_check" or attempt.get("scouted") is True

    _v2_line_scout = _v2_line_check = _v2_line_scout_check = _v2_line

    def _v2_line_set(self, state, step: dict, data: dict, event: dict) -> bool:
        """A line set where the step asks, with no check needed (the prologue's first line, V1-34)."""
        return event.get("type") == "line.set" and self._line_set_matches(step, event)

    @staticmethod
    def _hit_pairs(step: dict, data: dict, targets, at, minute) -> bool:
        """Each target, in each listed clock window, needs its own event (`windows`, 02 §12.3)."""
        windows = step.get("windows") or [None]
        hits = data.get("hits")
        if not isinstance(hits, list):
            hits = data["hits"] = []
        for t, target in enumerate(targets):
            if not at(target):
                continue
            for w, window in enumerate(windows):
                key = f"{t}:{w}"
                if key not in hits and (window is None or _window_contains(window, minute)):
                    hits.append(key)
                    return len(hits) >= len(targets) * len(windows)
        return False

    def _v2_scout_report(self, state, step: dict, data: dict, event: dict) -> bool:
        if (event.get("type") != "bot.scout_complete" or event.get("report_delivered") is not True
                or event.get("depth_class") not in {"skinny", "middling", "deep"}):
            return False
        if "waypoint_ids" in step:
            # Waypoints are story points; Bot's scouting spot must fall within one.
            before = list(data.get("hits") or ()) if isinstance(data.get("hits"), list) else []
            done = self._hit_pairs(step, data, step["waypoint_ids"], lambda ref: lakes.in_place(
                ref, event.get("lake_id"), event.get("x"), event.get("z")), event.get("game_minute"))
            if step.get("grants"):
                self._retrieve(state, step, before, data.get("hits") or [], event.get("_quest_id"))
            return done
        if "lake_id" in step:
            return self._hit_pairs(step, data, [step["lake_id"]], lambda lake: event.get("lake_id") == lake,
                                   event.get("game_minute"))
        return self._hit_pairs(step, data, [step["zone_id"]], lambda zone: event.get("zone_id") == zone,
                               event.get("game_minute"))

    def _retrieve(self, state, step: dict, before: list, hits: list, quest_id) -> None:
        """B3: at a retrieve mark counted for the first time, Bot brings the thing up. It goes in the
        satchel and whatever stood at the mark is gone from the water (`v2.placed`, B4's reverse)."""
        from . import placing, satchel
        seen = {str(key).partition(":")[0] for key in before}
        for key in hits:
            mark = str(key).partition(":")[0]
            if key in before or mark in seen:
                continue
            seen.add(mark)
            ref = step["waypoint_ids"][int(mark)]
            for item_id, n in step["grants"].items():
                satchel.add(state, self.content, quest_id, item_id, n)
            placing.take_away(state, ref)

    def _v2_place(self, state, step: dict, data: dict, event: dict) -> bool:
        """B4: one of the item set at each mark from the satchel, inside the window if one is set."""
        from . import placing, satchel
        ref = event.get("waypoint_id")
        done = data.get("placed")
        if not isinstance(done, list):
            done = data["placed"] = []
        if (event.get("type") != "quest.place" or ref not in step["waypoint_ids"] or ref in done
                or event.get("item_id") != step["item_id"]):
            return False
        windows = step.get("windows")
        if windows and not any(_window_contains(window, event.get("game_minute")) for window in windows):
            return False
        if not satchel.take(state, self.content, {step["item_id"]: 1}, event.get("_quest_id"), quiet=True):
            return False
        done.append(ref)
        # A lantern made after a cat saw your fish takes that fish's colour (B1, Fumi): "item:species".
        progress = state.narrative.quests.get(event.get("_quest_id"))
        shown = progress.progress.get("shown") if progress is not None else None
        placing.put(state, ref, f"{step['item_id']}:{shown}" if isinstance(shown, str) else step["item_id"])
        return len(done) >= len(step["waypoint_ids"])

    def _v2_show_fish(self, state, step: dict, data: dict, event: dict) -> bool:
        """B1: the cat saw a livewell fish that fits. It stays aboard unless the step says `give`."""
        from .handoff import fish_matches
        index = event.get("well_index")
        if (event.get("npc_id") != step["npc_id"] or type(index) is not int
                or not 0 <= index < len(state.well) or not fish_matches(step, state.well[index])):
            return False
        data["shown"] = state.well[index].species
        if step.get("give") is True:
            state.well.pop(index)
        return True

    def _v2_release_fish(self, state, step: dict, data: dict, event: dict) -> bool:
        return event.get("zone_id") == step["zone_id"]

    def _v2_riddle(self, state, step: dict, data: dict, event: dict) -> bool:
        """C3: the boat came within 30 m of the hidden spot being looked for (riddles.tick)."""
        from . import riddles
        quest_id = event.get("_quest_id")
        if event.get("quest_id", quest_id) != quest_id:
            return False
        return riddles.found(state, self.content, quest_id, step, data, event)

    def _v2_deduction(self, state, step: dict, data: dict, event: dict) -> bool:
        """C3: a cat picked for Pounce's letter. Only the right one counts; a wrong pick changes nothing."""
        from . import riddles
        quest_id = event.get("_quest_id")
        if event.get("quest_id", quest_id) != quest_id:
            return False
        return riddles.picked(state, self.content, quest_id, step, event)

    def _v2_sketch(self, state, step: dict, data: dict, event: dict) -> bool:
        """C1: Bot drew the step's subject at a moment its narrowing holds. A witness scene's
        subject counts from its page too, however it was drawn (with a gap, or before the task)."""
        from .sketches import WITNESS, step_holds
        if event.get("subject_id") != step["subject_id"]:
            return False
        if step["subject_id"] in WITNESS:
            return True
        return not event.get("from_book") and step_holds(step, event)

    def _v2_move_with(self, state, step: dict, data: dict, event: dict) -> bool:
        """C2: hailing the moving cat sets it off; the step is done when the run arrives."""
        from . import moving
        quest_id = event.get("_quest_id")
        if event.get("type") == "npc.hail":
            definition = self.content.quests.get(quest_id) or {}
            if event.get("npc_id") == moving.mover(definition, state.narrative.quests.get(quest_id)):
                moving.start(state, self.content, quest_id, data)
            return False
        if event.get("path_id") != step["path_id"]:
            return False
        if event.get("first") in ("cat", "skipper"):
            data["first"] = event["first"]  # a race's "you finished" moment: who got there first
        return True

    def _v2_visit_zones(self, state, step: dict, data: dict, event: dict) -> bool:
        key, targets = (("waypoint_id", step["waypoint_ids"]) if "waypoint_ids" in step
                        else ("zone_id", step["zone_ids"]))
        if event.get("type") != _VISIT_EVENT[key]:
            return False
        return self._hit_pairs(step, data, targets, lambda target: event.get(key) == target,
                               event.get("game_minute"))

    def _v2_visit_sequence(self, state, step: dict, data: dict, event: dict) -> bool:
        key, targets = (("waypoint_id", step["waypoint_ids"]) if "waypoint_ids" in step
                        else ("zone_id", step["zone_ids"]))
        if (event.get("type") != _VISIT_EVENT[key] or event.get("movement_cause") != "boat"
                or event.get("player_controlled") is not True):
            return False
        if not _slow_enough(step, event):
            _too_fast(state, self.content, event)
            return False  # B9: too fast doesn't count, and resets nothing
        # With windows, each window needs its own ordered pass (02 §12.3); a leg counts once.
        windows = step.get("windows") or [None]
        indexes = data.get("sequence_by_window")
        if (not isinstance(indexes, list) or len(indexes) != len(windows)
                or any(type(index) is not int or not 0 <= index <= len(targets) for index in indexes)):
            indexes = [0] * len(windows)
        for w, window in enumerate(windows):
            if (indexes[w] < len(targets) and event.get(key) == targets[indexes[w]]
                    and (window is None or _window_contains(window, event.get("game_minute")))):
                indexes[w] += 1
                break
        data["sequence_by_window"] = indexes
        return all(index == len(targets) for index in indexes)

    def _v2_travel_distance(self, state, step: dict, data: dict, event: dict) -> bool:
        distance = event.get("distance_m")
        if not _slow_enough(step, event):
            if event.get("zone_id") == step["zone_id"] and event.get("player_controlled") is True:
                _too_fast(state, self.content, event)
            return False  # B9: too fast doesn't count, and resets nothing
        if (event.get("zone_id") != step["zone_id"] or event.get("player_controlled") is not True
                or event.get("propulsion") not in step.get("propulsion", ("motor", "sail", "oar"))
                or not _finite_number(distance) or distance <= 0):
            return False
        data["distance_m"] = _amount(data.get("distance_m")) + distance
        return data["distance_m"] >= step["distance_m"]

    def _v2_anchor_idle(self, state, step: dict, data: dict, event: dict) -> bool:
        if "minutes" in step:
            return self._observe(state, step, data, event)
        if not (event.get("zone_id") == step["zone_id"] and event.get("anchored") is True
                and event.get("engine_idle") is True):
            data["continuous_game_minutes"] = 0.0
            return False
        data["continuous_game_minutes"] = _amount(data.get("continuous_game_minutes")) + _amount(
            event.get("elapsed_game_minutes"))
        return data["continuous_game_minutes"] >= step["continuous_game_minutes"]

    def _observe(self, state, step: dict, data: dict, event: dict) -> bool:
        """B5: anchored time at a place, counted inside the step's clock windows and weather.
        Drifting, a running engine, or leaving the window or the weather pauses the count and
        never resets it (D9). A beat plays once in the last third of the wait."""
        here = _observe_here(step, event)
        if not here and data.get("here") is True and event.get("lake_id") == _ref_lake(step):
            data["here"] = False  # out of the watch spot: the count pauses and keeps
            from .barks import say
            say(state, "bark.observe.drift")
        if not (event.get("anchored") is True and event.get("engine_idle") is True and here):
            return False
        minutes = _observe_minutes(step, event)
        if minutes <= 0:
            return False
        if not data.get("minutes"):
            from .barks import say
            say(state, "bark.observe.start")
        data["here"] = True
        data["minutes"] = _amount(data.get("minutes")) + minutes
        if data["minutes"] >= step["minutes"]:
            return True
        if "beat" in step and data["minutes"] >= step["minutes"] * 2 / 3:
            beats = data.get("beats")
            beats = [name for name in beats if isinstance(name, str)] if isinstance(beats, list) else []
            if step["beat"] not in beats:
                from .beats import play
                if play(state, step["beat"], step):
                    beats.append(step["beat"])  # the M3 "beat played" key for the done line
            data["beats"] = beats
        return False

    def _v2_wait_weather(self, state, step: dict, data: dict, event: dict) -> bool:
        lake = event.get("lake_id")
        if "zone_id" in step:
            here = event.get("zone_id") == step["zone_id"]
        elif "zone_ids" in step:
            here = event.get("zone_id") in step["zone_ids"]
        elif "lake_id" in step:
            here = lake == step["lake_id"]
        else:
            here = any(lakes.in_place(area, lake, event.get("x"), event.get("z")) for area in step["area_ids"])
        if not (here and event.get("anchored") is True):
            # Drifting pauses the total without resetting it, and ends a wait for the change.
            data["waiting"] = False
            return False
        spans = event.get("weather_spans")
        if not isinstance(spans, list) or not spans:
            spans = [[event.get("weather"), event.get("elapsed_game_minutes")]]
        # A long sample (a catnap) can cross forecast changes; take its spans in order.
        for span in spans:
            if not isinstance(span, list) or len(span) != 2:
                continue
            weather, minutes = span
            if weather == step["weather"]:
                data["minutes"] = _amount(data.get("minutes")) + _amount(minutes)
                if "then_weather" not in step:
                    if data["minutes"] >= step.get("minutes", 30):
                        return True
                    continue
                data["waiting"] = True
            elif "then_weather" in step and weather == step["then_weather"] and data.get("waiting") is True:
                if _amount(data.get("minutes")) >= step.get("minutes", 0):
                    return True
                data["waiting"] = False
            else:
                data["waiting"] = False
        return False

    def _v2_fish_livewell(self, state, step: dict, data: dict, event: dict) -> bool:
        return (event.get("species_id") == step["species_id"]
                and event.get("source_zone_id") == step["zone_id"]
                and deployment_id(event.get("source_line_id")) is not None
                and (("bait_id" not in step) or (event.get("bait_id") == step["bait_id"]
                                                 and self._bait_sections_match(event, step["bait_id"])))
                and (("entry_window" not in step)
                     or _window_contains(step["entry_window"], event.get("entry_game_minute"))))

    def _v2_catch_species(self, state, step: dict, data: dict, event: dict) -> bool:
        species_id = event.get("species_id")
        if event.get("type") == "line.set":
            # B7: a soak is timed from a set seen while the step is open, as line_check's is.
            if ("min_soak_minutes" in step and deployment_id(event.get("line_id")) is not None
                    and _finite_number(event.get("active_game_minute"))):
                sets = data.get("sets") if isinstance(data.get("sets"), dict) else {}
                sets.setdefault(event["line_id"], event["active_game_minute"])
                data["sets"] = sets
            return False
        if event.get("type") == "legendary.witnessed":
            # A legendary's record counts, caught or witnessed; a sighting has no catch details.
            if step.keys() & {"min_lb", "area_id", "time_band", "bait_id", "in_cold_band", "min_soak_minutes"}:
                return False
        else:
            hour = event.get("catch_hour")
            weight = event.get("weight_lb")
            if (("min_lb" in step and not (_finite_number(weight) and weight >= step["min_lb"]))
                    or ("area_id" in step and not lakes.in_place(step["area_id"], event.get("lake_id"),
                                                                 event.get("x"), event.get("z")))
                    or ("time_band" in step and not (_finite_number(hour) and band_of(hour) == step["time_band"]))
                    or ("bait_id" in step and event.get("bait_id") != step["bait_id"])
                    or (step.get("in_cold_band") and event.get("in_cold_band") is not True)):
                return False
        if (("zone_id" in step and event.get("zone_id") != step["zone_id"])
                or ("lake_id" in step and event.get("lake_id") != step["lake_id"])
                or not _fish_matches(step, species_id, event.get("legendary") is True)):
            return False
        if "min_soak_minutes" in step and not self._soaked(step, data, event):
            from .barks import say
            say(state, "bark.soak.short", direct=True)  # the right fish, hauled too soon
            return False
        if step.get("distinct"):
            caught = data.get("species")
            caught = [sid for sid in caught if isinstance(sid, str)] if isinstance(caught, list) else []
            if species_id not in caught:
                caught.append(species_id)
            data["species"] = caught
            return len(caught) >= step.get("count", 1)
        data["count"] = int(_amount(data.get("count"))) + 1
        return data["count"] >= step.get("count", 1)

    @staticmethod
    def _soaked(step: dict, data: dict, event: dict) -> bool:
        """B7: the fish's line soaked `min_soak_minutes` of active play from its set to the haul."""
        sets = data.get("sets") if isinstance(data.get("sets"), dict) else {}
        start, now = sets.get(event.get("line_id")), event.get("active_game_minute")
        return _finite_number(start) and _finite_number(now) and now - start >= step["min_soak_minutes"]

    def _v2_book_stage(self, state, step: dict, data: dict, event: dict) -> bool:
        return book_goal_met(state, step)

    def _v2_cook_dish(self, state, step: dict, data: dict, event: dict) -> bool:
        return step.get("any") is True or event.get("dish_id") == step["dish_id"]

    def _v2_lines_out(self, state, step: dict, data: dict, event: dict) -> bool:
        if event.get("lake_id") != step["lake_id"]:
            return False
        if lines_out_met(state, step):
            return True
        # Bot mentions the lines still out once, and again only when another goes in; hauling
        # them is the player's own act (B12 never takes a line up).
        out = len(state.lines)
        if out > int(_amount(data.get("told"))):
            from .barks import say
            if say(state, "bark.lines_out.remaining"):
                data["told"] = out
        elif out < int(_amount(data.get("told"))):
            data["told"] = out
        return False

    def _v2_cook_bait(self, state, step: dict, data: dict, event: dict) -> bool:
        return event.get("bait_id") == step["bait_id"]

    def _v2_catnap(self, state, step: dict, data: dict, event: dict) -> bool:
        return "zone_id" not in step or event.get("zone_id") == step["zone_id"]

    def _v2_tool_use(self, state, step: dict, data: dict, event: dict) -> bool:
        return (event.get("tool_id") == step["tool_id"]
                and (("windows" not in step)
                     or any(_window_contains(window, event.get("game_minute")) for window in step["windows"]))
                and (("zone_id" not in step) or event.get("zone_id") == step["zone_id"])
                and (("lake_id" not in step) or event.get("lake_id") == step["lake_id"])
                and (("shell_id" not in step) or event.get("shell_id") == step["shell_id"]))

    def _v2_settle(self, state, step: dict, data: dict, event: dict) -> bool:
        cues = event.get("cues")
        return event.get("zone_id") == step["zone_id"] and type(cues) is int and cues >= step["cues"]

    def _ask_around(self, state, step: dict, data: dict, event: dict) -> bool:
        """B10: hail the listed cats; with `distinct` each counts once. A newly asked cat's answer
        is owed to this very hail, so it is what they say."""
        who = event.get("npc_id")
        if who not in step["npc_ids"]:
            return False
        asked = data.get("asked")
        asked = [npc for npc in asked if isinstance(npc, str)] if isinstance(asked, list) else []
        if step.get("distinct") is True and who in asked:
            return False
        asked.append(who)
        data["asked"] = asked
        quest_id = event.get("_quest_id")
        progress = state.narrative.quests.get(quest_id)
        task = current_task(self.content.quests.get(quest_id, {}), progress)
        answer = (((task or {}).get("lines") or {}).get("ask") or {}).get(who)
        if answer:
            say_task_line(state, progress, f"{task['id']}.ask.{who}", answer, who, dict(event), at_hail=True)
        return len(set(asked) if step.get("distinct") is True else asked) >= step["count"]

    def _v2_talk_to(self, state, step: dict, data: dict, event: dict) -> bool:
        if "npc_ids" in step:
            return self._ask_around(state, step, data, event)
        if event.get("npc_id") != step["npc_id"] or not _finite_number(event.get("game_minute")):
            return False
        days = data.get("days")
        days = [day for day in days if type(day) is int] if isinstance(days, list) else []
        day = game_day(event["game_minute"])
        if day not in days:
            days.append(day)
        data["days"] = days
        if len(days) < step.get("distinct_days", 1):
            return False
        # B2: deliver hands the items over (nothing happens until they are all aboard); fetch gives.
        from . import satchel
        quest_id = event.get("_quest_id")
        if "consumes" in step and not satchel.take(state, self.content, step["consumes"], quest_id):
            return False
        for item_id, n in (step.get("grants") or {}).items():
            satchel.add(state, self.content, quest_id, item_id, n)
        return True

    def _v2_attend_event(self, state, step: dict, data: dict, event: dict) -> bool:
        # Be at that lake's landing during the event and hail its host: the lake's host at the
        # cookout, the gathering's own host in its window (B13).
        if step["event"] == "gathering":
            here = (event.get("npc_id") == step["host"] and event.get("lake_id") == step["lake_id"]
                    and event.get("at_landing") is True and _window_contains(step["window"], event.get("game_minute")))
        else:
            here = (event.get("host_of") == step["lake_id"] == event.get("lake_id")
                    and event.get("event") == step["event"] and event.get("at_landing") is True)
        if not here:
            return False
        if "bring" in step:
            # B13: one cooked dish leaves the satchel as the host is hailed. Without one, the host
            # offers the stove once the talk closes (`stove_offer`), and the step waits.
            from . import satchel
            dish = brought_dish(state, step, event.get("_quest_id"))
            if dish is None or not satchel.take(state, self.content, {dish: 1}, event.get("_quest_id")):
                state.stove_offer = True
                return False
        if "beat" in step:
            # The concert plays as its host is hailed, and its light with it (B13).
            from .beats import play
            if play(state, step["beat"], step):
                data["beats"] = [step["beat"]]
        return True


_STEP_EVENTS = {
    "line.set": ("line_set", "line_scout", "line_check", "line_scout_check", "catch_species"),
    "bot.scout_complete": ("line_scout", "line_scout_check", "scout_report"),
    "line.check": ("line_check", "line_scout_check"),
    "fish.enter_livewell": ("fish_livewell",),
    "anchor.sample": ("anchor_idle", "wait_weather", "lines_out"),
    "boat.move": ("travel_distance",),
    "zone.enter": ("visit_zones", "visit_sequence"),
    "waypoint.enter": ("visit_zones", "visit_sequence"),
    "catch.resolved": ("catch_species",),
    "legendary.witnessed": ("catch_species",),
    "book.stage_up": ("book_stage",),
    "cook_dish": ("cook_dish",),
    "cook_bait": ("cook_bait",),
    "catnap.complete": ("catnap",),
    "tool.use": ("tool_use",),
    "settle.complete": ("settle",),
    "npc.hail": ("talk_to", "attend_event", "move_with"),
    "move.arrived": ("move_with",),
    "riddle.found": ("riddle",),
    "deduction.pick": ("deduction",),
    "quest.place": ("place",),
    "fish.shown": ("show_fish",),
    "fish.released": ("release_fish",),
    "sketch.complete": ("sketch",),
}
_VISIT_EVENT = {"zone_id": "zone.enter", "waypoint_id": "waypoint.enter"}


def _amount(value) -> float:
    return value if _finite_number(value) and value >= 0 else 0.0


def _tier_rank(tier) -> int:
    return LINE_TIER_ORDER.index(tier) if tier in LINE_TIER_ORDER else -1


def _fish_matches(step: dict, species_id, legendary: bool) -> bool:
    if "species_id" in step:
        return species_id == step["species_id"]
    if "species_ids" in step:
        return species_id in step["species_ids"]
    if step.get("any") is True:
        return isinstance(species_id, str)
    species = SPECIES_BY_ID.get(species_id)
    if species is None or legendary:
        return False
    return species.food == step["group"] if "group" in step else step.get("tag") in species.tags


def game_day(minutes) -> int:
    """Game day d runs from 06:00 to 06:00 (minute 0 is 06:00 on day 0)."""
    return max(0, int(minutes // 1440)) if _finite_number(minutes) else 0


def tasks_of(definition: dict) -> list:
    """A quest's tasks (B6). A quest without them is one task: its objective, giver and journal."""
    if "tasks" in definition:
        return definition["tasks"]
    return [{"id": f"{definition.get('id')}.t1", "objective": definition.get("objective"),
             "npc_id": definition.get("giver_id"), "journal": definition.get("journal")}]


def steps_of(definition: dict) -> list:
    if "tasks" in definition:
        return [task["objective"] for task in definition["tasks"]]
    objective = definition["objective"]
    return objective if isinstance(objective, list) else [objective]


def current_task(definition: dict, progress) -> dict | None:
    """The task under way in an active multi-task quest, or None."""
    if "tasks" not in definition or progress is None or progress.status != "active":
        return None
    index = progress.progress.get("step", 0)
    tasks = definition["tasks"]
    return tasks[index] if type(index) is int and 0 <= index < len(tasks) else None


def turn_in_npc(definition: dict) -> str | None:
    """Who takes the turn-in: `turn_in_npc` when it isn't the giver (The Reed Passage), else the giver."""
    return definition.get("turn_in_npc") or definition.get("giver_id")


def task_done(state, content, task_id: str) -> bool:
    """A favor is done once its quest has moved past it. A quest without tasks finishes at turn-in."""
    quest_id, _, number = task_id.rpartition(".t")
    definition = content.quests.get(quest_id)
    progress = state.narrative.quests.get(quest_id)
    if progress is None:
        return False
    if progress.status == "completed":
        return True
    if definition is None or "tasks" not in definition or not number.isdigit():
        return False
    if progress.status == "ready":
        return True
    step = progress.progress.get("step", 0)
    return progress.status == "active" and type(step) is int and step >= int(number)


def favors(content, npc_id: str) -> tuple:
    """B11: every task done for this cat, in content order. A quest in the cat's roster that has
    no tasks (a V3 quest, an errand, quest A or B) is one favor; a main or side quest counts
    through its tasks, wherever they name the cat."""
    ids = []
    for qid in content.cats.get(npc_id, {}).get("quests", ()):
        definition = content.quests.get(qid) or {}
        if "tasks" in definition or definition.get("kind") == "story" or re.fullmatch(r"[ms]q_.+", qid):
            continue  # a main or side quest counts through its tasks, below
        ids.append(f"{qid}.t1")
    for definition in content.quests.values():
        ids += [task["id"] for task in definition.get("tasks", ()) if task.get("npc_id") == npc_id]
    return tuple(ids)


def favors_done(state, content, npc_id: str) -> tuple[int, int]:
    """(done, all) of this cat's favors: the Journal's "k of n" (ui.journal.favors)."""
    ids = favors(content, npc_id)
    return sum(1 for task_id in ids if task_done(state, content, task_id)), len(ids)


def ripple_of(content, npc_id) -> str | None:
    """The V1.0 Ripple this cat gives at their first favor (ripples.json npc_id), if any."""
    return next((rid for rid, row in content.ripples.items() if row.get("npc_id") == npc_id), None)


def gift_of(content, npc_id) -> str | None:
    """The quest or task whose reward hands over this cat's Keepsake (a gift line), if any."""
    keepsake = f"ks_{npc_id}"
    for qid, definition in content.quests.items():
        if "kind" not in definition:
            continue
        if definition.get("reward", {}).get("keepsake_id") == keepsake:
            return qid
        for task in definition.get("tasks", ()):
            if task.get("reward", {}).get("keepsake_id") == keepsake:
                return task["id"]
    return None


def befriend_due(state, content, npc_id: str) -> bool:
    """The cat's befriend line plays now: they're a Friend, no gift line gives their Keepsake,
    and it isn't on the shelf yet (B11, C0 §0.4)."""
    keepsake = f"ks_{npc_id}"
    cat = content.cats.get(npc_id)
    if cat is None or not cat.get("befriend") or keepsake not in content.keepsakes:
        return False
    owned = state.v2.get("keepsakes")
    if isinstance(owned, list) and keepsake in owned:
        return False
    return gift_of(content, npc_id) is None and friendship(state, content, npc_id) == "friend"


def grant_keepsake(state, npc_id: str) -> None:
    apply_reward(state, {"keepsake_id": f"ks_{npc_id}"})


def finish_task(state, content, definition: dict, progress, index: int, event=None, data=None) -> None:
    """A task is done: pay its reward once, grant its cat's Ripple at their first favor, and have its
    done and after lines said (B6, B11). Bot says his part on the water now; a cat's part waits for
    their next hail. Facts are decided now, while they are true (05 §0 rule 4). The cat's letter is
    queued by the caller, once progress shows the task done."""
    task = definition["tasks"][index]
    if "reward" in task and state.narrative.record_task_claim(task["id"]):
        apply_reward(state, task["reward"], quest_id=definition["id"], content=content)
    npc = task.get("npc_id")
    ripple = ripple_of(content, npc) if isinstance(npc, str) else None
    if ripple is not None:
        apply_reward(state, {"ripple_id": ripple})
    ctx = dict(event) if isinstance(event, dict) else {}
    ctx["beats"] = list((data or {}).get("beats") or ())
    lines = task.get("lines") or {}
    owner = npc if isinstance(npc, str) else definition.get("giver_id")
    say_task_line(state, progress, f"{task['id']}.done", lines.get("done"), owner, ctx)
    say_task_line(state, progress, f"{task['id']}.after", lines.get("after"), owner, ctx, at_hail=True)
    from .barks import task_done
    task_done(state, task)


def _bot_bubble(bubble) -> bool:
    text = bubble.get("text") if isinstance(bubble, dict) else bubble
    return isinstance(text, str) and text.startswith("Bot:")


def say_task_line(state, progress, line_id: str, value, owner, ctx: dict, *, at_hail=False) -> None:
    """Bot's opening bubbles go up as his notes now; the rest is owed to `owner`'s next hail."""
    from . import facts
    from .botidentity import format_text
    if not value:
        return
    bubbles = value if isinstance(value, list) else [value]
    decisions = {i: facts.choose(state, bubble, ctx) for i, bubble in enumerate(bubbles) if facts.is_fact(bubble)}
    start = 0
    while not at_hail and start < len(bubbles) and _bot_bubble(bubbles[start]):
        text = facts.say(state, bubbles[start], decisions.get(start))
        if text:
            state.toast(format_text(text, state))
        start += 1
    if start < len(bubbles) and isinstance(owner, str):
        progress.progress.setdefault("owed", []).append({
            "line": line_id, "from": start, "npc_id": owner,
            "facts": {str(i): decision for i, decision in decisions.items() if i >= start}})


def owed_lines(state, npc_id: str) -> list:
    """(quest id, entry) for every line a quest still owes this cat's next hail, oldest quest first."""
    out = []
    for quest_id, progress in state.narrative.quests.items():
        owed = progress.progress.get("owed") if isinstance(progress.progress, dict) else None
        for entry in owed if isinstance(owed, list) else ():
            if isinstance(entry, dict) and entry.get("npc_id") == npc_id:
                out.append((quest_id, entry))
    return out


def line_value(content, line_id: str):
    """The authored bubbles of "<quest>.t<k>.<stage>", or of "<quest>.t<k>.ask.<cat>" (B10)."""
    task_id, _, stage = line_id.rpartition(".")
    if task_id.endswith(".ask"):
        task_id, who = task_id[:-len(".ask")], stage
        quest_id, _, number = task_id.rpartition(".t")
        tasks = content.quests.get(quest_id, {}).get("tasks", ())
        if not number.isdigit() or not 1 <= int(number) <= len(tasks):
            return None
        return (((tasks[int(number) - 1].get("lines") or {}).get("ask")) or {}).get(who)
    quest_id, _, number = task_id.rpartition(".t")
    tasks = content.quests.get(quest_id, {}).get("tasks", ())
    if not number.isdigit() or not 1 <= int(number) <= len(tasks):
        return None
    return (tasks[int(number) - 1].get("lines") or {}).get(stage)


def pay_owed(state, quest_id: str, line_id: str) -> None:
    """An owed line has been said; it is not said again."""
    progress = state.narrative.quests.get(quest_id)
    owed = progress.progress.get("owed") if progress is not None else None
    if isinstance(owed, list):
        progress.progress["owed"] = [e for e in owed if not (isinstance(e, dict) and e.get("line") == line_id)]
        if not progress.progress["owed"]:
            del progress.progress["owed"]


def task_focus(state, content, npc_id: str) -> tuple[str, str] | None:
    """What this cat says about a multi-task quest: a ready one turned in to them, then the brief
    of a current task that is theirs (B6)."""
    brief = None
    for quest_id, definition in content.quests.items():
        if definition.get("kind") not in TASK_KINDS:
            continue
        progress = state.narrative.quests.get(quest_id)
        if progress is None:
            continue
        if progress.status == "ready" and turn_in_npc(definition) == npc_id:
            return quest_id, "ready"
        task = current_task(definition, progress)
        if (brief is None and task is not None and task.get("npc_id") == npc_id
                and (task.get("lines") or {}).get("brief")):
            brief = (quest_id, "brief")
    return brief


def current_step(definition: dict, progress) -> tuple[dict | None, dict]:
    """The active step and its own progress, which restarts for each step."""
    steps = steps_of(definition)
    index = progress.progress.get("step", 0)
    if type(index) is not int or not 0 <= index < len(steps):
        return None, {}
    data = progress.progress.get("data")
    if not isinstance(data, dict):
        data = progress.progress["data"] = {}
    progress.progress["step"] = index
    return steps[index], data


def count_todays_hail(state, content, quest_id: str, npc_id: str) -> None:
    """Accepted while talking to the cat its `distinct_days` step needs: today's hail counts (V1-33).

    The hail itself came before the acceptance, so the step never saw it. One day never
    completes the step, since `distinct_days` is at least 2.
    """
    definition = content.quests.get(quest_id)
    progress = state.narrative.quests.get(quest_id)
    if definition is None or "kind" not in definition or progress is None or progress.status != "active":
        return
    step, data = current_step(definition, progress)
    if step is None or step["type"] != "talk_to" or step.get("npc_id") != npc_id or "distinct_days" not in step:
        return
    days = data.get("days")
    days = [day for day in days if type(day) is int] if isinstance(days, list) else []
    if game_day(state.game_minutes) not in days:
        days.append(game_day(state.game_minutes))
    data["days"] = days


# The story (01 §5): each chapter is three steps, meet → notice → share, and the
# steps are `story`-kind quest rows with ids story_c<chapter>_s<step>. Chapter 0 is the
# prologue (05 §1), whose steps start once its arrival scene has played (V1-34).
STORY_STEPS_PER_CHAPTER = 3


def story_part(quest_id) -> tuple[int, int] | None:
    """(chapter, step) of a story step's id, or None for any other quest."""
    match = re.fullmatch(r"story_c([0-5])_s([1-9])", quest_id) if isinstance(quest_id, str) else None
    return (int(match.group(1)), int(match.group(2))) if match else None


def _story(state) -> dict:
    story = state.v2.get("story") if isinstance(state.v2, dict) else None
    return story if isinstance(story, dict) else {}


def scene_state(state, scene_id: str) -> str | None:
    """`pending` or `done` (06 §3.3), or None for a scene that has not started."""
    states = _story(state).get("scene_states")
    return states.get(scene_id) if isinstance(states, dict) else None


def prologue_open(state) -> bool:
    """A new game's prologue is under way: its steps follow the arrival scene (05 §1)."""
    return scene_state(state, "prologue") == "pending" and scene_state(state, "pro_02") == "done"


def autostart_story(state, content) -> None:
    """Story steps are never offered or declined. A step starts once its chapter is the current
    one and its `requires` are met. The prologue's steps start once it opens; a save whose
    prologue is done (finished, or skipped by a migrated save) has chapter one open."""
    story = _story(state)
    if scene_state(state, "prologue") == "done" and story.get("chapter", 0) == 0:
        story["chapter"] = 1
    current = story.get("chapter", 0)
    for quest_id, definition in content.quests.items():
        if definition.get("kind") != "story":
            continue
        part = story_part(quest_id)
        if part is None or type(current) is not int or current < part[0]:
            continue
        if part[0] == 0 and not prologue_open(state):
            continue
        progress = state.narrative.quest(quest_id)
        if progress is not None and progress.status == "available":
            accept_quest(state, content, quest_id)


def finish_story_step(state, quest_id: str) -> bool:
    """A chapter's last step, turned in, completes the chapter (chapter_finished reads this).
    The prologue's last step instead marks the prologue done, which opens chapter one."""
    part = story_part(quest_id)
    if part is None or part[1] != STORY_STEPS_PER_CHAPTER:
        return False
    chapter, _step = part
    story = state.v2.setdefault("story", {})
    if chapter == 0:
        state.set_scene_status("prologue", "done")
        if not (type(story.get("chapter")) is int and story["chapter"] >= 1):
            story["chapter"] = 1
        return True
    complete_chapter(state, chapter)
    return True


# B6: a lake's note, `mq_<lake>_5`, completes that lake's chapter, so every
# `requires {chapter_complete}` keeps working. The order is the story's (pacingstory.CHAPTER_LAKE).
NOTE_CHAPTERS = {"mq_briar_5": 1, "mq_cedar_5": 2, "mq_flathead_5": 3, "mq_crater_5": 4, "mq_nebula_5": 5}


def complete_chapter(state, chapter: int) -> None:
    story = state.v2.setdefault("story", {})
    completed = story.setdefault("completed_chapters", [])
    if chapter not in completed:
        completed.append(chapter)
    if not (type(story.get("chapter")) is int and story["chapter"] > chapter):
        story["chapter"] = chapter + 1


def claim_story_step(state, content, quest_id: str) -> bool:
    """Turn in a ready story step once: latch the claim, pay it, finish its chapter and start
    what follows, in one save (06 §3.3). A hail or a scene calls this; neither queues a letter."""
    from .botidentity import sync_story_rewards
    definition = content.quests.get(quest_id)
    if (definition is None or definition.get("kind") != "story"
            or not state.narrative.record_reward_claim(quest_id, state.game_minutes)):
        return False
    apply_reward(state, definition["reward"])
    if finish_story_step(state, quest_id):
        sync_story_rewards(state)  # the chapter's shell and collar beat (V1-17)
    autostart_story(state, content)
    return True


def story_focus(state, content, npc_id: str, *, progress_lines: bool = True) -> str | None:
    """The story step this cat has to say something about, in order: a ready turn-in to them;
    a talk step aimed at them that is under way; then any step of theirs under way (its progress),
    unless `progress_lines` is off."""
    talk = giver = None
    for quest_id, definition in content.quests.items():
        if definition.get("kind") != "story":
            continue
        progress = state.narrative.quests.get(quest_id)
        if progress is None:
            continue
        if progress.status == "ready" and definition.get("giver_id") == npc_id:
            return quest_id
        if progress.status != "active":
            continue
        if talk is None:
            step, _data = current_step(definition, progress)
            if step is not None and step.get("type") == "talk_to" and step.get("npc_id") == npc_id:
                talk = quest_id
        if giver is None and progress_lines and definition.get("giver_id") == npc_id:
            giver = quest_id
    return talk or giver


def legendary_recorded(state, legendary_id) -> bool:
    """A legendary's page holds a record. The V3 Guardian sighting counts as its record."""
    from .book import LEGENDARY_IDS
    if legendary_id not in LEGENDARY_IDS:
        return False
    if legendary_id == "whiskered_guardian" and state.narrative.guardian_seen:
        return True
    pages = state.v2.get("legendaries")
    page = pages.get(legendary_id) if isinstance(pages, dict) else None
    records = page.get("records") if isinstance(page, dict) else None
    return isinstance(records, list) and bool(records)


def book_goal_met(state, step: dict) -> bool:
    """N book entries at or above a stage: a goal on the book, checked as it grows."""
    from .book import book_stage
    wanted = BOOK_STAGE_ORDER.index(step["stage"])
    scope = step.get("species_ids") or LAKE_SPECIES_IDS.get(step.get("lake_id"), ())
    reached = 0
    for species_id in scope:
        record = state.journal.get(species_id)
        count = record.get("count", 0) if isinstance(record, dict) else 0
        if BOOK_STAGE_ORDER.index(book_stage(count)) >= wanted:
            reached += 1
    return reached >= step["count"]


def quest_status(state, quest_id: str) -> str:
    progress = state.narrative.quests.get(quest_id)
    return progress.status if progress is not None else "available"


def requirements_met(state, definition: dict) -> bool:
    """`requires`: a finished chapter, completed quests and an open route, all that are listed.
    `quest` is one id or a list (B6), and every quest in a list must be done."""
    from .fleet import chapter_finished
    requires = definition.get("requires") or {}
    needed = requires.get("quest", [])
    needed = needed if isinstance(needed, list) else [needed]
    return (("chapter_complete" not in requires or chapter_finished(state, requires["chapter_complete"]))
            and all(quest_status(state, quest_id) == "completed" for quest_id in needed)
            and ("travel_unlocked" not in requires or lakes.travel_unlocked(state, requires["travel_unlocked"])))


def chain(content, npc_id: str) -> list[str]:
    """A cat's quests with dialogue, in order: a host's errand, or a water-cat's A then B."""
    cat = content.cats.get(npc_id)
    if cat is not None:
        ids = cat["quests"]
    else:
        row = content.npcs.get(npc_id)
        ids = [row["quest_id"]] if row else []
    return [qid for qid in ids if "dialogue" in content.quests.get(qid, {})]


def quest_available(state, content, quest_id: str) -> bool:
    """On offer now. The V3 quests always are; quest B opens the game day after A is turned in."""
    definition = content.quests.get(quest_id)
    if definition is None or quest_status(state, quest_id) != "available":
        return False
    if "kind" not in definition:
        return True
    if not requirements_met(state, definition):
        return False
    if definition["kind"] == "b":
        cat = content.cats.get(definition["giver_id"], {})
        quests = cat.get("quests", [])
        before = quests[quests.index(quest_id) - 1] if quest_id in quests[1:] else None
        progress = state.narrative.quests.get(before) if before else None
        if progress is None or progress.status != "completed":
            return False
        if (progress.completed_game_minute is not None
                and game_day(progress.completed_game_minute) >= game_day(state.game_minutes)):
            return False
    return True


def current_quest(state, content, npc_id: str) -> str | None:
    """The quest a hail opens: the first not yet done, or the last done while the next isn't open.

    A cat's main and side quests (B6) may wait on other lakes' quests, so one that isn't open yet
    is passed over for a later one in the chain that is."""
    done = None
    for quest_id in chain(content, npc_id):
        status = quest_status(state, quest_id)
        if status == "completed":
            done = quest_id
        elif status in ("active", "ready") or quest_available(state, content, quest_id):
            return quest_id
        elif content.quests[quest_id].get("kind") not in TASK_KINDS:
            return done
    return done


def friendship(state, content, npc_id: str) -> str | None:
    """Stranger, Acquaintance (a first favor done) or Friend (every favor done), derived from the
    favors table, never stored (02 §11.5, B11). With only quests A and B, that is A then B."""
    cat = content.cats.get(npc_id)
    if cat is None or cat["role"] != "water":
        return None
    done, total = favors_done(state, content, npc_id)
    if not total:
        return None
    return "friend" if done == total else "acquaintance" if done else "stranger"


def accept_quest(state, content, quest_id: str) -> bool:
    """Accept an offered quest. Objectives count only from here on."""
    definition = content.quests.get(quest_id)
    if definition is None or ("kind" in definition and not quest_available(state, content, quest_id)):
        return False
    progress = state.narrative.quest(quest_id)
    if progress is None or progress.status != "available":
        return False
    progress.status = "active"
    progress.accepted_game_minute = state.game_minutes
    progress.declined = False
    if "kind" in definition:
        progress.progress = {"step": 0, "data": {}}
        gift = definition.get("on_accept")
        if gift and state.narrative.record_accept_claim(quest_id):
            apply_reward(state, gift, quest_id=quest_id, content=content)
        QuestManager(content).begin_step(state, quest_id)
    return True


def apply_reward(state, reward: dict, *, quest_id: str | None = None, content=None) -> None:
    """Credit every V1.0 reward kind (02 §12.1). The caller has already latched the claim.

    Quest items (B2) go in the satchel for `quest_id`."""
    from .botidentity import grant_shell, grant_tool
    from .data import BAIT_BY_ID
    v2 = state.v2
    cash = reward.get("cash", 0)
    if cash:
        state.money = round(state.money + cash, 2)
    for key, target in (("ripple_id", "ripples_v2"), ("keepsake_id", "keepsakes")):
        if reward.get(key):
            owned = v2.setdefault(target, [])
            if reward[key] not in owned:
                owned.append(reward[key])
    for key, target in (("recipes", "recipes"), ("dish_cards", "dishes_known"), ("unlocks", "unlocks")):
        owned = v2.setdefault(target, [])
        owned.extend(item for item in reward.get(key, ()) if item not in owned)
    for item_id, count in reward.get("items", {}).items():
        if item_id in BAIT_BY_ID:
            state.bait[item_id] = state.bait.get(item_id, 0) + count
        else:
            pantry = v2.setdefault("pantry", {})
            pantry[item_id] = pantry.get(item_id, 0) + count
    for shell_id in reward.get("shells", ()):
        grant_shell(state, shell_id)
    for tool_id in reward.get("tools", ()):
        grant_tool(state, tool_id)
    if reward.get("quest_items"):
        from . import satchel
        if content is None:
            from .content import load_content
            content = load_content()
        for item_id, count in reward["quest_items"].items():
            satchel.add(state, content, quest_id, item_id, count)
