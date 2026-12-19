"""The quest audit (B-MECHANICS §4) and the script rules (05 §0) over the shipped content.

The content validator checks each row on its own when the game loads. This module checks what
only shows across rows, or needs the lakes' geometry, so it is never run at import: the tests run
it, and so does `python -m fishing.content`.

- **No soft-locks.** Every task can be finished from any save, at any boat, within 3 game days:
  1. every waypoint, area and path a step names is in water;
  2. every `weather` a step waits for has a planner guarantee (a daily reservation);
  3. every bait a step needs is granted earlier in the quest, or sold (or cooked from what is
     sold) at that lake or an earlier one;
  4. every cat a quest pins (a task's cat, the turn-in cat, a `talk_to`) is in that lake's cast.
- **Gift order (D13).** A Keepsake given by a quest's line is the cat's last favor by quest order.
- **Script rules (05 §0).** At most 140 characters a bubble and 3 bubbles a node, only the six
  placeholders and never one at the start of a sentence, a journal line for every task, and the
  UI limits. Seven existing lines Aven kept as they are (D8) are allowed by id.

`strings()` lists every string with the ids `dialogue-strings.tsv` uses: `dlg.<node>.<k>` for the
k-th bubble of a node (`.f` and `.u` for a fact line and its twin), `obj.<quest>.t<k>` for a task's
journal line and `ui.*` for the interface.
"""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache

from .content import CONTENT_V2_PATH, LINE_PLACEHOLDERS, QUEST_LINE_STAGES, TASK_LINE_STAGES, TASK_KINDS

LAKE_ORDER = ("briar", "cedar", "flathead", "crater", "nebula")
BUBBLE_CHARS = 140
NODE_BUBBLES = 3
# D8: existing approved lines Aven kept although they break a rule. Nothing else is allowed.
D8_KEPT = frozenset({"dlg.pro_01.3", "story_c1_end", "story_c2_end", "story_c3_end", "story_c4_end",
                     "dlg.story_c4_end.2", "dlg.nyx.clue.1"})
TSV_COLUMNS = ("id", "file", "speaker", "status", "chars", "placeholders", "text")
_SENTENCE_START = re.compile(r"(^|[.!?…]\s+|^\(.*?\)\s*)\{")
_PLACEHOLDER = re.compile(r"\{([^{}]*)\}")


def _lake_rank(lake):
    return LAKE_ORDER.index(lake) if lake in LAKE_ORDER else len(LAKE_ORDER)


def _steps(objective):
    if isinstance(objective, list):
        return [step for step in objective if isinstance(step, dict)]
    return [objective] if isinstance(objective, dict) else []


def _tasks(qid, definition):
    """(task id, task) in order; a quest without tasks is one task (B6)."""
    if "tasks" in definition:
        return [(task.get("id", f"{qid}.t{k}"), task) for k, task in enumerate(definition["tasks"], 1)]
    return [(f"{qid}.t1", {"objective": definition.get("objective"), "npc_id": definition.get("giver_id")})]


def _step_lake(step, default):
    for key in ("lake_id", "zone_id", "area_id", "waypoint_id"):
        value = step.get(key)
        if isinstance(value, str):
            return value.partition(":")[0]
    for key in ("zone_ids", "area_ids", "waypoint_ids"):
        values = step.get(key)
        if isinstance(values, list) and values and isinstance(values[0], str):
            return values[0].partition(":")[0]
    return default


# --- 1. Places are in water -------------------------------------------------------------------

@lru_cache(maxsize=None)
def _world(lake):
    from .world import World
    return World(lake)


def _samples(row):
    """Points inside a place: a waypoint's own point; across an area, its centre and two rings."""
    if "points" in row:
        points = row["points"]
        cx = sum(p[0] for p in points) / len(points)
        cz = sum(p[1] for p in points) / len(points)
        return [(cx, cz)] + [((cx + x) / 2, (cz + z) / 2) for x, z in points]
    x, z, r = row["x"], row["z"], row.get("r", 0.0)
    inner = row.get("inner_r", 0.0)
    out = [(x, z)] if inner <= 0 else []
    for radius in ((inner + r) / 2, inner + 0.9 * (r - inner)):
        out += [(x + radius * math.cos(a * math.pi / 4), z + radius * math.sin(a * math.pi / 4)) for a in range(8)]
    return out


def _in_water(world, kind, row):
    if kind == "waypoint":
        return bool(world.depth(row["x"], row["z"]) > 0)
    if kind == "path":
        return all(world.navigable(x, z) for x, z in path_samples(row))
    return any(bool(world.depth(x, z) > 0) for x, z in _samples(row))


def path_samples(row, step=4.0):
    """Points along every segment of a path, `step` metres apart, ends included (C2)."""
    out = []
    points = row["points"]
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        n = max(1, math.ceil(math.hypot(x1 - x0, z1 - z0) / step))
        out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    return out + [tuple(points[-1])]


def water_problems(quests, place=None, world=None, path=None) -> list[str]:
    """Check 1: every waypoint, area and path a step names exists and is in water; a path's
    every segment stays on water the boat can sail (B §4, C2)."""
    if place is None:
        from .lakes import place
    if path is None:
        from .lakes import path
    world = world or _world
    problems = []
    for qid, definition in quests.items():
        for task_id, task in _tasks(qid, definition):
            for step in _steps(task.get("objective")):
                refs = list(step.get("waypoint_ids") or []) + list(step.get("area_ids") or [])
                refs += [step[key] for key in ("area_id", "waypoint_id") if key in step]
                for ref in refs:
                    found = place(ref)
                    if found is None:
                        problems.append(f"{task_id}: {ref} is not a place")
                    elif not _in_water(world(ref.partition(":")[0]), *found):
                        problems.append(f"{task_id}: {ref} is not in water")
                if "path_id" in step:
                    ref = step["path_id"]
                    row = path(ref)
                    if row is None:
                        problems.append(f"{task_id}: {ref} is not a path")
                    elif not _in_water(world(ref.partition(":")[0]), "path", row):
                        problems.append(f"{task_id}: {ref} leaves open water")
    return problems


# --- 2. Weather has a planner guarantee ---------------------------------------------------------

def _clock_minutes(start, end) -> set:
    """The clock minutes of a window [start, end), which may run past midnight."""
    return set(range(start, end)) if start < end else set(range(start, 1440)) | set(range(0, end))


def _guaranteed(reservations, lake, weather, then=None, windows=None):
    """A daily reservation on `lake` that brings `weather` within any 3 game days (a slot of up
    to three weathers takes turns, calendar._rotated) and, with `windows`, inside one of them;
    with `then`, one that is always `then` starting the hour it ends, so the change itself
    comes every day."""
    wanted = set().union(*(_clock_minutes(*window) for window in windows)) if windows else None
    for row in reservations:
        if row.lake != lake or weather not in row.weathers or len(row.weathers) > 3:
            continue
        if wanted is not None and not wanted & _clock_minutes(row.start_hour * 60, row.end_hour * 60 % 1440 or 1440):
            continue
        if then is None:
            return True
        if len(row.weathers) == 1 and any(other.lake == lake and tuple(other.weathers) == (then,)
                                          and other.start_hour % 24 == row.end_hour % 24 for other in reservations):
            return True
    return False


def weather_problems(quests, reservations=None) -> list[str]:
    """Check 2: every weather a step waits for comes round within 3 game days, whatever the seed:
    a wait for a weather, or for one weather turning to another, and an observe step's weather
    inside its windows (B5)."""
    if reservations is None:
        from .data import WEATHER_RESERVATIONS as reservations
    problems = []
    for qid, definition in quests.items():
        for task_id, task in _tasks(qid, definition):
            for step in _steps(task.get("objective")):
                if "weather" not in step:
                    continue
                lake = _step_lake(step, definition.get("lake_id"))
                states = step["weather"] if isinstance(step["weather"], list) else [step["weather"]]
                windows = step.get("windows") if step.get("type") == "anchor_idle" else None
                if not any(_guaranteed(reservations, lake, state, step.get("then_weather"), windows)
                           for state in states):
                    change = " or ".join(map(str, states)) + (
                        f" then {step['then_weather']}" if "then_weather" in step else "")
                    problems.append(f"{task_id}: {change} on {lake} has no planner guarantee")
    return problems


# --- 3. Consumed items can be had ---------------------------------------------------------------

def _ancestors(quests, cats):
    """Every quest that must be done before each quest: `requires.quest`, and quest A before B."""
    parents = {}
    for qid, definition in quests.items():
        needed = (definition.get("requires") or {}).get("quest", [])
        needed = list(needed) if isinstance(needed, list) else [needed]
        if definition.get("kind") == "b":
            roster = (cats.get(definition.get("giver_id")) or {}).get("quests", [])
            if qid in roster[1:]:
                needed.append(roster[roster.index(qid) - 1])
        parents[qid] = [parent for parent in needed if parent in quests]
    memo = {}

    def walk(qid, seen=()):
        if qid not in memo:
            out = set()
            for parent in parents.get(qid, ()):
                if parent not in seen:
                    out |= {parent} | walk(parent, seen + (qid,))
            memo[qid] = out
        return memo[qid]
    return {qid: walk(qid) for qid in quests}


def _rewards(definition):
    rewards = [definition.get("on_accept") or {}]
    return rewards + [task.get("reward") or {} for _task_id, task in _tasks(definition.get("id"), definition)]


def item_problems(quests, cats, baits=None, recipes=None, pantry=None, items=None) -> list[str]:
    """Check 3: a step's bait is sold (or cooked from what is sold) at that lake or an earlier one,
    or the quest hands it over before the step. A quest item (B2) a step hands over or places is
    granted earlier in the same quest, or cooked at the stove when it's wanted."""
    if baits is None:
        from .data import BAIT_BY_ID as baits
    if recipes is None:
        from .data import BAIT_RECIPES as recipes
    if pantry is None:
        from .data import PANTRY as pantry
    ancestors = _ancestors(quests, cats)
    taught = {qid: set((definition.get("reward") or {}).get("recipes") or ())
              | {r for reward in _rewards(definition) for r in reward.get("recipes") or ()}
              for qid, definition in quests.items()}

    def sold(bait_id, lake, known, depth=0):
        bait = baits.get(bait_id)
        if bait is None or depth > 3:
            return False
        if "all" in bait.sold_at or any(_lake_rank(where) <= _lake_rank(lake) for where in bait.sold_at):
            return True
        recipe = recipes.get(bait_id)
        if recipe is None:
            return False
        teller = (cats.get(recipe.teller) or {}).get("lake_id")
        item = pantry.get(recipe.ingredient)
        return ((bait_id in known or teller is None or _lake_rank(teller) <= _lake_rank(lake))
                and item is not None and (item.lake == "all" or _lake_rank(item.lake) <= _lake_rank(lake))
                and all(sold(parent, lake, known, depth + 1) for parent in recipe.parents))

    problems = []
    for qid, definition in quests.items():
        granted = set(((definition.get("on_accept") or {}).get("items") or {}))
        known = set().union(*(taught[a] for a in ancestors[qid])) if ancestors[qid] else set()
        for task_id, task in _tasks(qid, definition):
            for step in _steps(task.get("objective")):
                bait_id = step.get("bait_id")
                lake = _step_lake(step, definition.get("lake_id"))
                if bait_id is not None and bait_id not in granted and not sold(bait_id, lake, known):
                    problems.append(f"{task_id}: {bait_id} is not sold on {lake} or before it, "
                                    "and the quest doesn't hand it over first")
            reward = task.get("reward") or {}
            granted |= set(reward.get("items") or {})
            known |= set(reward.get("recipes") or ())
        problems += _quest_item_problems(qid, definition, items or {})
    return problems


def _step_items(step) -> tuple[dict, dict]:
    """(what a step takes from the satchel, what it puts in) by item id (B2, B3, B4)."""
    takes, gives = {}, dict(step.get("grants") or {})
    if step.get("type") == "scout_report":
        # A retrieve brings its grants up at each mark (B3).
        marks = len(step.get("waypoint_ids") or ())
        gives = {item_id: n * marks for item_id, n in gives.items()}
    if step.get("type") == "talk_to":
        takes = dict(step.get("consumes") or {})
    elif step.get("type") == "place" and isinstance(step.get("item_id"), str):
        takes = {step["item_id"]: len(step.get("waypoint_ids") or ())}
    return takes, gives


def _quest_item_problems(qid, definition, items) -> list[str]:
    from .data import DISHES
    cooked = set(DISHES) | {iid for iid, row in items.items() if row.get("made_from")}
    have = dict((definition.get("on_accept") or {}).get("quest_items") or {})
    problems = []
    for task_id, task in _tasks(qid, definition):
        for step in _steps(task.get("objective")):
            takes, gives = _step_items(step)
            for item_id, n in takes.items():
                if item_id not in cooked and have.get(item_id, 0) < n:
                    problems.append(f"{task_id}: hands over {n} {item_id} before the quest gives "
                                    f"{have.get(item_id, 0)}")
                have[item_id] = max(0, have.get(item_id, 0) - n)
            for item_id, n in gives.items():
                have[item_id] = have.get(item_id, 0) + n
        for item_id, n in ((task.get("reward") or {}).get("quest_items") or {}).items():
            have[item_id] = have.get(item_id, 0) + n
    return problems


# --- 4. Pinned cats are in the lake's cast ------------------------------------------------------

def cast_problems(quests, cats) -> list[str]:
    """Check 4: a quest only pins cats who live on its lake (or a lake it lists in `cross_lake`).
    Travellers go anywhere."""
    problems = []
    for qid, definition in quests.items():
        if "kind" not in definition:
            continue  # the V3 quests keep their own rules
        lakes = {definition.get("lake_id")} | set(definition.get("cross_lake") or ())
        pins = [(f"{qid}", definition.get("turn_in_npc"))]
        for task_id, task in _tasks(qid, definition):
            if "tasks" in definition:
                pins.append((task_id, task.get("npc_id")))
            pins += [(task_id, npc_id) for step in _steps(task.get("objective"))
                     if step.get("type") in ("talk_to", "show_fish")
                     for npc_id in [step.get("npc_id")] + list(step.get("npc_ids") or ())]
        for where, npc_id in pins:
            if npc_id is None:
                continue
            cat = cats.get(npc_id)
            if cat is None:
                problems.append(f"{where}: {npc_id} is not a cat")
            elif cat.get("lake_id") is not None and cat["lake_id"] not in lakes:
                problems.append(f"{where}: {npc_id} lives on {cat['lake_id']}, not {'/'.join(sorted(lakes))}")
    return problems


# --- 5. Gift order (D13) -----------------------------------------------------------------------

def gifts(quests) -> dict:
    """cat → (quest, k): the line of the quest's task k that hands over the cat's Keepsake. A
    quest's own reward is said at turn-in, after its last task."""
    out = {}
    for qid, definition in quests.items():
        if "kind" not in definition:
            continue
        tasks = _tasks(qid, definition)
        keepsake = (definition.get("reward") or {}).get("keepsake_id")
        if isinstance(keepsake, str) and keepsake.startswith("ks_"):
            out[keepsake[3:]] = (qid, len(tasks))
        for k, (_task_id, task) in enumerate(tasks, 1):
            keepsake = (task.get("reward") or {}).get("keepsake_id")
            if isinstance(keepsake, str) and keepsake.startswith("ks_"):
                out[keepsake[3:]] = (qid, k)
    return out


def gift_problems(content) -> list[str]:
    """Check 5: every gift line comes after all the cat's other favors, by quest order alone."""
    from .quests import favors
    ancestors = _ancestors(content.quests, content.cats)
    problems = []
    for cat, (quest, k) in sorted(gifts(content.quests).items()):
        for favor in favors(content, cat):
            fq, _, fk = favor.rpartition(".t")
            if not (fq in ancestors.get(quest, ()) or (fq == quest and int(fk) <= k)):
                problems.append(f"{cat}: the gift at {quest}.t{k} can come before {favor}")
    return problems


# Problems the shipped content may still have, printed and not failed. M10 retired Willow's mist
# and Marigold's drizzle (Briar's dawn slot now takes turns). The Crater fog lift stays open: a
# daily clear hour at 04:00 would guarantee it, but takes chapter 4 under its 02 §1 band (Aven's
# call; mq_crater_5.t1 replaces this step in PR 5).
KNOWN_GAPS = frozenset({
    "story_c4_s2.t1: fog then clear on crater has no planner guarantee",
})


def audit(content=None) -> list[str]:
    """All five checks over the shipped content (or `content`, a NarrativeContent)."""
    if content is None:
        from .content import load_content
        content = load_content()
    return (water_problems(content.quests) + weather_problems(content.quests)
            + item_problems(content.quests, content.cats, items=getattr(content, "quest_items", {}))
            + cast_problems(content.quests, content.cats)
            + gift_problems(content))


# --- Strings and the script rules ---------------------------------------------------------------

def _speaker_names(cats):
    names = {"Bot"}
    for cat in cats.values():
        name = cat.get("name") if isinstance(cat, dict) else None
        if isinstance(name, str):
            names.add(name)
            names |= {part.strip() for part in name.split("&")}
    return names


def _split_speaker(text, default, names):
    """A bubble may open with another speaker's name ("Bot: …", "Pebble: …")."""
    head, sep, rest = text.partition(": ")
    if sep and head in names:
        return head, rest
    return default, text


def _bubbles(value):
    """(suffix, text) per bubble of a line: a fact line gives its text (.f) and twin (.u)."""
    items = value if isinstance(value, list) else [value]
    out = []
    for k, item in enumerate(items, 1):
        if isinstance(item, dict):
            out.append((f"{k}.f" if "twin" in item else f"{k}", item.get("text")))
            if "twin" in item:
                out.append((f"{k}.u", item.get("twin")))
        else:
            out.append((f"{k}", item))
    return [(suffix, text) for suffix, text in out if isinstance(text, str)]


def strings(docs=None, content=None) -> list[dict]:
    """Every authored string in `quests.json`, then the new UI strings, as `dialogue-strings.tsv`
    rows. `docs` is the parsed `quests.json`; `content` (a NarrativeContent) names the speakers.
    The V3 bundle's own lines aren't listed: the expansion leaves them as they are."""
    if docs is None:
        docs = json.loads((CONTENT_V2_PATH / "quests.json").read_text(encoding="utf-8"))
    if content is None:
        from .content import load_content
        content = load_content()
    cats = content.cats
    names = _speaker_names(cats)
    name = lambda npc_id: (cats.get(npc_id) or {}).get("name", npc_id or "")  # noqa: E731
    rows = []

    def node(node_id, value, speaker, filename="quests.json"):
        for suffix, text in _bubbles(value):
            who, text = _split_speaker(text, speaker, names)
            rows.append({"id": f"dlg.{node_id}.{suffix}", "node": node_id, "file": filename,
                         "speaker": who, "text": text})

    for row in docs.get("quests", []):
        qid, giver = row.get("id"), row.get("giver_id")
        turn_in = row.get("turn_in_npc") or giver
        for stage in QUEST_LINE_STAGES:
            if stage in (row.get("lines") or {}):
                who = turn_in if stage in ("ready", "ready_wait", "done") else giver
                node(f"{qid}.{stage}", row["lines"][stage], name(who))
        if isinstance(row.get("journal"), str):
            rows.append({"id": f"obj.{qid}", "node": None, "file": "quests.json", "speaker": "(journal)",
                         "text": row["journal"]})
        for k, task in enumerate(row.get("tasks") or (), 1):
            who = name(task.get("npc_id") or giver)
            for stage in TASK_LINE_STAGES:
                if stage == "ask" and isinstance((task.get("lines") or {}).get("ask"), dict):
                    for cat, answer in task["lines"]["ask"].items():  # B10: each listed cat's own answer
                        node(f"{qid}.t{k}.ask.{cat}", answer, name(cat))
                elif stage == "spots" and isinstance((task.get("lines") or {}).get("spots"), list):
                    for i, spot in enumerate(task["lines"]["spots"], 1):  # C3: each riddle and its hints
                        for key in ("riddle", "hint1", "hint2"):
                            if isinstance(spot, dict) and key in spot:
                                node(f"{qid}.t{k}.r{i}" + ("" if key == "riddle" else f".{key}"), spot[key], who)
                elif stage == "wrong" and isinstance((task.get("lines") or {}).get("wrong"), dict):
                    for cat, line in task["lines"]["wrong"].items():  # C3: a deduction's wrong pick
                        # The script names the node by the cat's first name: wrong_belle, wrong_pip.
                        node(f"{qid}.t{k}.wrong_{cat.split('_')[0]}", line, who)
                elif stage in (task.get("lines") or {}):
                    node(f"{qid}.t{k}.{stage}", task["lines"][stage], who)
            rows.append({"id": f"obj.{qid}.t{k}", "node": None, "file": "quests.json",
                         "speaker": "(journal)", "text": task.get("journal")})
    for row in docs.get("extends", []):
        for stage, value in (row.get("lines") or {}).items():
            giver = (content.quests.get(row.get("id")) or {}).get("giver_id")
            node(f"{row.get('id')}.{stage}", value, name(giver))
    for row in docs.get("cats", []):
        cat = row.get("id")
        for key, value in (row.get("greetings") or {}).items():
            key = key.replace(":", ".")
            if isinstance(value, list) and len(value) > 1:
                for a, option in enumerate(value, 1):
                    node(f"{cat}.{key}.{a}", option, name(cat))
            else:
                node(f"{cat}.{key}", value, name(cat))
        if "befriend" in row:
            node(f"{cat}.befriend", row["befriend"], name(cat))
        for k, part in enumerate(row.get("story") or (), 1):
            node(f"{cat}.story.{k}", part, name(cat))
        for k, letter in enumerate(row.get("letters") or (), 1):
            rows.append({"id": f"letter.{cat}.{k}", "node": None, "file": "quests.json",
                         "speaker": name(cat), "text": letter})
    for row in docs.get("scenes", []):
        node(row.get("id"), row.get("lines"), name(row.get("speaker_id")))
    from .barks import BARKS, FILLS
    for string_id, text in BARKS.items():  # Bot's generic barks (C0 §1)
        rows.append({"id": string_id, "node": None, "file": "barks.py", "speaker": "Bot",
                     "text": text.removeprefix("Bot: ")})
    for string_id, text in FILLS.items():  # the generic fills a neighbor says (C0 §2)
        rows.append({"id": string_id, "node": None, "file": "barks.py", "speaker": "Neighbor", "text": text})
    from .uistrings import UI_STRINGS
    for string_id, text in UI_STRINGS.items():
        rows.append({"id": string_id, "node": None, "file": "uistrings.py", "speaker": "(UI)", "text": text})
    for item_id, item in getattr(content, "quest_items", {}).items():  # B2: a name and a description each
        for key in ("name", "desc"):
            rows.append({"id": f"ui.item.{item_id}.{key}", "node": None, "file": "quest_items.json",
                         "speaker": "(UI)", "text": item.get(key)})
    for row in rows:
        text = row["text"] if isinstance(row["text"], str) else ""
        row["chars"] = len(text)
        row["placeholders"] = ",".join(_PLACEHOLDER.findall(text))
    return rows


def script_problems(rows) -> list[str]:
    """The 05 §0 rules on every string, less the D8 lines."""
    from .uistrings import ui_limit
    problems = []
    nodes = {}
    for row in rows:
        sid, text = row["id"], row["text"]
        if row.get("node"):
            nodes.setdefault(row["node"], set()).add(sid.rsplit(".", 2)[1] if sid.endswith((".f", ".u"))
                                                      else sid.rsplit(".", 1)[1])
        if sid in D8_KEPT:
            continue
        if not isinstance(text, str) or not text.strip():
            problems.append(f"{sid}: no text" + (" (every task needs its journal line)" if sid.startswith("obj.")
                                                  else ""))
            continue
        if sid.startswith("ui."):
            if len(text) > ui_limit(sid):
                problems.append(f"{sid}: {len(text)} characters, over the UI limit of {ui_limit(sid)}")
            if "{" in text:
                problems.append(f"{sid}: a UI string has a placeholder")
            continue
        if len(text) > BUBBLE_CHARS:
            problems.append(f"{sid}: {len(text)} characters, over {BUBBLE_CHARS}")
        for placeholder in _PLACEHOLDER.findall(text):
            if placeholder not in LINE_PLACEHOLDERS:
                problems.append(f"{sid}: unknown placeholder {{{placeholder}}}")
        if _SENTENCE_START.search(text):
            problems.append(f"{sid}: a placeholder starts a sentence")
    for node_id, bubbles in nodes.items():
        if len(bubbles) > NODE_BUBBLES and node_id not in D8_KEPT:
            problems.append(f"{node_id}: {len(bubbles)} bubbles, over {NODE_BUBBLES}")
    return problems


def tsv(rows, kept=frozenset()) -> str:
    """The rows as `dialogue-strings.tsv`. A string whose text is in `kept` is KEPT; the rest are NEW
    (a revised line that moved to a new id can't be told from a new one here)."""
    lines = ["\t".join(TSV_COLUMNS)]
    for row in rows:
        text = row["text"] if isinstance(row["text"], str) else ""
        status = "KEPT" if text in kept else "NEW"
        lines.append("\t".join((row["id"], row["file"], row["speaker"], status, str(row["chars"]),
                                row["placeholders"], text.replace("\t", " ").replace("\n", " "))))
    return "\n".join(lines) + "\n"


def task_quests(quests) -> dict:
    return {qid: d for qid, d in quests.items() if d.get("kind") in TASK_KINDS}


BEFORE_EXPANSION = __import__("pathlib").Path(__file__).with_name("fixtures") / "strings-before-expansion.tsv"


def kept_texts(path=BEFORE_EXPANSION) -> frozenset:
    """Every string the game shipped before the expansion (id and text, tab-separated), so the
    export can mark a line the expansion keeps, wherever it moved."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()[1:]
    except OSError:
        return frozenset()
    return frozenset(line.split("\t", 1)[1] for line in lines if "\t" in line)
