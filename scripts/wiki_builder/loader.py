"""Zero-dependency live game data loader and cross-reference builder for the wiki.

Imports typed definitions directly from ``fishing.data``, ``fishing.content``,
``fishing.skipperlook``, and ``fishing.gamepad``, and extracts pure literal
constants via ``ast`` from modules that import ``numpy`` so ``build_wiki.py``
runs with Python 3.10+ standard library alone.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fishing.content import load_book_content, load_content, load_content_v2
from fishing.data import (
    BAIT_BY_ID,
    BAIT_FALLBACK_MULTIPLIER,
    BAIT_MATCH,
    BAIT_RECIPES,
    BAITS,
    BOAT_DATA,
    BOT_COLLAR_STAGES,
    BOT_KNOTS,
    BOT_PREFIXES,
    BOT_SHELLS,
    BOT_SUFFIX_MAX,
    BOT_SUFFIX_MIN,
    BOT_TOOLS,
    BOX_PRICE,
    BOXES,
    CALENDAR_DATA,
    CONTENT_V2_RAW,
    DISH_CARD_PRICE,
    DISHES,
    DOZEN,
    FINDER_PRICE,
    LAKE_DAYS,
    LAKE_LOADING_QUIPS,
    LAKE_RATE_MULTIPLIERS,
    LAKE_SPECIES_IDS,
    LAKE_ZONE_NAMES,
    LAKES,
    LEGENDARY_WINDOWS,
    LIGHT_PRICE,
    LINE_TIERS,
    LOADING_QUIPS,
    MOTORS,
    PAINT,
    PAINT_LABEL,
    PANTRY,
    PANTRY_CAPACITY,
    SPECIES,
    SPECIES_BY_ID,
    SPOIL_HOURS,
    WEATHER_RESERVATIONS,
    WELL_PRICE,
    WELLS,
    ZONE_FALLBACK_MULTIPLIER,
    ZONE_MATCH,
    ZONE_NAME,
    ZONE_ORDER,
    bait_mult,
    line_length,
    weather_mult,
    zone_mult,
)
from fishing import gamepad, skipperlook
from fishing.narrative import QUEST_IDS, RIPPLE_BY_QUEST


WEEKDAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
LAKE_ORDER = ("briar", "cedar", "flathead", "crater", "nebula")
LAKE_FULL_NAMES = {
    "briar": "Little Briar",
    "cedar": "Cedar Creek Lake",
    "flathead": "Flathead Alpine Lake",
    "crater": "Crater Caldera",
    "nebula": "Starlight Nebula Lagoon",
}
TIME_BAND_HOURS = {
    "dawn": "Dawn (05:00–08:00)",
    "day": "Day (08:00–17:00)",
    "dusk": "Dusk (17:00–20:00)",
    "night": "Night (20:00–05:00)",
    "any": "Any Hour (All Day & Night)",
}
TIME_BAND_SHORT = {
    "dawn": "Dawn",
    "day": "Day",
    "dusk": "Dusk",
    "night": "Night",
    "any": "Any",
}
FOOD_GROUP_LABELS = {
    "panfish": "Panfish",
    "catfish": "Catfish",
    "bass": "Bass",
    "trout": "Trout",
    "fillet": "White Fillet",
    "hearty": "Hearty Fare",
    "cosmic": "Cosmic Fare",
    "any": "Any Ordinary Fish",
    "none": "Non-Culinary (Never Cooked)",
}
SHINY_LABELS = {
    "albino": "Albino",
    "golden": "Golden",
    "starry": "Starry",
    "glow": "Bioluminescent Glow",
    "ink": "Midnight Ink",
    "rose": "Dawn Rose",
}
TAG_LABELS = {
    "cold": "Cold-Layer (`cold`)",
    "surface": "Surface-Feeder (`surface`)",
    "current": "Current-Rider (`current`)",
    "shy": "Boat-Shy (`shy`)",
    "protected": "Protected — Auto-Release (`protected`)",
}
FAMILY_LABELS = {
    "bass": "Bass & Temperate Perch",
    "catfish": "Catfish & Bullheads",
    "sunfish": "Sunfish & Crappie",
    "trout": "Trout, Salmon, Char & Whitefish",
    "gar": "Gars",
    "sucker": "Suckers, Buffalo & Carp",
    "minnow": "Minnows, Shiners, Dace, Chubs & Shad",
    "pike": "Pike & Pickerel",
    "sculpin": "Sculpins, Darters & Gobies",
    "eel": "Burbot, Eelpouts & Eels",
    "sturgeon": "Sturgeons",
    "salamander": "Giant Amphibians (Salamanders)",
    "ray": "Cosmic Rays",
    "cosmic": "Starlight & Nebula Fishes",
    "whale": "Celestial Leviathans",
}


def _extract_constants(rel_path: str, names: set[str]) -> dict:
    tree = ast.parse((ROOT / rel_path).read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    out[target.id] = ast.literal_eval(node.value)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in names:
            out[node.target.id] = ast.literal_eval(node.value)
    return out


_FISHMESH_CONSTS = _extract_constants("fishing/fishmesh.py", {"SHINY_PALETTES", "FAMILY_PRESETS"})
SHINY_PALETTES: dict[str, tuple[tuple[float, float, float], ...]] = _FISHMESH_CONSTS["SHINY_PALETTES"]
FAMILY_PRESETS: dict[str, dict[str, float]] = _FISHMESH_CONSTS["FAMILY_PRESETS"]

_LEGENDARY_CONSTS = _extract_constants("fishing/legendary.py", {"LEGENDARY_DATA"})
LEGENDARY_DATA: dict[str, dict] = _LEGENDARY_CONSTS["LEGENDARY_DATA"]

_FLEET_CONSTS = _extract_constants("fishing/fleet.py", {"LEGACY_BOATS", "UNLOCK_AFTER_CHAPTER"})
LEGACY_BOATS: tuple[str, ...] = _FLEET_CONSTS["LEGACY_BOATS"]
UNLOCK_AFTER_CHAPTER: dict[int, int] = _FLEET_CONSTS["UNLOCK_AFTER_CHAPTER"]

_BOAT_CONSTS = _extract_constants(
    "fishing/boat.py",
    {
        "COAST_RATE",
        "FUEL_PRICE",
        "ROWBOAT_ROW_SPEED",
        "ROWBOAT_ELECTRIC_SPEED",
        "ROWBOAT_MOTOR_POWER_KW",
        "ROWBOAT_BATTERY_KWH",
        "ROWBOAT_MOTOR_PRICE",
        "ELECTRICITY_PRICE",
        "BATTERY_CHARGE_KWH",
    },
)
COAST_RATE: dict[str, float] = _BOAT_CONSTS["COAST_RATE"]
FUEL_PRICE: float = _BOAT_CONSTS["FUEL_PRICE"]
ROWBOAT_ROW_SPEED: float = _BOAT_CONSTS["ROWBOAT_ROW_SPEED"]
ROWBOAT_ELECTRIC_SPEED: float = _BOAT_CONSTS["ROWBOAT_ELECTRIC_SPEED"]
ROWBOAT_MOTOR_POWER_KW: float = _BOAT_CONSTS["ROWBOAT_MOTOR_POWER_KW"]
ROWBOAT_BATTERY_KWH: float = _BOAT_CONSTS["ROWBOAT_BATTERY_KWH"]
ROWBOAT_MOTOR_PRICE: float = _BOAT_CONSTS["ROWBOAT_MOTOR_PRICE"]
ELECTRICITY_PRICE: float = _BOAT_CONSTS["ELECTRICITY_PRICE"]
BATTERY_CHARGE_KWH: float = _BOAT_CONSTS["BATTERY_CHARGE_KWH"]

_BOTTOOLS_CONSTS = _extract_constants(
    "fishing/bottools.py",
    {
        "COLD_LAYER",
        "COLD_WEATHER_M",
        "COLD_BAND_M",
        "COLD_OUTSIDE",
        "CHIME_RADIUS_M",
        "CHIME_LAST_MINUTES",
        "CHIME_COOLDOWN_MINUTES",
        "CHIME_SURFACE_MULT",
        "WINCH_CURRENT_MULT",
        "SILENT_SHY_MULT",
        "FLOW_M_PER_MINUTE",
        "DRIFT_CAP_M",
    },
)


def rgb_to_hex(rgb) -> str:
    """Convert linear/card 0..1 float RGB triple to uppercase ``#RRGGBB``."""
    r, g, b = (int(min(255, max(0, float(c) * 255.0 + 0.5))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def hex_chip(rgb, label: str = "") -> str:
    """Format an inline GitHub-Flavored Markdown color chip (backticked ``#RRGGBB``)."""
    code = rgb_to_hex(rgb)
    return f"`{code}` {label}".strip()


def m_to_ft(metres: float) -> float:
    return metres * 3.28084


def fmt_depth_range(lo_m: float, hi_m: float) -> str:
    return f"{m_to_ft(lo_m):.1f}–{m_to_ft(hi_m):.1f} ft ({lo_m:g}–{hi_m:g} m)"


def fmt_weight(lb: float) -> str:
    if 0 < lb < 0.1:
        val = f"{lb:.3f}".rstrip("0").rstrip(".")
    else:
        val = f"{lb:.2f}".rstrip("0").rstrip(".")
        if "." not in val:
            val = f"{lb:.1f}"
    return f"{val} lb"


def fmt_weight_range(min_lb: float, max_lb: float) -> str:
    return f"{fmt_weight(min_lb)} – {fmt_weight(max_lb)}"


def fmt_dollars(amount: float) -> str:
    if abs(amount - round(amount)) < 1e-6:
        return f"${int(round(amount)):,}"
    return f"${amount:,.2f}"


def fmt_clock_minute(minute: int) -> str:
    h, m = divmod(int(minute) % 1440, 60)
    suffix = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    return f"{h12}:{m:02d} {suffix} ({h:02d}:{m:02d})"


def fmt_hour_24(hour: int) -> str:
    h = int(hour) % 24
    suffix = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    return f"{h12}:00 {suffix} ({h:02d}:00)"


def github_slug(heading_text: str) -> str:
    """Replicate GitHub's exact heading-anchor slugger (preserving double hyphens when symbols like & or — are stripped)."""
    text = re.sub(r"<[^>]+>", "", heading_text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("`", "").replace("*", "").replace("~", "")
    out = []
    for ch in text.strip().lower():
        if ch.isalnum() or ch in ("-", "_"):
            out.append(ch)
        elif ch == " ":
            out.append("-")
    return "".join(out)


def nav_bar(rel_root: str) -> str:
    """Top breadcrumb navigation bar shared by every wiki page."""
    prefix = "" if rel_root == "." else rel_root.rstrip("/") + "/"
    links = [
        ("Wiki Home", f"{prefix}README.md"),
        ("Getting Started", f"{prefix}guides/getting-started.md"),
        ("Five Waters", f"{prefix}lakes/README.md"),
        ("Pescapedia (144 Fish)", f"{prefix}fish/README.md"),
        ("Shiny Dex", f"{prefix}fish/shinies.md"),
        ("Legendaries (12)", f"{prefix}legendaries/README.md"),
        ("Quests & Story (111)", f"{prefix}quests/README.md"),
        ("Cat Neighbors (52)", f"{prefix}characters/README.md"),
        ("Bot & Tools", f"{prefix}characters/bot.md"),
        ("Boats & Gear", f"{prefix}equipment/boats-and-gear.md"),
        ("Baits & Kitchen", f"{prefix}equipment/baits-and-kitchen.md"),
    ]
    return " · ".join(f"[{label}]({target})" for label, target in links)


def parse_character_bios() -> dict[str, dict[str, str]]:
    """Extract authored character summaries, Wants, and Contradictions from 04-CHARACTERS.md."""
    path = ROOT / "docs" / "v1" / "04-CHARACTERS.md"
    bios: dict[str, dict[str, str]] = {}
    if path.exists():
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(
            r"\*\*([^*]+)\*\*\s*\(`([a-z0-9_]+)`\)\s*—\s*([^\n]+(?:\n(?!\*\*)[^\n]+)*)",
            text,
        ):
            cid = match.group(2)
            block = " ".join(match.group(3).splitlines())
            want_m = re.search(r"\*Wants?\*\s*(.+?)\.\s*\*Contradiction:\*\s*(.+?\.)", block)
            desc_m = re.match(r"(.+?)\.\s*\*Wants?\*", block)
            bios[cid] = {
                "summary": desc_m.group(1).strip() if desc_m else "",
                "want": want_m.group(1).strip() if want_m else "",
                "contradiction": want_m.group(2).strip() if want_m else "",
            }
        host_map = {
            "Grandmother Whiskers": "grandmother_whiskers",
            "Doc Barnaby": "doc_barnaby",
            "Captain Huckleberry": "captain_huckleberry",
            "Sora the Obsidian": "sora",
            "Professor Astra-9": "astra_9",
        }
        for hname, hid in host_map.items():
            hm = re.search(rf"### {re.escape(hname)} — [^\n]+\n(.+?)(?=\n### |\n## )", text, re.S)
            if hm:
                block = " ".join(hm.group(1).splitlines())
                want_m = re.search(r"\*\*Want:\*\*\s*(.+?)\.\s*\*\*Contradiction:\*\*\s*(.+?\.)", block)
                lead_m = re.match(r"(.+?)\.\s*\*\*Shape:\*\*", block)
                bios[hid] = {
                    "summary": lead_m.group(1).strip() if lead_m else "",
                    "want": want_m.group(1).strip() if want_m else "",
                    "contradiction": want_m.group(2).strip() if want_m else "",
                }
    bios.setdefault(
        "pounce",
        {
            "summary": "Ragamuffin in a blue cap · mail skiff with a red flag",
            "want": "to deliver every friend letter across all five waters right on schedule",
            "contradiction": "carries the long-range radio linking all five landings, yet still prefers handwritten notes.",
        },
    )
    bios.setdefault(
        "thistle",
        {
            "summary": "Tortoiseshell · tinker barge hung with jangling pots",
            "want": "every hull on the water to wear a bright, well-loved coat of paint",
            "contradiction": "stocks every trim color and polish on the circuit, buys nothing, and trades in jokes.",
        },
    )
    return bios


@dataclass
class WikiContext:
    """Pre-indexed, cross-referenced view of the entire game for wiki generation."""

    narrative: object
    gameplay: object
    book: object
    species_raw_by_id: dict[str, dict]
    dex_number: dict[str, int]
    legendary_number: dict[str, int]
    bios: dict[str, dict[str, str]]
    quests_by_species: dict[str, list[str]]
    lake_days_by_species: dict[str, list]
    dishes_by_food: dict[str, list]
    ordinary_baits: tuple
    recipe_baits: tuple

    def cat_name(self, npc_id: str) -> str:
        if npc_id == "bot":
            return "Bot"
        if npc_id == "all":
            return "All Landing Hosts"
        return self.narrative.name(npc_id)

    def zone_label(self, lake_id: str, zone_id: str) -> str:
        if ":" in zone_id:
            lk, _, z = zone_id.partition(":")
            return self.zone_label(lk, z)
        return LAKE_ZONE_NAMES.get(lake_id, {}).get(zone_id, ZONE_NAME.get(zone_id, zone_id.replace("_", " ").title()))

    def place_label(self, ref: str) -> str:
        if ":" not in ref:
            return ref.replace("_", " ").title()
        lk, _, pid = ref.partition(":")
        if pid in ZONE_NAME or pid in LAKE_ZONE_NAMES.get(lk, {}):
            return f"{self.zone_label(lk, pid)} ({LAKE_FULL_NAMES.get(lk, lk)})"
        lake_row = LAKES.get(lk, {})
        for group in ("areas", "waypoints"):
            for row in lake_row.get(group, ()):
                if row["id"] == pid:
                    return f"{row['name']} ({LAKE_FULL_NAMES.get(lk, lk)})"
        return f"{pid.replace('_', ' ').title()} ({LAKE_FULL_NAMES.get(lk, lk)})"

    def top_ordinary_baits(self, species_id: str) -> list[tuple[str, float]]:
        scored = [(b.id, bait_mult(b.id, species_id)) for b in self.ordinary_baits]
        scored.sort(key=lambda pair: (-pair[1], [b.id for b in self.ordinary_baits].index(pair[0])))
        return [pair for pair in scored if pair[1] > BAIT_FALLBACK_MULTIPLIER]

    def top_recipe_baits(self, species_id: str) -> list[tuple[str, float]]:
        scored = [(b.id, bait_mult(b.id, species_id)) for b in self.recipe_baits]
        scored.sort(key=lambda pair: (-pair[1], [b.id for b in self.recipe_baits].index(pair[0])))
        return [pair for pair in scored if pair[1] > BAIT_FALLBACK_MULTIPLIER]

    def top_zones_for_lake(self, species_id: str, lake_id: str) -> list[tuple[str, float]]:
        available = [z for z in LAKES[lake_id]["zone_ids"] if z not in ("landing", "shore")]
        scored = [(z, zone_mult(z, species_id)) for z in available]
        scored.sort(key=lambda pair: (-pair[1], available.index(pair[0])))
        return [pair for pair in scored if pair[1] > ZONE_FALLBACK_MULTIPLIER]

    def top_zones_global(self, species_id: str) -> list[tuple[str, float]]:
        # Union across the species' native lakes
        sp = SPECIES_BY_ID[species_id]
        seen = []
        for lk in sp.lakes:
            for z in LAKES[lk]["zone_ids"]:
                if z not in ("landing", "shore") and z not in seen:
                    seen.append(z)
        scored = [(z, zone_mult(z, species_id)) for z in seen]
        scored.sort(key=lambda pair: (-pair[1], seen.index(pair[0])))
        return [pair for pair in scored if pair[1] > ZONE_FALLBACK_MULTIPLIER]

    def best_setup_for_lake(self, species_id: str, lake_id: str) -> dict:
        """Compute the exact highest-rate trotline setup for ``species_id`` on ``lake_id``."""
        sp = SPECIES_BY_ID[species_id]
        lake_mult = LAKE_RATE_MULTIPLIERS[lake_id].get(species_id, 0.0)
        zones = self.top_zones_for_lake(species_id, lake_id)
        best_zone, z_mult = zones[0] if zones else ("open", ZONE_FALLBACK_MULTIPLIER)
        ord_baits = self.top_ordinary_baits(species_id)
        best_bait, b_mult = ord_baits[0] if ord_baits else ("worm", BAIT_FALLBACK_MULTIPLIER)
        t_mult = 0.8 if sp.pref_time == "any" else 1.0
        # Possible weathers on this lake
        lake_weathers = ["clear", "fair", "overcast", "drizzle"]
        if lake_id == "briar":
            lake_weathers.append("mist")
        elif lake_id == "flathead":
            lake_weathers.append("snow_mist")
        elif lake_id == "crater":
            lake_weathers.append("fog")
        elif lake_id == "nebula":
            lake_weathers.append("aurora")
        best_weather = max(lake_weathers, key=lambda w: weather_mult(species_id, w))
        w_mult = weather_mult(species_id, best_weather)
        tool_mult = 1.0
        tool_notes = []
        if "surface" in sp.tags:
            tool_mult *= _BOTTOOLS_CONSTS["CHIME_SURFACE_MULT"]
            tool_notes.append(f"Wave Chime ({_BOTTOOLS_CONSTS['CHIME_SURFACE_MULT']:g}×)")
        if "current" in sp.tags:
            tool_mult *= _BOTTOOLS_CONSTS["WINCH_CURRENT_MULT"]
            tool_notes.append(f"Zero-G Winch ({_BOTTOOLS_CONSTS['WINCH_CURRENT_MULT']:g}×)")
        if "shy" in sp.tags:
            tool_mult *= _BOTTOOLS_CONSTS["SILENT_SHY_MULT"]
            tool_notes.append(f"Silent Hull ({_BOTTOOLS_CONSTS['SILENT_SHY_MULT']:g}×)")
        if "cold" in sp.tags and lake_id in _BOTTOOLS_CONSTS["COLD_LAYER"]:
            tool_notes.append("Set inside Cold Layer (1.0× vs 0.35× outside)")

        base_peak = sp.rate * b_mult * z_mult * t_mult * w_mult * 1.0 * lake_mult
        boosted_peak = base_peak * tool_mult
        # Check Lake Days on this lake
        best_ld = None
        ld_mult = 1.0
        for ld in self.lake_days_by_species.get(species_id, ()):
            if ld.lake == lake_id:
                if (not ld.zones or best_zone in ld.zones) and (
                    sp.pref_time == "any" or ld.band == "any" or ld.band == sp.pref_time
                ):
                    if ld.multiplier > ld_mult:
                        ld_mult = ld.multiplier
                        best_ld = ld
        return {
            "lake_id": lake_id,
            "zone": best_zone,
            "zone_mult": z_mult,
            "bait": best_bait,
            "bait_mult": b_mult,
            "time_band": sp.pref_time,
            "time_mult": t_mult,
            "weather": best_weather,
            "weather_mult": w_mult,
            "lake_mult": lake_mult,
            "base_peak": base_peak,
            "tool_mult": tool_mult,
            "tool_notes": tool_notes,
            "lake_day": best_ld,
            "lake_day_mult": ld_mult,
            "max_peak": boosted_peak * ld_mult,
        }


def build_context() -> WikiContext:
    nc = load_content()
    gc = load_content_v2()
    bc = load_book_content(species_ids=SPECIES_BY_ID)
    raw_species = {row["id"]: row for row in CONTENT_V2_RAW["species.json"]["species"]}
    dex_number = {sp.id: idx + 1 for idx, sp in enumerate(SPECIES)}
    leg_ids = tuple(CONTENT_V2_RAW["legendaries.json"]["legendaries"])
    legendary_number = {row["id"]: idx + 1 for idx, row in enumerate(leg_ids)}
    bios = parse_character_bios()

    # Lake days per species
    ld_by_sp: dict[str, list] = {sp.id: [] for sp in SPECIES}
    for ld in LAKE_DAYS:
        for sid in LAKE_SPECIES_IDS[ld.lake]:
            sp = SPECIES_BY_ID[sid]
            boosted = (not ld.species and not ld.foods) or (sid in ld.species) or (sp.food in ld.foods)
            if boosted:
                ld_by_sp[sid].append(ld)

    # Quests referencing a specific species (or legendary)
    q_by_sp: dict[str, list[str]] = {sid: [] for sid in (*SPECIES_BY_ID, *LEGENDARY_DATA)}
    for qid, q in nc.quests.items():
        obj = q.get("objective")
        steps = obj if isinstance(obj, list) else [obj] if isinstance(obj, dict) else []
        for step in steps:
            if not isinstance(step, dict):
                continue
            if "species_id" in step and step["species_id"] in q_by_sp:
                if qid not in q_by_sp[step["species_id"]]:
                    q_by_sp[step["species_id"]].append(qid)
            for sid in step.get("species_ids", ()):
                if sid in q_by_sp and qid not in q_by_sp[sid]:
                    q_by_sp[sid].append(qid)

    dishes_by_food: dict[str, list] = {}
    for dish in DISHES.values():
        dishes_by_food.setdefault(dish.food, []).append(dish)

    ordinary = tuple(b for b in BAITS if b.id not in BAIT_RECIPES)
    recipes = tuple(b for b in BAITS if b.id in BAIT_RECIPES)

    return WikiContext(
        narrative=nc,
        gameplay=gc,
        book=bc,
        species_raw_by_id=raw_species,
        dex_number=dex_number,
        legendary_number=legendary_number,
        bios=bios,
        quests_by_species=q_by_sp,
        lake_days_by_species=ld_by_sp,
        dishes_by_food=dishes_by_food,
        ordinary_baits=ordinary,
        recipe_baits=recipes,
    )
