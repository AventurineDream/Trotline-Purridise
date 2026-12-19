"""C2 moving neighbors: a cat's boat follows a path, comes along behind the boat, or races
alongside (B-MECHANICS C2, M12).

A `move_with` step names a lakes.json path and a mode. The task's cat (the giver when the task
names none) waits at the path's start until hailed, then:

- **follow** and **race**: the cat sets off along the path at CAT_SPEED, a gentle pace below the
  slowest boat's. It stops and waits whenever the Skipper falls more than WAIT_M behind, and
  says so once, in its own words. A follow ends when the cat reaches the end; a race ends when
  the Skipper does, and records who got there first (one cheerful line covers both).
- **lead**: the cat comes along LEAD_GAP_M behind the boat and catches up if left; it says
  once, in its own words, that it is falling behind. It ends when the cat reaches the path's end.

Nothing fails. A Skipper who sails HOME_M away from a cat under way (and isn't ahead of it on
the path) leaves it out of sight: the cat goes home to the path's start and waits there, pinned,
as after travel, a quit or a reload. Only the active task's cat moves, at most one on a lake:
the first such task in quest order. Everything here is runtime (`state.moving`), and the task's
saved data keeps only {"begun": true}, so the first hail after a restart says so
(bark.follow.restart).
"""

from __future__ import annotations

import math

from . import lakes
from .anchors import Anchor
from .barks import FILLS
from .boat import BOATS, ROWBOAT_ROW_SPEED

# Slower than every boat at its top speed under its own power, so any boat keeps up (C2).
SLOWEST_SPEED = min([ROWBOAT_ROW_SPEED] + [b.top_speed for b in BOATS.values() if b.top_speed > 0])
CAT_SPEED = round(0.75 * SLOWEST_SPEED, 2)  # m/s, real time
WAIT_M = 60.0       # the cat waits for a Skipper farther away than this
RESUME_M = 50.0     # and sets off again once the Skipper is this close (no flicker at 60 m)
LEAD_GAP_M = 15.0   # on lead, the cat keeps this far behind the boat
ARRIVE_M = 10.0     # within this of the path's end counts as there
# Out of sight (past the 170 m the software path draws): a finished cat goes home, and one under
# way that the Skipper has sailed away from goes back to its path's start (C2).
HOME_M = 200.0
TRAIL_M = 24.0      # the ribbon's length on the water, behind the cat along its path
TRAIL_STEP_M = 2.0  # spacing of the ribbon's points
# A cat with no boat of their own (Professor Astra-9 keeps to her station) borrows a plain one.
FALLBACK_BOAT = "dory"


def mover(definition: dict, progress) -> str | None:
    """Who moves for a quest's current step: the task's cat, else the giver."""
    from .quests import current_task
    task = current_task(definition, progress)
    return (task or {}).get("npc_id") or definition.get("giver_id")


def task_for(state, content, lake_id: str):
    """The one moving task on `lake_id` now, or None: (quest_id, step, data, npc_id).

    The first active `move_with` step in quest order whose path is on this lake. A step with
    `windows` opens only inside them; a run already under way keeps going past their end.
    """
    from .quests import _window_contains, current_step
    running = state.moving if isinstance(state.moving, dict) and state.moving.get("running") else None
    for quest_id, definition in content.quests.items():
        if "kind" not in definition:
            continue
        progress = state.narrative.quests.get(quest_id)
        if progress is None or progress.status != "active":
            continue
        step, data = current_step(definition, progress)
        if not step or step.get("type") != "move_with" or str(step.get("path_id")).partition(":")[0] != lake_id:
            continue
        under_way = running is not None and running.get("quest_id") == quest_id
        windows = step.get("windows")
        if windows and not under_way and not any(_window_contains(w, state.game_minutes) for w in windows):
            continue
        return quest_id, step, data, mover(definition, progress)
    return None


def _fresh(quest_id: str, step: dict, npc_id: str, lake_id: str) -> dict:
    points = [(float(x), float(z)) for x, z in lakes.path(step["path_id"])["points"]]
    (x0, z0), (x1, z1) = points[0], points[1]
    return {"quest_id": quest_id, "path": step["path_id"], "mode": step["mode"], "npc": npc_id,
            "lake": lake_id, "points": points, "seg": 1, "x": x0, "z": z0,
            "yaw": math.atan2(x1 - x0, z1 - z0), "running": False, "waiting": False, "done": False,
            "first": None}


def tick(state, world, content, dt: float) -> None:
    """Move the active task's cat for `dt` real seconds (the session calls this every frame)."""
    m = state.moving if isinstance(state.moving, dict) else None
    if m is not None and m.get("lake") != world.id:
        m = state.moving = None  # travel: the path starts over next time
    found = task_for(state, content, world.id)
    if m is not None and m.get("done"):
        if found is not None and found[0] != m["quest_id"]:
            m = state.moving = None  # the next moving task takes over
        elif math.hypot(state.x - m["x"], state.z - m["z"]) > HOME_M:
            state.moving = None  # out of sight: the cat goes home
            return
        else:
            return
    if found is None:
        state.moving = None
        return
    quest_id, step, data, npc_id = found
    if m is None or m["quest_id"] != quest_id or m["path"] != step["path_id"]:
        m = state.moving = _fresh(quest_id, step, npc_id, world.id)
    if m["running"] and math.hypot(state.x - m["x"], state.z - m["z"]) > HOME_M and not _ahead(state, m):
        # Sailed away: out of sight, the cat goes home and waits at the start (C2).
        state.moving = _fresh(quest_id, step, npc_id, world.id)
        return
    if m["running"]:
        _advance(state, content, m, dt)


def start(state, content, quest_id: str, data: dict) -> None:
    """The moving cat was hailed: set off (C2). A run that had begun before and was lost to a
    reload or travel says that it started over."""
    from .barks import say
    m = state.moving if isinstance(state.moving, dict) else None
    if m is None or m.get("quest_id") != quest_id or m.get("running") or m.get("done"):
        return
    if data.get("begun") is True:
        say(state, "bark.follow.restart", direct=True)
    data["begun"] = True
    m["running"] = True
    if m["mode"] == "race":
        say(state, "bark.race.start", direct=True)


def _wait_line(state, content, m: dict) -> None:
    """The cat's own wait line: the task's `wait`, or fill.wait. Bot says nothing beside it."""
    from .barks import say_line
    from .npcs import cast
    from .quests import current_task
    definition = content.quests.get(m["quest_id"]) or {}
    task = current_task(definition, state.narrative.quests.get(m["quest_id"])) or {}
    own = (task.get("lines") or {}).get("wait")
    line_id, value = (f"{task.get('id')}.wait", own) if own else ("fill.wait", FILLS["fill.wait"])
    say_line(state, line_id, cast().names.get(m["npc"], m["npc"]), value)


def progress_along(points, x: float, z: float) -> tuple[float, float]:
    """(metres along the path to the point on it nearest (x, z), metres off the path there)."""
    best, walked, along = None, 0.0, 0.0
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        dx, dz = bx - ax, bz - az
        length = math.hypot(dx, dz) or 1e-6
        t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / (length * length)))
        d = math.hypot(ax + dx * t - x, az + dz * t - z)
        if best is None or d < best:
            best, along = d, walked + length * t
        walked += length
    return along, best if best is not None else math.hypot(x - points[0][0], z - points[0][1])


def _step_along(m: dict, distance: float) -> bool:
    """Move the cat `distance` metres on along its path; True once it reaches the end."""
    points = m["points"]
    while distance > 0.0 and m["seg"] < len(points):
        tx, tz = points[m["seg"]]
        dx, dz = tx - m["x"], tz - m["z"]
        gap = math.hypot(dx, dz)
        if gap > 1e-6:
            m["yaw"] = math.atan2(dx, dz)
        if gap <= distance:
            m["x"], m["z"] = tx, tz
            distance -= gap
            m["seg"] += 1
        else:
            m["x"] += dx / gap * distance
            m["z"] += dz / gap * distance
            distance = 0.0
    return m["seg"] >= len(points)


def _advance(state, content, m: dict, dt: float) -> None:
    points = m["points"]
    end = points[-1]
    gap = math.hypot(state.x - m["x"], state.z - m["z"])
    far = gap > (RESUME_M if m["waiting"] else WAIT_M)
    if m["mode"] == "lead":
        # Come along behind the boat, a little way back, and catch up if left; once the boat
        # is at the end, come on in to it.
        tx = state.x - math.sin(state.yaw) * LEAD_GAP_M
        tz = state.z - math.cos(state.yaw) * LEAD_GAP_M
        if math.hypot(state.x - end[0], state.z - end[1]) <= LEAD_GAP_M + ARRIVE_M:
            tx, tz = end
        dx, dz = tx - m["x"], tz - m["z"]
        d = math.hypot(dx, dz)
        if d > 1.0:
            move = min(d, CAT_SPEED * dt)
            m["x"] += dx / d * move
            m["z"] += dz / d * move
            m["yaw"] = math.atan2(dx, dz)
        _waiting(state, content, m, far)
        if math.hypot(m["x"] - end[0], m["z"] - end[1]) <= ARRIVE_M:
            _finish(state, m)
        return
    ahead = _ahead(state, m)
    if m["mode"] == "race" and math.hypot(state.x - end[0], state.z - end[1]) <= ARRIVE_M:
        m["first"] = m["first"] or "skipper"
        _finish(state, m)
        return
    if far and not ahead:
        _waiting(state, content, m, True)
        return
    _waiting(state, content, m, False)
    if m["seg"] < len(points) and _step_along(m, CAT_SPEED * dt):
        m["first"] = m["first"] or "cat"
        if m["mode"] == "follow":
            _finish(state, m)


def _ahead(state, m: dict) -> bool:
    """Whether the Skipper is on the way and further along the path than the cat; anywhere
    else off the path counts as behind."""
    along, off = progress_along(m["points"], state.x, state.z)
    return off <= WAIT_M and along > progress_along(m["points"], m["x"], m["z"])[0]


def _waiting(state, content, m: dict, now: bool) -> None:
    if now and not m["waiting"]:
        _wait_line(state, content, m)
    m["waiting"] = now


def _finish(state, m: dict) -> None:
    m["running"], m["done"], m["waiting"] = False, True, False
    state.emit_quest_event({"type": "move.arrived", "npc_id": m["npc"], "path_id": m["path"],
                            "lake_id": m["lake"], "first": m["first"], "game_minute": state.game_minutes})


# --- presence and drawing ---------------------------------------------------------------------

def key(state):
    """What the cast refresh needs to know: which cat is out on a path now (npcs.schedule_key)."""
    m = state.moving if isinstance(state.moving, dict) else None
    return None if m is None else (m["npc"], m["path"], m["done"])


def anchor(state, world) -> tuple[str, Anchor] | None:
    """The moving cat and a water anchor where its boat is placed: the path's start."""
    m = state.moving if isinstance(state.moving, dict) else None
    if m is None or m.get("lake") != world.id:
        return None
    x, z = m["points"][0]
    return m["npc"], Anchor(f"{world.id}:path:{m['path'].partition(':')[2]}", "", "", x, z, "water")


def npc_xy(state, npc) -> tuple[float, float]:
    """Where a present cat is now: the moving one at its boat, the rest at their anchors."""
    m = state.moving if isinstance(state.moving, dict) else None
    if m is not None and npc.id == m["npc"] and npc.anchor.lake_id == m["lake"]:
        return m["x"], m["z"]
    return npc.anchor.x, npc.anchor.z


def pose_actors(state, actors) -> None:
    """Put the moving cat's actor (boat and seat) where the run has it, this frame."""
    m = state.moving if isinstance(state.moving, dict) else None
    if m is None:
        return
    for actor in actors:
        if actor.npc_id == m["npc"]:
            actor.pose_to(m["x"], m["z"], m["yaw"])


def ribbon_points(state) -> list[tuple[float, float]]:
    """The ribbon on the water: behind the cat on follow and race, ahead of it (toward the boat)
    on lead. Empty unless a run is under way."""
    m = state.moving if isinstance(state.moving, dict) else None
    if m is None or not m["running"]:
        return []
    if m["mode"] == "lead":
        dx, dz = state.x - m["x"], state.z - m["z"]
        d = math.hypot(dx, dz)
        length = min(TRAIL_M, max(0.0, d - 6.0))
        n = int(length / TRAIL_STEP_M)
        return [(m["x"] + dx / d * i * TRAIL_STEP_M, m["z"] + dz / d * i * TRAIL_STEP_M)
                for i in range(n + 1)] if d > 1e-6 and n >= 1 else []
    return _behind(m, TRAIL_M)


def _behind(m: dict, span: float) -> list[tuple[float, float]]:
    """Points every TRAIL_STEP_M back along the path from the cat, up to `span`, tail first."""
    points = m["points"]
    back = [(m["x"], m["z"])] + [points[i] for i in range(min(m["seg"], len(points)) - 1, -1, -1)]
    out, walked, mark = [back[0]], 0.0, TRAIL_STEP_M
    for (ax, az), (bx, bz) in zip(back, back[1:]):
        d = math.hypot(bx - ax, bz - az)
        while d > 1e-9 and mark <= min(span, walked + d) + 1e-9:
            t = (mark - walked) / d
            out.append((ax + (bx - ax) * t, az + (bz - az) * t))
            mark += TRAIL_STEP_M
        walked += d
        if walked >= span:
            break
    return out[::-1] if len(out) >= 2 else []


RIBBON_HALF_W = 0.35  # a soft line on the water, not a road
RIBBON_Y = 0.05
RIBBON_COLOR = (0.92, 0.80, 0.50)
RIBBON_CLEAR_M = 7.0  # none of it within this of the Skipper's boat, so it never runs under the hull


def ribbon_faces(state) -> list:
    """The ribbon as flat quads a little over the water, fading toward its tail (ambient.faces)."""
    import numpy as np
    from .world import Face
    points = ribbon_points(state)
    faces = []
    up = np.array([0.0, 1.0, 0.0], np.float32)
    count = len(points) - 1
    for i, ((ax, az), (bx, bz)) in enumerate(zip(points, points[1:])):
        dx, dz = bx - ax, bz - az
        d = math.hypot(dx, dz)
        if d < 1e-6 or min(math.hypot(ax - state.x, az - state.z), math.hypot(bx - state.x, bz - state.z)) < RIBBON_CLEAR_M:
            continue
        # The tail fades: the end at the cat (follow) or at the cat's side (lead) is strongest.
        strength = (i + 1) / count if state.moving["mode"] != "lead" else 1.0 - i / max(1, count)
        half = RIBBON_HALF_W * (0.45 + 0.55 * strength)
        nx, nz = -dz / d * half, dx / d * half
        pts = np.array([[ax - nx, RIBBON_Y, az - nz], [ax + nx, RIBBON_Y, az + nz],
                        [bx + nx, RIBBON_Y, bz + nz], [bx - nx, RIBBON_Y, bz - nz]], np.float32)
        faces.append(Face(pts, up, np.array(RIBBON_COLOR, np.float32) * (0.45 + 0.4 * strength), "world", 0.45))
    return faces


def keep_up_target(state) -> tuple[float, float] | None:
    """Where the edge arrow points: the moving cat, while a run is under way."""
    m = state.moving if isinstance(state.moving, dict) else None
    return (m["x"], m["z"]) if m is not None and m["running"] else None


def draw_keep_up(painter, frame, state, camera) -> tuple | None:
    """C2's "Keep up" arrow, pinned to the screen edge while the moving cat is off screen.

    No timer and no distance: only the way to turn. Returns (x, y) drawn, for tests."""
    from .objectivemarker import GOLD, _arrow, edge_point, edge_side, screen_place
    from .uistrings import ui_text
    target = keep_up_target(state)
    if target is None or camera is None or not hasattr(camera, "world_to_cam"):
        return None
    h, w = frame.shape[:2]
    _sx, _sy, on_screen, direction = screen_place(camera, target[0], 2.0, target[1], w, h)
    if on_screen:
        return None
    size = max(7, min(14, h // 60))
    side = edge_side(direction)
    x, y = edge_point(direction, w, h, slot=0)
    y = min(h * 0.6, y + size * 6)  # under the objective marker's first pin
    # As the objective marker's pins: the arrow points out past the edge, the way to turn.
    _arrow(frame, x, y, (float(side), 0.0), size, GOLD)
    label = ui_text("ui.follow.keep_up")
    text_size = painter._size(frame, "small")
    width = painter._measure(label, text_size)
    tx = x - width - size * 2 if side > 0 else x + size * 2
    painter._text(frame, label, int(tx), int(y - painter.cell(text_size)[1] / 2), text_size, GOLD, family="sans")
    return x, y
