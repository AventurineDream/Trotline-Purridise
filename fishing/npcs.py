"""Active-lake NPC presence from the saved, game-time schedule (02 §11.3, V1-30).

Hosts stay at their landing. Each game day (06:00 to 06:00) a lake shows three
*day* encounters, 06:00–20:00, and one *night* encounter, 20:00–04:00. They are
read from a seeded permutation of the lake's encounters walked round-robin, so
every encounter appears at least once in any three consecutive days.

Presence is a pure function of the save seed, the lake and the day, and of the
quests that pin a cat. It never consumes RNG or evaluates quest progress, and it
doesn't depend on the computer clock or on which lake is loaded.

Postmaster Pounce visits one unlocked lake a day, 08:00–16:00. Tinker Thistle
moors at the player's lake every Saturday, 10:00–18:00. The Sunday cookout
gathers a lake's whole cast on its landing piers. A quest's gathering (B13) does
the same for that quest's cats, in its window, while its task is open; like a
pin, it reads which tasks are open and nothing else.
"""

from dataclasses import dataclass
from functools import lru_cache
import hashlib
from types import MappingProxyType

from .anchors import Anchor
from .data import hour_of_day
from . import calendar, moving
from .narrative import DAY_NPCS

DAY_ENCOUNTERS = 3
DAY_HOURS = (6.0, 20.0)
NIGHT_HOURS = (20.0, 4.0)
POUNCE_HOURS = (8.0, 16.0)
THISTLE_HOURS = (10.0, 18.0)
SATURDAY = 6  # Sunday-first week; the absolute saved day count is unchanged (02 §5).
# B6: pins add at most three cats to a lake's time band; the rest take turns, day by day.
PIN_CAP = 3
TRAVELER_MOORINGS = {"pounce": "mail_mooring", "thistle": "tinker_mooring"}


@dataclass(frozen=True)
class NPC:
    id: str
    name: str
    quest_id: str | None  # the V3 quest this cat gives in dialogue, if any
    anchor: Anchor
    permanent: bool
    moving: bool = False  # C2: out on a path in their boat (moving.py), whatever their role


@dataclass(frozen=True)
class Cast:
    """The roster's schedule: names, hosts, and each lake's day and night pools."""
    names: MappingProxyType
    anchors: MappingProxyType
    hosts: MappingProxyType   # lake -> host id
    day: MappingProxyType     # lake -> day encounter ids, in roster order
    night: MappingProxyType   # lake -> night encounter ids
    lakes: tuple              # lakes with a cast, in roster order


@lru_cache(maxsize=1)
def cast() -> Cast:
    from .content import load_content_v2
    hosts, day, night, names, anchors = {}, {}, {}, {}, {}
    for npc_id, row in load_content_v2().roster.items():
        names[npc_id] = row["name"]
        anchors[npc_id] = row["anchor"]
        if row["role"] == "host":
            hosts[row["lake"]] = npc_id
        elif row["role"] == "water":
            (day if row["slot"] == "day" else night).setdefault(row["lake"], []).append(npc_id)
    freeze = lambda pools: MappingProxyType({lake: tuple(ids) for lake, ids in pools.items()})
    return Cast(MappingProxyType(names), MappingProxyType(anchors), MappingProxyType(hosts), freeze(day),
                freeze(night), tuple(hosts))


def _rank(*parts) -> int:
    """A domain-separated, platform-independent draw from the schedule seed."""
    digest = hashlib.sha256(":".join(str(part) for part in parts).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


@lru_cache(maxsize=64)
def _permutation(seed, lake, slot, pool):
    return tuple(sorted(pool, key=lambda npc_id: (_rank("schedule", seed, lake, slot, npc_id), npc_id)))


def day_encounters(seed: int, lake: str, day: int) -> tuple:
    """The three day encounters: the next three in the lake's seeded round-robin."""
    pool = _permutation(seed, lake, "day", cast().day.get(lake, ()))
    if len(pool) <= DAY_ENCOUNTERS:
        return pool
    return tuple(pool[(DAY_ENCOUNTERS * day + k) % len(pool)] for k in range(DAY_ENCOUNTERS))


def night_encounter(seed: int, lake: str, day: int) -> str | None:
    """The night's encounter. Briar's pool is Master Cinder alone (the V3 night rule)."""
    pool = _permutation(seed, lake, "night", cast().night.get(lake, ()))
    return pool[day % len(pool)] if pool else None


def pounce_lake(state, day: int) -> str | None:
    """The one unlocked lake Postmaster Pounce visits that day."""
    from .lakes import travel_unlocked
    lakes = [lake for lake in cast().lakes if travel_unlocked(state, lake)]
    return lakes[_rank("pounce", state.narrative.schedule_seed, day) % len(lakes)] if lakes else None


def pinned(state, content) -> frozenset:
    """Cats an accepted quest needs present.

    These are a `talk_to` cat in an active quest's objective or steps (an ask-around's cats
    still to ask, B10), and the giver of a quest waiting to be turned in, which needs its
    giver present.
    Story chapter steps are V1.0 quests too, so their current `talk_to` cat pins here.
    A multi-task quest pins its current task's cat, and its turn-in cat once ready (B6).
    """
    pins = set()
    for quest_id, progress in state.narrative.quests.items():
        quest = content.quests.get(quest_id)
        if quest is None:
            continue
        if progress.status == "ready":
            pins.add(quest.get("turn_in_npc") or quest.get("giver_id"))
        elif progress.status == "active" and "tasks" in quest:
            index = progress.progress.get("step", 0)
            if type(index) is int and 0 <= index < len(quest["tasks"]):
                task = quest["tasks"][index]
                pins.add(task.get("npc_id"))
                if (task.get("objective") or {}).get("type") == "move_with" and not task.get("npc_id"):
                    pins.add(quest.get("giver_id"))  # C2: the giver moves when the task names no cat
                pins |= set(_still_to_ask(quest["tasks"][index].get("objective"), progress))
        elif progress.status == "active":
            objective = quest.get("objective")
            steps = objective if isinstance(objective, list) else [objective]
            if "kind" in quest:
                # A V1.0 quest's steps run in order; only the current one needs its cat.
                index = progress.progress.get("step", 0)
                steps = steps[index:index + 1] if type(index) is int and index >= 0 else []
            for step in steps:
                if isinstance(step, dict) and step.get("type") in ("talk_to", "show_fish"):
                    pins.add(step.get("npc_id"))
    return frozenset(pin for pin in pins if isinstance(pin, str) and pin in cast().names)


ASK_PIN_MAX = 6  # an ask-around of a lake's own cats pins them; a longer list is everyone, and the day brings enough


def _still_to_ask(step, progress) -> list:
    """B10: the listed cats an ask-around hasn't asked yet, when they are a lake's handful."""
    if not isinstance(step, dict) or step.get("type") != "talk_to" or not isinstance(step.get("npc_ids"), list):
        return []
    if len(step["npc_ids"]) > ASK_PIN_MAX:
        return []
    data = progress.progress.get("data")
    asked = data.get("asked") if isinstance(data, dict) else None
    asked = set(asked) if isinstance(asked, list) else set()
    return [npc for npc in step["npc_ids"] if isinstance(npc, str) and npc not in asked]


def pinned_today(seed, lake: str, slot: str, day: int, pins, scheduled) -> list:
    """The pinned cats of this lake and band who come out today beyond the schedule.

    A pinned cat the day already brings takes no slot. The rest, at most PIN_CAP of them, are
    taken from a seeded ring of the pins that moves on by PIN_CAP a day, so with more pins than
    room every one is out within a few days (B6, `next_appearance` says when)."""
    pool = cast().day if slot == "day" else cast().night
    ring = sorted((pin for pin in pins if pin in pool.get(lake, ())),
                  key=lambda pin: (_rank("pins", seed, lake, slot, pin), pin))
    waiting = [pin for pin in ring if pin not in scheduled]
    if len(waiting) <= PIN_CAP:
        return sorted(waiting)
    start = (day * PIN_CAP) % len(ring)
    turn = [pin for pin in ring[start:] + ring[:start] if pin not in scheduled]
    return sorted(turn[:PIN_CAP])


def legacy_day_cat(state, lake: str, day: int) -> str | None:
    """A V3 save's chosen day cat, kept for the rest of the day it was saved on."""
    ledger = state.narrative
    if ledger.schedule_day_by_lake.get(lake) == day:
        npc_id = ledger.day_npc_by_lake.get(lake)
        if npc_id in DAY_NPCS.get(lake, ()):
            return npc_id
    return None


def _band(hour: float, hours) -> bool:
    return calendar.in_hours(hour, *hours)


def gathering_group(state, world, content) -> tuple:
    """B13: who stands on the landing piers for a gathering under way here now, the lake's host
    first, then each gathering's cats. Travelers keep their own days; () when none is on."""
    if content is None or world.id not in cast().hosts:
        return ()
    from .quests import gathering_cats, gathering_now
    roster = cast()
    host = roster.hosts[world.id]
    out = []
    for quest_id, step in gathering_now(state, content, world.id, state.game_minutes):
        for npc_id in gathering_cats(content, quest_id, step):
            if npc_id in roster.anchors and npc_id not in TRAVELER_MOORINGS and npc_id not in out + [host]:
                out.append(npc_id)
    return (host, *out) if out else ()


def schedule_key(state, world, content=None):
    """Everything presence depends on: when it changes, the cast is rebuilt."""
    day = max(0, int(state.game_minutes // 1440))
    hour = hour_of_day(state.game_minutes)
    pins = pinned(state, content) if content is not None else frozenset()
    return (world.id, state.narrative.schedule_seed, day, _band(hour, DAY_HOURS), _band(hour, NIGHT_HOURS),
            calendar.cookout_active(state.game_minutes), pins, legacy_day_cat(state, world.id, day),
            _band(hour, POUNCE_HOURS) and pounce_lake(state, day) == world.id,
            calendar.weekday(state.game_minutes) == SATURDAY and _band(hour, THISTLE_HOURS),
            gathering_group(state, world, content), moving.key(state))


def present_ids(state, world, content) -> tuple:
    """Who is on the loaded lake now, host first, then encounters, pins and travelers."""
    lake = world.id
    roster = cast()
    if lake not in roster.hosts or not world.anchors:
        # A flat placeholder map has no charted anchors. Never borrow another lake's cast.
        return ()
    (_lake, seed, day, daytime, nighttime, cookout, pins, legacy, pounce, thistle,
     gathering, out) = schedule_key(state, world, content)
    host = roster.hosts[lake]
    # C2: a cat out on a path here is present, day or night, whatever their own slot.
    mover = [out[0]] if out is not None and out[1].partition(":")[0] == lake else []
    if cookout:
        ids = (host, *roster.day.get(lake, ()), *roster.night.get(lake, ()))
        return ids + tuple(npc_id for npc_id in (*gathering, *mover) if npc_id not in ids)
    ids = [host]
    if daytime:
        ids += day_encounters(seed, lake, day)
        extra = [legacy] if legacy else []
        extra += pinned_today(seed, lake, "day", day, pins, ids)
    elif nighttime:
        tonight = night_encounter(seed, lake, day)
        ids += [tonight] if tonight else []
        extra = pinned_today(seed, lake, "night", day, pins, ids)
    else:
        extra = []
    # A pinned cat takes an extra slot only when the day hasn't already brought them.
    ids += [npc_id for npc_id in extra if npc_id not in ids]
    ids += [npc_id for npc_id in gathering if npc_id not in ids]  # B13: they come to the gathering
    ids += [npc_id for npc_id in mover if npc_id not in ids]
    if pounce:
        ids.append("pounce")
    if thistle:
        ids.append("thistle")
    return tuple(ids)


def _cookout_anchor(world, host_anchor, npc_id, index, count):
    """Cookout guests along the landing's two piers, alternating sides, host first.

    Every place is beside the docked stretch of the slip (more than 2 m in), so a
    boat docked alongside hails that cat: `at_landing` chats and `attend_event` need it.
    The deepest row stops 1.6 m short of the landing: a jon backed in with its outboard
    against the landing cannot get its helm further in than that, and it must still be
    nearer that row than the one before.
    """
    from dataclasses import replace
    slip = world.slip
    side = 1 if index % 2 else -1
    rows = max(1, (count + 1) // 2)
    step = min(2.2, (slip.land_ext - 1.6 - 2.6) / max(1, rows - 1))
    along = 2.6 + step * (index // 2)
    x, z = slip.world(along, side * (slip.half_w + 0.85))
    return replace(host_anchor, id=world.id + ":cookout:" + npc_id, x=float(x), z=float(z), kind="dock",
                   approach=None)


def active_npcs(state, world, content):
    """The loaded lake's present cats as NPCs; `content` is the narrative content."""
    roster = cast()
    ids = present_ids(state, world, content)
    cookout = calendar.cookout_active(state.game_minutes)
    # B13: a gathering's cats stand on the piers in the cookout's layout, host first; the rest of
    # the lake's cast keeps its own places. At a cookout everyone is on the piers already.
    piers = ids if cookout else gathering_group(state, world, content)
    # C2: a cat out on a path has its boat placed at the path's start; moving.py moves it.
    out = moving.anchor(state, world)
    actors = []
    for index, npc_id in enumerate(ids):
        if out is not None and npc_id == out[0]:
            anchor = out[1]
        elif npc_id in piers:
            # Dock actors have no watercraft collider; each guest stands on a pier at the landing.
            anchor = _cookout_anchor(world, world.anchors[roster.anchors[roster.hosts[world.id]]], npc_id,
                                     piers.index(npc_id), len(piers))
        elif npc_id in TRAVELER_MOORINGS:
            anchor = world.anchors[world.id + ":" + TRAVELER_MOORINGS[npc_id]]
        else:
            anchor = world.anchors[roster.anchors[npc_id]]
        row = content.npcs.get(npc_id)
        actors.append(NPC(npc_id, roster.names[npc_id], row["quest_id"] if row else None, anchor,
                          npc_id == roster.hosts[world.id], out is not None and npc_id == out[0]))
    return tuple(actors)


def next_appearance(state, content, npc_id: str) -> str:
    """When the schedule next guarantees this cat is out, for the journal (02 §12.2 rule 4)."""
    from .lakes import LAKES
    roster = cast()
    lake = next((lake for lake, host in roster.hosts.items() if host == npc_id), None)
    name = roster.names.get(npc_id, npc_id)
    if lake is not None:
        return f"{name} is always at {LAKES[lake]['landing']}."
    today = max(0, int(state.game_minutes // 1440))
    hour = hour_of_day(state.game_minutes)
    if npc_id in TRAVELER_MOORINGS:
        # Travelers are never pinned: Pounce visits one lake a day and Thistle comes on Saturdays.
        here = state.lake_id
        for ahead in range(15):
            day = today + ahead
            when = "today" if ahead == 0 else "tomorrow" if ahead == 1 else f"in {ahead} days"
            if npc_id == "pounce" and pounce_lake(state, day) == here and (ahead or _band(hour, (6.0, 16.0))):
                return f"{name} visits {LAKES[here]['name']} {when}, 08:00–16:00."
            if (npc_id == "thistle" and calendar.weekday(day * 1440) == SATURDAY
                    and (ahead or _band(hour, (6.0, 18.0)))):
                return f"{name} moors at your lake {when}, 10:00–18:00."
        return f"{name} travels; watch for their boat."
    lake = next((lake for lake, pool in roster.day.items() if npc_id in pool), None)
    night_lake = next((lake for lake, pool in roster.night.items() if npc_id in pool), None)
    seed = state.narrative.schedule_seed
    pins = pinned(state, content)
    if npc_id in pins:
        home = lake or night_lake
        slot = "day" if lake else "night"
        pool = (roster.day if lake else roster.night).get(home, ())
        if sum(1 for pin in pins if pin in pool) <= PIN_CAP:
            return f"{name} waits on {LAKES[home]['name']} every day until then."
        # More pinned cats than room on this lake: they take turns (B6).
        for ahead in range(len(pool) + 2):
            day = today + ahead
            scheduled = (day_encounters(seed, home, day) if lake
                         else (night_encounter(seed, home, day),))
            here = npc_id in scheduled or npc_id in pinned_today(seed, home, slot, day, pins, scheduled)
            band = DAY_HOURS if lake else None
            if here and (ahead or (_band(hour, band) if band else not 4.0 <= hour < 6.0)):
                when = "today" if ahead == 0 else "tomorrow" if ahead == 1 else f"in {ahead} days"
                hours = "06:00–20:00" if lake else "20:00–04:00"
                return f"{name} is out on {LAKES[home]['name']} {when}, {hours}."
    for ahead in range(len(roster.day.get(lake, ())) + len(roster.night.get(night_lake, ())) + 2):
        day = today + ahead
        when = "today" if ahead == 0 else "tomorrow" if ahead == 1 else f"in {ahead} days"
        # Today's band counts only while it is still to come or under way.
        if (lake is not None and npc_id in day_encounters(seed, lake, day)
                and (ahead or _band(hour, DAY_HOURS))):
            return f"{name} is out on {LAKES[lake]['name']} {when}, 06:00–20:00."
        if (night_lake is not None and night_encounter(seed, night_lake, day) == npc_id
                and (ahead or not 4.0 <= hour < 6.0)):
            return f"{name} is out on {LAKES[night_lake]['name']} {when}, 20:00–04:00."
    return f"{name} will be out again soon."
