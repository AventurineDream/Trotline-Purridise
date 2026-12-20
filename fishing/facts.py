"""Fact lines: a line that states a live fact is said only while the fact holds (05 §0 rule 4).

The expansion's script marks these `[F] … · [U] …` (docs/v1/expansion C0 §0.3, M3). In content
a fact bubble is {"fact": key, "text": …} plus exactly one fallback: "twin" (the true line to say
instead), or "fallback": "silent" (say nothing) or "report" (Bot's standard scout report).

Each key is one registered check. A check reads the state and the moment the line belongs to
(`ctx`: the event that finished the task and that task's own data), and never changes anything.
`live` is the reading whose value the sim supplies: it holds when every live placeholder in the
line has a value, so a line never says a number the game doesn't have.
"""

from __future__ import annotations

import math
import re

from .content import FACT_KEYS

LIVE_PLACEHOLDERS = ("lake", "fish", "depth_ft", "zone")
HERON_RADIUS_M = 150.0
REED_EDGE_M = 60.0
_PLACEHOLDER = re.compile(r"\{(" + "|".join(LIVE_PLACEHOLDERS) + r")\}")


def _world(state, ctx):
    return ctx.get("world") or getattr(state, "_world", None)


def _near_zone(world, x, z, zone, radius_m) -> bool:
    """Some water within `radius_m` of (x, z) is in `zone`: rings of samples, nearest first."""
    for ring in range(0, int(radius_m) + 1, 10):
        for k in range(max(1, ring // 2)):
            angle = 2 * math.pi * k / max(1, ring // 2)
            if world.zone_at(x + ring * math.cos(angle), z + ring * math.sin(angle)) == zone:
                return True
    return False


def _line_ends(state, ctx):
    """The two ends of the line a `line.set` or `line.check` event names, from the set line."""
    ends = ctx.get("ends")
    if isinstance(ends, list) and len(ends) == 2:
        return ends
    line_id = ctx.get("line_id")
    for line in getattr(state, "lines", ()) if line_id else ():
        if getattr(line, "line_id", None) == line_id:
            return [(line.x0, line.z0), (line.x1, line.z1)]
    return None


def _line_end_near_reeds(state, ctx) -> bool:
    """The line's far end, the one away from the boat, is within 60 m of the reed zone."""
    world, ends = _world(state, ctx), _line_ends(state, ctx)
    if world is None or ends is None:
        return False
    far = max(ends, key=lambda end: math.hypot(end[0] - state.x, end[1] - state.z))
    return _near_zone(world, far[0], far[1], "reeds", REED_EDGE_M)


def _heron_near(state, ctx) -> bool:
    from .ambient import herons_near
    world = _world(state, ctx)
    return world is not None and herons_near(state, world, HERON_RADIUS_M)


def _lake_day(state, ctx) -> bool:
    """Today is this lake's Lake Day (Firefly Night is Little Briar's Friday)."""
    from .calendar import lake_day
    return lake_day(state.lake_id, state.game_minutes) is not None


def _haul(ctx) -> list:
    records = ctx.get("eligible_catch_records")
    return [row.get("species_id") for row in records if isinstance(row, dict)] if isinstance(records, list) else []


def _haul_catfish_at_most_one(state, ctx) -> bool:
    from .data import SPECIES_BY_ID
    if ctx.get("type") != "line.check":
        return False
    catfish = [sid for sid in _haul(ctx) if getattr(SPECIES_BY_ID.get(sid), "food", None) == "catfish"]
    return len(catfish) <= 1


def _haul_no_cold(state, ctx) -> bool:
    from .data import SPECIES_BY_ID
    if ctx.get("type") != "line.check":
        return False
    return not any("cold" in getattr(SPECIES_BY_ID.get(sid), "tags", ()) for sid in _haul(ctx))


def _weather_fog_or_mist(state, ctx) -> bool:
    """Fog or mist now, or when the sketch that finished the task was drawn (C1)."""
    from .calendar import weather_at
    weather = ctx.get("weather") if isinstance(ctx.get("weather"), str) else weather_at(state)
    return weather in ("fog", "mist")


def _beat(name):
    """A scripted moment of an observe task played during its wait (B5, M10)."""
    def check(state, ctx) -> bool:
        beats = ctx.get("beats")
        return isinstance(beats, (list, tuple, set)) and name in beats
    return check


REGISTRY = {
    "live": lambda state, ctx: True,
    "line_end_near_reeds": _line_end_near_reeds,
    "heron_near": _heron_near,
    "lake_day": _lake_day,
    "haul_catfish_at_most_one": _haul_catfish_at_most_one,
    "haul_no_cold": _haul_no_cold,
    "weather_fog_or_mist": _weather_fog_or_mist,
    **{key: _beat(key.partition(":")[2]) for key in FACT_KEYS if key.startswith("beat:")},
}
assert set(REGISTRY) == FACT_KEYS


def is_fact(bubble) -> bool:
    return isinstance(bubble, dict) and "fact" in bubble


def values(state, ctx) -> dict:
    """The live placeholders this moment can fill: its lake, zone and fish, and a sim depth."""
    from .data import SPECIES_BY_ID
    from .world import zone_label
    from .lakes import LAKES
    out = {}
    lake = ctx.get("lake_id") or getattr(state, "lake_id", None)
    if lake in LAKES:
        out["lake"] = LAKES[lake]["name"]
    zone = ctx.get("zone_id")
    if isinstance(zone, str) and ":" in zone:
        zone_lake, _, zone = zone.partition(":")
        out["zone"] = zone_label(zone, zone_lake)
    species = SPECIES_BY_ID.get(ctx.get("species_id"))
    if species is not None:
        out["fish"] = species.name.lower()
    depth = ctx.get("depth_ft")
    if type(depth) in (int, float) and math.isfinite(depth) and depth >= 0:
        out["depth_ft"] = str(round(depth))
    return out


def fill(text: str, known: dict) -> str | None:
    """`text` with its live placeholders filled, or None when one has no value."""
    missing = [name for name in _PLACEHOLDER.findall(text) if name not in known]
    if missing:
        return None
    return _PLACEHOLDER.sub(lambda match: known[match.group(1)], text)


def check(state, key: str, ctx: dict) -> bool:
    try:
        return bool(REGISTRY[key](state, ctx))
    except KeyError:
        return False


def standard_report(state) -> str | None:
    """Bot's standard scout report: the last one he gave, if any (05 §5)."""
    notes = [note for note in state.narrative.bot_notes if isinstance(note, str) and note.strip()]
    return notes[-1] if notes else None


def choose(state, bubble: dict, ctx: dict) -> dict:
    """Decide one fact bubble now: {"said": "f" | "u" | "r" | None, "values": …}, small enough to save."""
    known = values(state, ctx)
    if check(state, bubble["fact"], ctx) and fill(bubble["text"], known) is not None:
        return {"said": "f", "values": known}
    if "twin" in bubble:
        return {"said": "u", "values": known}
    return {"said": "r" if bubble.get("fallback") == "report" else None, "values": {}}


def say(state, bubble, decision: dict | None) -> str | None:
    """The text a bubble says under a decision (a plain bubble is always said as written)."""
    if not is_fact(bubble):
        return bubble
    said = decision.get("said") if isinstance(decision, dict) else None
    known = decision.get("values") if isinstance(decision, dict) and isinstance(decision.get("values"), dict) else {}
    if said == "f":
        return fill(bubble["text"], known)
    if said == "u" and "twin" in bubble:
        return fill(bubble["twin"], known)
    if said == "r":
        report = standard_report(state)
        return report if report is None or report.startswith("Bot:") else "Bot: " + report
    return None


def resolve(state, value, ctx: dict | None = None) -> list[str]:
    """A line's bubbles as plain text, deciding each fact bubble now; silent ones drop out."""
    ctx = ctx or {}
    bubbles = value if isinstance(value, list) else [value]
    said = (say(state, bubble, choose(state, bubble, ctx) if is_fact(bubble) else None) for bubble in bubbles)
    return [text for text in said if text]
