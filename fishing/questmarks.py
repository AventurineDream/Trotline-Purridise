"""Where the accepted quests send the Skipper: marks on the chart and over the water.

Every step names its places by reference: waypoints and areas from lakes.json, zones, a cat,
the landing. `marks` turns the current step of each accepted quest into points on the lake
the boat is on, each with its own done state from the quest's progress, so a scouted reed
mark or a passed buoy reads as finished while the rest still call. Ordered runs (the buoy
courses) number their marks and flag the next one.

Nothing here changes a quest. The chart (ui.py), the marker over the water and Bot's
scouting (bot.py) all read these marks, so the three always agree with the quest engine.

A zone has no single point, so a zone mark stands on its charted anchor (the spot the cats
and the fishing guide use), else on the zone's chart badge, else on the nearest open water
inside the zone: always on water the boat can reach.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from .lakes import place

# A zone mark has no edge of its own; this is the radius its ring is drawn and counted with.
ZONE_MARK_RADIUS = 0.0
# Steps whose place is a single zone, and the key that names it.
_ZONE_STEPS = ("catch_species", "fish_livewell", "line_check", "line_scout", "line_scout_check",
               "anchor_idle", "catnap", "travel_distance", "tool_use", "settle", "scout_report",
               "wait_weather", "line_set", "sketch")
# Settle In counts within this place, not anywhere in its zone (story.settle_near).
SETTLE_PLACE = "nebula:calm_reflection"


@dataclass(frozen=True)
class Mark:
    """One place a quest step asks for.

    Attributes:
        quest_id: The quest the mark belongs to.
        title: The quest's title, for the chart key.
        lake_id: The lake the place is on.
        x, z: The place's point in world metres.
        radius: How near counts, in metres (a waypoint or area's own radius); 0 for a zone
            or a cat, which the chart draws as a point.
        label: The place's name: "Reed edge 1", "Lily cove", "Pip & Pebble".
        kind: "waypoint", "area", "zone", "cat" or "landing".
        done: This place's part of the step is finished.
        next: The place to go to now: the next of an ordered run, or any unfinished place.
        order: The 1-based place in an ordered run; 0 when the order doesn't matter.
        scout: Bot scouts here (a scout_report step), so sending him should head for it.
        inner_radius: For a ring-shaped area ("anywhere near the landing"), the radius of the
            hole in its middle, else 0. A ring surrounds its centre rather than marking a spot:
            its centre is not even in it, so nothing should point at the centre.
    """

    quest_id: str
    title: str
    lake_id: str
    x: float
    z: float
    radius: float
    label: str
    kind: str
    done: bool = False
    next: bool = True
    order: int = 0
    scout: bool = False
    inner_radius: float = 0.0

    @property
    def around(self) -> bool:
        """A ring of water around its centre (somewhere near), not a place to go to."""
        return self.inner_radius > 0.0


def _steps(definition: dict) -> list:
    objective = definition.get("objective")
    return objective if isinstance(objective, list) else [objective]


def _current(definition: dict, progress) -> tuple[dict | None, dict]:
    """(step, its own progress data) for a V1.0 quest, or (objective, progress) for a V3 one."""
    if "kind" in definition:
        from .quests import current_step
        return current_step(definition, progress)
    data = progress.progress if isinstance(progress.progress, dict) else {}
    return definition.get("objective"), data


def _lake(ref) -> str | None:
    return ref.split(":", 1)[0] if isinstance(ref, str) and ":" in ref else None


def zone_point(world, zone: str) -> tuple[float, float] | None:
    """A reachable point that stands for `zone` on `world`, or None if the lake has none.

    The charted anchor wins, then the zone's chart badge, then the nearest navigable point
    inside the zone. Results are kept on the world, which never changes once built.
    """
    cache = world.__dict__.setdefault("_quest_zone_points", {})
    if zone in cache:
        return cache[zone]
    point = None
    if zone == "landing":
        point = _landing_point(world)
    anchor = world.anchors.get(f"{world.id}:{zone}") if point is None else None
    if anchor is not None and world.navigable(anchor.x, anchor.z):
        point = (float(anchor.x), float(anchor.z))
    if point is None:
        chain = [(cx, cz) for name, cx, cz, _r in world.zones if name == zone]
        if chain:
            cx, cz = chain[len(chain) // 2]
            if world.zone_at(cx, cz) == zone and world.navigable(cx, cz):
                point = (float(cx), float(cz))
        point = point or _nearest_in_zone(world, zone, *(chain[len(chain) // 2] if chain else world.dock))
    cache[zone] = point
    return point


def _landing_point(world) -> tuple[float, float]:
    anchor = world.anchors.get(f"{world.id}:landing")
    if anchor is not None:
        return float(anchor.x), float(anchor.z)
    return float(world.dock[0]), float(world.dock[1])


def _nearest_in_zone(world, zone, x, z, step=6.0) -> tuple[float, float] | None:
    from .world import ZONE_ORDER
    if zone not in ZONE_ORDER:
        return None
    x0, z0, x1, z1 = world.bounds
    xs, zs = np.meshgrid(np.arange(x0, x1, step), np.arange(z0, z1, step))
    inside = (np.asarray(world.zone_ids(xs, zs)) == ZONE_ORDER.index(zone))
    inside &= np.asarray(world.navigable_mask(xs, zs), bool)
    if not inside.any():
        return None
    d = np.where(inside, (xs - x) ** 2 + (zs - z) ** 2, np.inf)
    i = np.unravel_index(int(np.argmin(d)), d.shape)
    return float(xs[i]), float(zs[i])


def _cat_point(state, world, npc_id):
    from .moving import npc_xy
    for npc in getattr(state, "npcs", ()):
        if npc.id == npc_id and npc.anchor.lake_id == world.id:
            x, z = npc_xy(state, npc)  # C2: a moving cat where its boat is now
            return float(x), float(z)
    return None


def _hit(data: dict, target: int, windows) -> bool:
    hits = data.get("hits")
    hits = hits if isinstance(hits, list) else []
    return all(f"{target}:{w}" in hits for w in range(len(windows or [None])))


def _sequence_index(step: dict, data: dict, v3: bool) -> int:
    if v3:
        index = data.get("sequence_index", 0)
        return index if type(index) is int else 0
    indexes = data.get("sequence_by_window")
    if not isinstance(indexes, list) or not indexes:
        return 0
    targets = step.get("waypoint_ids") or step.get("zone_ids") or []
    # With windows each window needs its own pass: follow the first one not yet finished.
    for index in indexes:
        if type(index) is int and index < len(targets):
            return index
    return len(targets)


def _ref_mark(world, ref: str, reveal: str | None = None, **fields) -> Mark | None:
    """A mark for a waypoint, area or zone reference on `world`, or None if it is elsewhere.

    `reveal` is the label for a hidden riddle spot Bot has marked (C3, hint 3)."""
    if _lake(ref) != world.id:
        return None
    found = place(ref)
    if found is not None and found[1].get("hidden") and reveal is None:
        # A riddle spot (C3) is real but unmarked: the chart doesn't give it away.
        return None
    if found is not None:
        kind, row = found
        if reveal is not None:
            row = {**row, "name": reveal}
        inner = 0.0
        if "x" in row:
            x, z = float(row["x"]), float(row["z"])
            radius = float(row.get("r", 0.0))
            inner = float(row.get("inner_r", 0.0))
        else:
            pts = row["points"]
            x, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            radius = max(math.hypot(p[0] - x, p[1] - z) for p in pts)
        return Mark(x=x, z=z, radius=radius, label=row.get("name", ref), kind=kind,
                    inner_radius=inner, **fields)
    zone = ref.split(":", 1)[1]
    point = zone_point(world, zone)
    if point is None:
        return None
    label = world.landing if zone == "landing" else world.zone_name(zone)
    return Mark(x=point[0], z=point[1], radius=ZONE_MARK_RADIUS, label=label,
                kind="landing" if zone == "landing" else "zone", **fields)


def _step_marks(state, world, content, quest_id, title, step, data, v3) -> list[Mark]:
    kind = step.get("type")
    base = dict(quest_id=quest_id, title=title, lake_id=world.id)
    marks: list[Mark] = []

    def add(ref, **fields):
        mark = _ref_mark(world, ref, **base, **fields)
        if mark is not None:
            marks.append(mark)

    if kind in ("talk_to", "show_fish"):
        asked = data.get("asked") if isinstance(data.get("asked"), list) else []
        # An ask-around (B10) marks each listed cat here who hasn't been asked yet.
        for npc_id in [step["npc_id"]] if "npc_id" in step else [n for n in step.get("npc_ids", ()) if n not in asked]:
            point = _cat_point(state, world, npc_id)
            if point is not None:
                marks.append(Mark(x=point[0], z=point[1], radius=0.0, label=content.name(npc_id),
                                  kind="cat", **base))
        return marks
    if kind == "attend_event":
        if step.get("lake_id") == world.id:
            add(f"{world.id}:landing")
        return marks
    if kind in ("visit_zones", "visit_sequence", "scout_report") and (
            step.get("waypoint_ids") or step.get("zone_ids")):
        refs = step.get("waypoint_ids") or step.get("zone_ids")
        ordered = kind == "visit_sequence"
        index = _sequence_index(step, data, v3) if ordered else 0
        visited = data.get("visited_zones") if v3 else None
        for t, ref in enumerate(refs):
            if ordered:
                done, nxt = t < index, t == index
            elif isinstance(visited, list):
                done = ref in visited
                nxt = not done
            else:
                done = _hit(data, t, step.get("windows"))
                nxt = not done
            add(ref, done=done, next=nxt, order=t + 1 if ordered else 0, scout=kind == "scout_report")
        return marks
    if kind == "move_with":
        # C2: the cat to hail at the path's start, and to keep with on the way.
        m = state.moving if isinstance(getattr(state, "moving", None), dict) else None
        if m is not None and m.get("quest_id") == quest_id and not m.get("done"):
            if m.get("running") and m.get("mode") == "lead":
                # On lead the cat comes along behind: the way to go is the path's end.
                from .moving import ARRIVE_M
                x, z = m["points"][-1]
                marks.append(Mark(x=float(x), z=float(z), radius=ARRIVE_M, label=title, kind="waypoint",
                                  next=True, **base))
                return marks
            point = _cat_point(state, world, m["npc"])
            if point is not None:
                marks.append(Mark(x=point[0], z=point[1], radius=0.0, label=content.name(m["npc"]),
                                  kind="cat", **base))
        return marks
    if kind == "riddle":
        # C3: the spot being looked for goes on the chart only once Bot's last hint marks it.
        from .riddles import marked_spot
        ref = marked_spot(step, data)
        if ref is not None:
            add(ref, reveal=title, next=True)
        return marks
    if kind == "place":
        # B4: each mark to set the item at; a set mark reads as done.
        done = data.get("placed") if isinstance(data.get("placed"), list) else []
        for ref in step.get("waypoint_ids", ()):
            add(ref, done=ref in done, next=ref not in done)
        return marks
    if kind == "settle":
        add(SETTLE_PLACE)
        return marks
    if kind == "wait_weather" and step.get("area_ids"):
        for ref in step["area_ids"]:
            add(ref)
        return marks
    if kind in _ZONE_STEPS or kind == "release_fish":
        ref = step.get("area_id") or step.get("waypoint_id") or step.get("zone_id")
        if ref is not None:
            add(ref, scout=kind == "scout_report")
        for ref in step.get("zone_ids", ()):
            add(ref)
    return marks


def _ready_marks(state, world, content, quest_id, title, definition) -> list[Mark]:
    """A finished quest goes back to the cat who takes it in (its giver, or `turn_in_npc`, B6). A
    V1.0 quest can also be handed in at the landing; a main or side quest can't."""
    from .quests import turn_in_npc
    recipient = turn_in_npc(definition)
    base = dict(quest_id=quest_id, title=title, lake_id=world.id)
    point = _cat_point(state, world, recipient) if recipient else None
    if point is not None:
        return [Mark(x=point[0], z=point[1], radius=0.0, label=content.name(recipient), kind="cat", **base)]
    if "tasks" not in definition and definition.get("lake_id") == world.id:
        mark = _ref_mark(world, f"{world.id}:landing", **base)
        return [mark] if mark is not None else []
    return []


def quest_order(state, content) -> tuple:
    """Accepted quests in the journal's order, which is the HUD tracker's order too."""
    from .ui import journal_quest_ids
    return journal_quest_ids(state, content)


def marks(state, world, content) -> list[Mark]:
    """Every accepted quest's marks on `world`, in journal order.

    Args:
        state: The sim State (its narrative progress and the cats out on the water).
        world: The World the boat is on; marks on other lakes are left out.
        content: The narrative content (load_content()).

    Returns:
        Marks for each active quest's current step and each ready quest's turn-in.
    """
    out: list[Mark] = []
    for quest_id in quest_order(state, content):
        definition = content.quests.get(quest_id)
        progress = state.narrative.quests.get(quest_id)
        if definition is None or progress is None:
            continue
        title = definition.get("title", quest_id)
        if progress.status == "ready":
            out.extend(_ready_marks(state, world, content, quest_id, title, definition))
            continue
        if progress.status != "active":
            continue
        step, data = _current(definition, progress)
        if isinstance(step, dict):
            out.extend(_step_marks(state, world, content, quest_id, title, step,
                                   data if isinstance(data, dict) else {}, "kind" not in definition))
    return out


def tracked_quest_id(state, content) -> str | None:
    """The quest the HUD tracks: the first accepted, unfinished quest for this lake."""
    for quest_id in quest_order(state, content):
        quest = content.quests.get(quest_id)
        progress = state.narrative.quests.get(quest_id)
        if (quest is not None and progress is not None and progress.status in ("active", "ready")
                and quest.get("lake_id") == state.lake_id):
            return quest_id
    return None


def scout_targets(state, world, content) -> list[Mark]:
    """Unfinished places Bot is asked to scout on this lake, nearest first."""
    pending = [m for m in marks(state, world, content) if m.scout and not m.done]
    return sorted(pending, key=lambda m: math.hypot(m.x - state.x, m.z - state.z))


def _ref_name(ref: str) -> str:
    found = place(ref)
    if found is not None:
        return found[1].get("name", ref)
    from .world import zone_label
    lake, zone = ref.split(":", 1)
    return zone_label(zone, lake)


def place_progress(definition: dict, progress) -> str | None:
    """How far a many-place step has got, for the HUD and the journal, or None.

    "1 of 3 scouted", "2 of 3 visited", or for an ordered run "Next: Practice buoy 2
    (2 of 4)". Reads the same progress the quest engine keeps, so it never runs ahead of it.
    """
    if progress.status != "active":
        return None
    step, data = _current(definition, progress)
    if not isinstance(step, dict):
        return None
    data = data if isinstance(data, dict) else {}
    refs = step.get("waypoint_ids") or step.get("zone_ids") or step.get("area_ids") or []
    kind = step.get("type")
    v3 = "kind" not in definition
    if len(refs) < 2 or kind not in ("scout_report", "visit_zones", "visit_sequence"):
        return None
    if kind == "visit_sequence":
        index = _sequence_index(step, data, v3)
        if index >= len(refs):
            return None
        return f"Next: {_ref_name(refs[index])} ({index + 1} of {len(refs)})"
    visited = data.get("visited_zones") if v3 else None
    if isinstance(visited, list):
        done = sum(ref in visited for ref in refs)
    else:
        done = sum(_hit(data, t, step.get("windows")) for t in range(len(refs)))
    verb = "scouted" if kind == "scout_report" else "visited"
    return f"{done} of {len(refs)} {verb}"
