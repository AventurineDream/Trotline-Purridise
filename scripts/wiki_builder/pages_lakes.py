"""Generators for the Atlas of the Five Waters and the 5 individual Lake Guides."""

from __future__ import annotations

import math

from .loader import (
    BAIT_BY_ID,
    BAIT_RECIPES,
    BOAT_DATA,
    DISHES,
    LAKE_DAYS,
    LAKE_FULL_NAMES,
    LAKE_LOADING_QUIPS,
    LAKE_ORDER,
    LAKE_RATE_MULTIPLIERS,
    LAKE_SPECIES_IDS,
    LAKES,
    LEGENDARY_DATA,
    LOADING_QUIPS,
    PANTRY,
    SHINY_LABELS,
    SHINY_PALETTES,
    SPECIES_BY_ID,
    TIME_BAND_HOURS,
    TIME_BAND_SHORT,
    UNLOCK_AFTER_CHAPTER,
    LEGACY_BOATS,
    WEATHER_RESERVATIONS,
    WEEKDAYS,
    WikiContext,
    ZONE_NAME,
    ZONE_ORDER,
    _BOTTOOLS_CONSTS,
    fmt_depth_range,
    fmt_hour_24,
    fmt_weight_range,
    github_slug,
    m_to_ft,
    nav_bar,
    rgb_to_hex,
)


_LAKE_LORE = {
    "briar": {
        "subtitle": "A sheltered woodland lake of cypress knees, lily coves, warm morning mist, and hidden reed channels.",
        "overview": (
            "**Little Briar** is where every Skipper's journey begins. Tucked inside a dense procedural woodland, "
            "Briar Landing's planked promenade, finger piers, and lantern-lit service slip look out over calm coves "
            "where dragonflies work the sunny margins by day and fireflies pulse after dusk. **Grandmother Whiskers** "
            "keeps the kettle warm at Briar Landing and entrusts you with the landing's inherited **Fishypedia**."
        ),
        "special_mechanics": [
            "**The Reed Passage (`reeds`):** A real, dense reed bed along the western margin with three openings marked by Pip & Pebble's pennant stakes. Boats entering `reeds` slow to a gentle `0.6 m/s` crawl. Setting a trotline inside the reeds requires **[Frog Bot's Reed Anchor](../characters/bot.md#bot-tools)** (granted during Chapter 1, or $120) or the **Reed Skiff Dugout** (`reed_dugout`). Completing Chapter 1 permanently charts the Reed Passage on your map.",
            "**Prologue First-Bite Nudge:** On a brand-new morning during the Prologue, hook bite rates receive an `8.0×` boost until your very first fish is hooked so you never wait long for your first cork flag.",
            "**Classic Panfish, Catfish & Gar Fishery:** Home to all 36 foundational species—including six Briar specialties absent from Cedar Creek (`Smallmouth Bass`, `Striped Bass`, `Brown Bullhead`, `Blue Sucker`, `Black Buffalo`, and `Chain Pickerel`).",
        ],
    },
    "cedar": {
        "subtitle": "A sprawling, wind-brushed Texas reservoir of branching creek channels, dam riprap, and big open water.",
        "overview": (
            "**Cedar Creek Lake** is open from your very first morning alongside Little Briar. Its branching shoreline, "
            "islands, and bathymetric contours are recreated from the **Texas Water Development Board's 2017 survey** "
            "(compressed tenfold horizontally for cozy navigation while keeping real depths up to ~53 ft / 16 m). "
            "The main marina sits near Caney Creek with covered berths beside **Doc's Lonely Star Marina**, while "
            "**Trinidad Cove** preserves a quieter launch. Its fisheries profile—highlighted by booming **Hybrid Striped Bass (`2.6×`)**, "
            "**Blue Catfish (`2.4×`)**, **White Bass (`2.0×`)**, and **White Crappie (`1.9×`)** populations plus six Cedar-only baitfish and darters—"
            "is inspired by Texas Parks & Wildlife surveys."
        ),
        "special_mechanics": [
            "**Surveyed Bathymetry & Creek Channels:** Depth contours follow real reservoir topography, rewarding Depth Finder (`$95`) and Sonar Grid (`$150`) scouting along submerged creek channels and dam riprap.",
            "**Regional Population Multipliers:** Thirty of Briar's species share Cedar's waters with custom local abundance multipliers (`0.7×` to `2.6×`), while 6 Briar species do not occur here and 6 Cedar exclusives (`Inland Silverside`, `Bluntnose Minnow`, `River Carpsucker`, `Orangespotted Sunfish`, `Bigscale Logperch`, `Bullhead Minnow`) appear nowhere else.",
            "**The Marked Pool & Drift Buoys:** Home to yellow drift buoys leading to Doc Barnaby's lost blue jug, Señora Luz's evening lamp buoys around the calm Marked Pool, and Captain Maeve's four red-and-white practice buoys in Clear Creek coves.",
        ],
    },
    "flathead": {
        "subtitle": "A crystal-clear glacial alpine lake framed by golden larch, spruce, snow peaks, and a shifting thermocline.",
        "overview": (
            "**Flathead Alpine Lake** opens once you complete **Chapter 2** on Cedar Creek (pull your deployed lines and travel via the landing's **Lakes** tab). "
            "Inspired by Montana's Flathead and Glacier country, its teal-clear waters reach `131 ft (40 m)` in the glacial trench beneath snow-dusted peaks and autumn-gold larch forests. "
            "**Captain Huckleberry** hosts **Glacial Peak Outpost**, trading huckleberries, tall tales of his legendary burbot, and warm smoked trout."
        ),
        "special_mechanics": [
            "**Shifting Cold Layer (Thermocline):** Species tagged `cold` follow a 6-metre-thick cold band whose top depth shifts smoothly with the clock and weather: `d(h) = 12.0 + 3.0 * sin(2π(h - 15)/24) + Δweather` (`+1.5 m` in Snow Mist, `-1.0 m` in Clear sky; clamped between `3.0 m` and `32.0 m`). Setting hooks inside `[d, d + 6.0 m]` grants full `1.0×` bite rate; outside the band, `cold` species drop to `0.35×`. **[Clockwork Copper Sub's Thermocline Scanner](../characters/bot.md#bot-tools)** (granted free when talking to Huckleberry in Chapter 3) shows the exact cold-layer depth live on your HUD.",
            "**Snow Mist Chop & Gusts:** During `snow_mist`, icy chop trims boat top speed to `0.8×` unless your hull carries the `ice_hull` trait, and mountain gusts gently drift unanchored boats unless stabilized by `wind_steady` or **Glacial Smoked Trout** (`steady_scout` buff).",
            "**Protected Conservation Species:** Two Flathead residents—**Bull Trout** and **White Sturgeon** (plus **The Glacial Phantom**)—are `protected` and automatically released at the hook after recording their Book notes.",
        ],
    },
    "crater": {
        "subtitle": "A deep cobalt caldera with sheer volcanic walls, an obsidian cinder isle, steaming fumarole springs, and a sky-mirror surface.",
        "overview": (
            "**Crater Caldera** opens after completing **Chapter 3** on Flathead Alpine Lake. Inspired by Oregon's high volcanic calderas (procedurally generated; a natural caldera lake rather than a dammed reservoir), "
            "its indigo-cobalt basin plunges to `197 ft (60 m)` around an obsidian cinder island. Morning fog banks roll across the water—each secretly named by host **Sora the Obsidian** at **Caldera Rim Dock**—while warm mineral springs bubble along the vents and clear nights turn the still surface into a mirror of the stars."
        ),
        "special_mechanics": [
            "**Deep Caldera Thermocline:** Like Flathead, Crater has a cold thermocline layer for `cold`-tagged fish, centered deeper in the caldera: `d(h) = 18.0 + 4.0 * sin(2π(h - 15)/24) + Δweather` (`+1.5 m` in Fog, `-1.0 m` in Clear sky; clamped between `3.0 m` and `48.0 m`), spanning a `6.0 m` band (`[d, d + 6.0 m]`).",
            "**Warm Springs (`springs`) & Ember Grubs:** Crater introduces the `springs` habitat zone—geothermal vents teeming with specialty volcanic species—and stocks **Ember Grubs ($15/doz)** alongside **Trout Roe ($15/doz)** at Caldera Rim Dock.",
            "**Caldera Fog & Visibility:** Dense morning `fog` boosts fog-loving endemics (`Mistfin Dace`, `Fog Mudminnow` at `1.4×`) and gates **The Caldera Fire-Lizard**. Cooking **Cobalt Mineral Broth** thins fog within `150 m` of your boat for six game hours.",
        ],
    },
    "nebula": {
        "subtitle": "A gentle bioluminescent lagoon beyond the sky's reflection, where stardust dunes, floating lilies, and aurora currents drift.",
        "overview": (
            "**Starlight Nebula Lagoon** opens after completing **Chapter 4** at Crater Caldera, when Sora's survey reading reveals where the caldera's clear-night star reflection is *“deep enough to sail into.”* "
            "Once discovered, you can travel to and from **Cosmic Drift Station** from any landing at any hour. Hosted by enthusiastic cartographer **Professor Astra-9**, the Lagoon shimmers with violet-teal water, stardust dunes, reed lanes, flowing star-currents, and glowing aurora skies."
        ),
        "special_mechanics": [
            "**Drifting Starlight Currents (`current`) & Zero-G Winch:** Unanchored trotlines in Nebula's `current` lanes drift smoothly with the deterministic flow field (`0.5 m / game minute`, up to `60 m` from their set origin while respecting `16 m` spacing). Owning **[Astral Bot's Zero-G Winch ($400)](../characters/bot.md#bot-tools)** anchors lines against drift, grants a **`1.2×` bite bonus** to `current`-tagged species, and adds a floating-line flourish to every Legendary reveal.",
            "**Aurora Nights (`1.25×` Lagoon-Wide Boost):** Whenever the weather is `aurora` (including Saturday's all-day **Aurora Tide** Lake Day!), **every one of Nebula's 34 standard species receives at least a `1.25×` weather bite multiplier**.",
            "**Light-Reed Beds (`reeds`) & Star-Dust Bait:** Cosmic Drift Station stocks **Star-Dust ($18/doz)** and **Moon-Milk ($12)**, and features glowing `reeds` beds (accessible with Frog Bot's Reed Anchor or the Reed Skiff Dugout) plus **The Calm Reflection** where Chapter 5's *Settle In* finale unfolds.",
        ],
    },
}


def _slug_anchor(text: str) -> str:
    return github_slug(text)


def _thermocline_table(lake_id: str) -> list[str]:
    if lake_id not in _BOTTOOLS_CONSTS["COLD_LAYER"]:
        return []
    base, amp = _BOTTOOLS_CONSTS["COLD_LAYER"][lake_id]
    p_depths = LAKES[lake_id].get("placeholder_depths") or {}
    deepest = max((hi for _lo, hi in p_depths.values()), default=40.0)
    cap = 0.8 * deepest
    weathers = ("clear", "fair", "snow_mist") if lake_id == "flathead" else ("clear", "fair", "fog")
    w_Delta = _BOTTOOLS_CONSTS["COLD_WEATHER_M"]
    band_w = _BOTTOOLS_CONSTS["COLD_BAND_M"]

    rows = [
        "### Thermocline Cold-Layer Schedule (`cold` Species Guide)",
        "",
        f"On {LAKE_FULL_NAMES[lake_id]}, the top of the `{band_w:g} m` (`{m_to_ft(band_w):.1f} ft`) cold band follows `d(h) = {base:g} + {amp:g} * sin(2π(h - 15)/24) + Δweather`:",
        "",
        "| Clock Time | " + " | ".join(f"**{w.replace('_', ' ').title()}** Band (`1.0×`)" for w in weathers) + " |",
        "| --- | " + " | ".join("---" for _ in weathers) + " |",
    ]
    for h, label in ((6, "06:00 AM (Dawn)"), (9, "09:00 AM (Morning)"), (15, "03:00 PM (Afternoon)"), (21, "09:00 PM (Evening Peak)"), (3, "03:00 AM (Pre-Dawn Shallowest)")):
        cells = []
        for w in weathers:
            d = base + amp * math.sin(2 * math.pi * (h - 15.0) / 24.0) + w_Delta.get(w, 0.0)
            d = min(max(d, 3.0), cap)
            cells.append(f"{fmt_depth_range(round(d, 1), round(d + band_w, 1))}")
        rows.append(f"| `{label}` | " + " | ".join(cells) + " |")
    rows.append("")
    return rows


def _render_lake_page(ctx: WikiContext, lake_id: str) -> str:
    lk = LAKES[lake_id]
    lore = _LAKE_LORE[lake_id]
    idx = LAKE_ORDER.index(lake_id)
    prev_link = (
        f"[← {LAKE_FULL_NAMES[LAKE_ORDER[idx - 1]]}]({LAKE_ORDER[idx - 1]}.md)"
        if idx > 0
        else "[← Atlas of the Five Waters](README.md)"
    )
    next_link = (
        f"[{LAKE_FULL_NAMES[LAKE_ORDER[idx + 1]]} →]({LAKE_ORDER[idx + 1]}.md)"
        if idx + 1 < len(LAKE_ORDER)
        else "[Master Pescapedia →](../fish/README.md)"
    )

    host_row = next(r for r in ctx.gameplay.roster.values() if r["role"] == "host" and r["lake"] == lake_id)
    water_cats = [r for r in ctx.gameplay.roster.values() if r["role"] == "water" and r["lake"] == lake_id]
    day_cats = [r for r in water_cats if r["slot"] == "day"]
    night_cats = [r for r in water_cats if r["slot"] == "night"]

    sids = LAKE_SPECIES_IDS[lake_id]
    exclusives = [sid for sid in sids if len(SPECIES_BY_ID[sid].lakes) == 1]
    local_legs = [(lid, lg) for lid, lg in LEGENDARY_DATA.items() if lg["lake"] == lake_id]
    local_pantry = [p for p in PANTRY.values() if p.lake == lake_id]
    local_dishes = [d for d in DISHES.values() if PANTRY[d.ingredient].lake == lake_id]
    local_baits = [b for b in ctx.ordinary_baits if lake_id in b.sold_at and "all" not in b.sold_at]
    local_recipes = [
        (bid, rec) for bid, rec in BAIT_RECIPES.items() if PANTRY[rec.ingredient].lake == lake_id
    ]
    exclusive_boats = [b for b in BOAT_DATA if lake_id in b.get("sold_at", ())]
    local_days = [ld for ld in LAKE_DAYS if ld.lake == lake_id]
    local_res = [r for r in WEATHER_RESERVATIONS if r.lake == lake_id]

    unlock_ch = lk["unlock_chapter"]
    unlock_str = "Open from the start of a new game" if unlock_ch == 0 else f"Completing **Chapter {unlock_ch}** of *[The Book of Five Waters](../quests/story-walkthrough.md)*"

    pal = lk["palette"]
    pal_str = f"Water `{rgb_to_hex(pal['water'])}` · Shore `{rgb_to_hex(pal['land'])}`"

    leg_str = ", ".join(
        f"**[L{ctx.legendary_number[lid]:02d} {lg['name']}](../legendaries/{lid}.md)** ({lg['kind']})"
        for lid, lg in local_legs
    )
    pantry_str = ", ".join(f"**{p.name}** (${p.price:g})" for p in local_pantry)
    dishes_str = ", ".join(f"**{d.name}** (Ch. {d.chapter})" for d in local_dishes)
    baits_str = (
        ", ".join(f"**{b.name}** (${b.price:g}/doz)" for b in local_baits)
        if local_baits
        else "Stocks the 6 core baits (Nightcrawlers, Chicken Liver, Cut Shad, Live Minnows, Crawfish, Dough Balls)"
    )
    boats_str = (
        ", ".join(f"**{b['name']}** (${b['price']:,})" for b in exclusive_boats)
        if exclusive_boats
        else "None (sells all unlocked universal fleet models)"
    )
    days_str = ", ".join(f"**{ld.name}** ({WEEKDAYS[ld.weekday]})" for ld in local_days)

    lines = [
        nav_bar(".."),
        "",
        f"{prev_link} · **[Five Waters Atlas](README.md)** · {next_link}",
        "",
        f"# {LAKE_FULL_NAMES[lake_id]}",
        "",
        f"*{lore['subtitle']}*",
        "",
        lore["overview"],
        "",
        "## Water Profile",
        "",
        "| Attribute | Details |",
        "| --- | --- |",
        f"| **Lake ID** | `{lake_id}` |",
        f"| **Region / Setting** | {lk['region']} |",
        f"| **Landing Hub** | **{lk['landing']}** |",
        f"| **Landing Host** | **[{host_row['name']}](../characters/README.md#{_slug_anchor(host_row['name'])})** |",
        f"| **How to Unlock** | {unlock_str} |",
        f"| **Arrival Caption** | *“{lk['travel_caption']}”* |",
        f"| **Standard Species** | `{len(sids)}` catchable (`{len(exclusives)}` exclusive to {LAKE_FULL_NAMES[lake_id]}) |",
        f"| **Legendaries** | {leg_str} |",
        f"| **Resident Neighbors** | `1` Host + `{len(day_cats)}` Day Encounters + `{len(night_cats)}` Night Encounter(s) |",
        f"| **Host Specialty Ingredient** | {pantry_str} (+ **Kibble Tin** $3) |",
        f"| **Host Taught Dishes** | {dishes_str} |",
        f"| **Specialty Shop Baits** | {baits_str} |",
        f"| **Landing-Exclusive Boats** | {boats_str} |",
        f"| **Weekly Lake Days** | {days_str} |",
        "| **Sunday Cookout** | Sundays `5:00 PM – 8:00 PM (17:00–20:00)` on the landing piers |",
        f"| **Map Palette** | {pal_str} |",
        "",
        "---",
        "",
        "## Signature Mechanics & Fishing Tips",
        "",
    ]
    for bullet in lore["special_mechanics"]:
        lines.append(f"- {bullet}")
    lines.append("")

    # Habitat zones table
    p_depths = lk.get("placeholder_depths") or {}
    lines.extend(
        [
            "---",
            "",
            "## Habitat Zones & Soundings",
            "",
            "| Canonical Zone | Local Chart Name | Soundings / Typical Depth | Top Local Species & Notes |",
            "| --- | --- | --- | --- |",
        ]
    )
    for zid in lk["zone_ids"]:
        local_name = ctx.zone_label(lake_id, zid)
        if zid == "landing":
            d_str = fmt_depth_range(*p_depths["landing"]) if "landing" in p_depths else "Dockside slip & service marina"
            lines.append(f"| `{zid}` | **{local_name}** | {d_str} | Main service slip, shop, kitchen, Boat & Lakes travel menu (`E` / `A`). No lines set inside the slip. |")
            continue
        if zid in p_depths:
            d_str = fmt_depth_range(p_depths[zid][0], p_depths[zid][1])
        elif lake_id == "briar":
            briar_est = {
                "inlet": (0.8, 3.5),
                "flats": (0.5, 2.8),
                "lilies": (0.4, 2.4),
                "cypress": (0.7, 3.6),
                "rocks": (1.2, 5.2),
                "deep": (4.0, 9.5),
                "open": (2.2, 6.5),
                "reeds": (0.5, 2.2),
            }
            d_str = fmt_depth_range(*briar_est[zid]) if zid in briar_est else "Varied contour"
        elif lake_id == "cedar":
            cedar_est = {
                "inlet": (1.0, 6.5),
                "flats": (0.6, 3.8),
                "lilies": (0.5, 3.2),
                "cypress": (0.8, 4.5),
                "rocks": (1.8, 9.5),
                "deep": (8.0, 16.2),
                "open": (3.5, 12.0),
            }
            d_str = fmt_depth_range(*cedar_est[zid]) if zid in cedar_est else "TWDB survey grid"
        else:
            neb_est = {
                "inlet": (1.0, 10.0),
                "flats": (0.5, 5.0),
                "lilies": (0.4, 4.0),
                "cypress": (0.8, 6.0),
                "rocks": (1.5, 16.0),
                "deep": (12.0, 45.0),
                "open": (3.0, 25.0),
                "reeds": (0.5, 3.5),
                "current": (2.0, 22.0),
            }
            d_str = fmt_depth_range(*neb_est[zid]) if zid in neb_est else "Lagoon contour"

        # Top 4 species matching this zone on this lake
        zone_fish = [
            SPECIES_BY_ID[sid]
            for sid in sids
            if ctx.top_zones_for_lake(sid, lake_id) and ctx.top_zones_for_lake(sid, lake_id)[0][0] == zid
        ]
        sample_names = ", ".join(f"[{s.name}](../fish/species/{s.id}.md)" for s in zone_fish[:4])
        if len(zone_fish) > 4:
            sample_names += f" (+{len(zone_fish) - 4} more)"
        if not sample_names:
            sample_names = "Mixed cruising species"
        if zid == "reeds":
            sample_names += " *(Requires Reed Anchor or Reed Skiff Dugout)*"
        elif zid == "current":
            sample_names += " *(Drifts up to 60 m unless Zero-G Winch is owned)*"
        lines.append(f"| `{zid}` | **{local_name}** | {d_str} | {sample_names} |")

    lines.append("")
    lines.extend(_thermocline_table(lake_id))

    # Named Areas & Quest Waypoints (inside spoiler details for secret/story spots)
    areas = lk.get("areas", ())
    waypoints = lk.get("waypoints", ())
    if areas or waypoints:
        lines.extend(
            [
                "### Charted Areas & Story Waypoints",
                "",
                "<details>",
                "<summary><strong>Reveal Named Quest Places & Coordinates (Story / Legendary Spoilers)</strong></summary>",
                "",
                "| Place ID | Name | Kind | Coordinates & Radius | Purpose |",
                "| --- | --- | --- | --- | --- |",
            ]
        )
        for a in areas:
            ring = f"`r = {a['inner_r']:g}–{a['r']:g} m`" if "inner_r" in a else f"`r = {a['r']:g} m`"
            purpose = {
                "landing_edge": "Prologue first trotline zone & **Old Lantern** night fishing area",
                "marked_pool": "Chapter 2 catfish pool & **The Spillway Monster** heavy-line basin",
                "safe_cove_1": "Chapter 4 sheltered cove for waiting out Crater fog",
                "safe_cove_2": "Chapter 4 sheltered cove for waiting out Crater fog",
                "safe_cove_3": "Chapter 4 sheltered cove for waiting out Crater fog",
                "calm_reflection": "Chapter 5 *Settle In* stillness spot for **The Celestial Star-Whale**",
            }.get(a["id"], "Quest area")
            lines.append(
                f"| `{lake_id}:{a['id']}` | **{a['name']}** | Named Area | `({a['x']:g}, {a['z']:g})`, {ring} | {purpose} |"
            )
        for wp in waypoints:
            purpose = "Story / side-quest buoy or scout marker"
            if wp["id"].startswith("reed_edge"):
                purpose = "Chapter 1 pennant stake along Pip & Pebble's Reed Passage"
            elif wp["id"].startswith("drift_buoy"):
                purpose = "Chapter 2 yellow drift trail leading to Doc's lost blue jug"
            elif wp["id"].startswith("lamp_buoy"):
                purpose = "Señora Luz's evening lamp buoy around the Marked Pool (`wc_senora_luz_a`)"
            elif wp["id"].startswith("practice_buoy"):
                purpose = "Captain Maeve's red-and-white buoy course (`wc_captain_maeve_b`)"
            elif wp["id"] == "survey_marker":
                purpose = "Chapter 4 Sora's orange survey spar & Bot's collar-knot moment"
            lines.append(
                f"| `{lake_id}:{wp['id']}` | **{wp['name']}** | Waypoint | `({wp['x']:g}, {wp['z']:g})`, `r = {wp['r']:g} m` | {purpose} |"
            )
        lines.extend(["", "</details>", ""])

    # Weekly Lake Days & Weather Reservations
    lines.extend(
        [
            "---",
            "",
            "## Weekly Lake Days & Weather Windows",
            "",
            "| Weekday | Lake Day | Active Band | Multiplier | Boosted Fish & Zones | Weather / Visual Bias |",
            "| --- | --- | --- | ---: | --- | --- |",
        ]
    )
    for ld in local_days:
        if ld.species:
            targets = ", ".join(SPECIES_BY_ID[sid].name for sid in ld.species)
        elif ld.foods:
            targets = f"All `{', '.join(ld.foods)}` food-group species"
        else:
            targets = "All local species"
        if ld.zones:
            targets += " in " + ", ".join(f"*{ctx.zone_label(lake_id, z)}*" for z in ld.zones)
        biases = []
        if ld.weather_bias == "fog_clear":
            biases.append("06:00 Fog → 07:00 Clear")
        elif ld.weather_bias:
            biases.append(f"Forces `{ld.weather_bias.replace('_', ' ')}`")
        if ld.fireflies:
            biases.append("Extra evening fireflies")
        bias_str = "; ".join(biases) if biases else "Standard forecast"
        lines.append(
            f"| **{WEEKDAYS[ld.weekday]}** | **{ld.name}** | {TIME_BAND_HOURS[ld.band]} | `{ld.multiplier:g}×` | {targets} | {bias_str} |"
        )
    lines.append("")
    if local_res:
        lines.append("**Daily Forecast Weather Reservations** (guaranteed rare-weather opportunities seeded into every day's plan):")
        lines.append("")
        for res in local_res:
            w_opts = " or ".join(f"`{w}`" for w in res.weathers)
            lines.append(f"- `{res.start_hour:02d}:00–{res.end_hour:02d}:00`: reserves {w_opts} so weather-dependent species and Watch Cards never starve.")
        lines.append("")

    # Regional Fish Roster
    lines.extend(
        [
            "---",
            "",
            "## Regional Fish Roster",
            "",
            f"**{len(sids)} standard species** swim in {LAKE_FULL_NAMES[lake_id]}. `★` marks species found **exclusively** in this water.",
            "",
            "| # | Species | Folk Name | Local Rate | Weight | $/lb | Time | Depth | Best Local Zone | Best Bait | ✦ Shiny |",
            "| ---: | --- | --- | ---: | --- | ---: | --- | --- | --- | --- | --- |",
        ]
    )
    for sid in sorted(sids, key=lambda s: ctx.dex_number[s]):
        sp = SPECIES_BY_ID[sid]
        num = ctx.dex_number[sid]
        excl = " ★" if len(sp.lakes) == 1 else ""
        l_mult = LAKE_RATE_MULTIPLIERS[lake_id].get(sid, 1.0)
        rate_col = f"`{sp.rate * l_mult:.4f}`" + (f" (`{l_mult:g}×`)" if abs(l_mult - 1.0) > 1e-6 else "")
        price_col = "Protected" if "protected" in sp.tags else f"${sp.price:.2f}"
        z_list = ctx.top_zones_for_lake(sid, lake_id)
        best_z = ctx.zone_label(lake_id, z_list[0][0]) if z_list else "Open"
        b_list = ctx.top_ordinary_baits(sid)
        best_b = BAIT_BY_ID[b_list[0][0]].name if b_list else "Any"
        s_hex = rgb_to_hex(SHINY_PALETTES[sp.shiny][1])
        lines.append(
            f"| `#{num:03d}` | **[{sp.name}](../fish/species/{sid}.md)**{excl} | *{sp.folk_name or sp.name}* | {rate_col} | {fmt_weight_range(sp.min_lb, sp.max_lb)} | {price_col} | {TIME_BAND_SHORT[sp.pref_time]} | {m_to_ft(sp.depth[0]):.0f}–{m_to_ft(sp.depth[1]):.0f} ft | {best_z} | {best_b} | `{s_hex}` {SHINY_LABELS[sp.shiny]} |"
        )

    # Local Legendaries
    lines.extend(
        [
            "",
            "---",
            "",
            "## Local Legendaries",
            "",
            "| # | Legendary | Kind | Nominal Weight | Clue Teller |",
            "| ---: | --- | --- | ---: | --- |",
        ]
    )
    for lid, lg in local_legs:
        wt = f"{lg['weight_lb']:g} lb" if lg["weight_lb"] is not None else "Witnessed"
        lines.append(
            f"| `L{ctx.legendary_number[lid]:02d}` | **[{lg['name']}](../legendaries/{lid}.md)** | {lg['kind'].title()} | {wt} | **{lg['teller']}** |"
        )
    lines.extend(
        [
            "",
            "<details>",
            f"<summary><strong>Reveal {LAKE_FULL_NAMES[lake_id]} Legendary Catch & Sighting Conditions (Spoilers)</strong></summary>",
            "",
        ]
    )
    for lid, lg in local_legs:
        loc = lg.get("area_id") or ", ".join(ctx.zone_label(lake_id, z) for z in lg.get("zones", ()))
        if ":" in loc:
            loc = ctx.place_label(loc)
        wea = "Rain within last 6h" if lg.get("recent_rain") else (", ".join(lg["weathers"]) or "Any weather")
        b_txt = BAIT_BY_ID[lg["bait"]].name if lg.get("bait") else "No bait (Witnessed)"
        lines.append(
            f"- **[{lg['name']}](../legendaries/{lid}.md):** {loc} · `{lg['start_hour']:02d}:00–{lg['end_hour']:02d}:00` · Weather: {wea} · Bait: **{b_txt}** · Gate: *{lg['gate_desc']}*"
        )
    lines.extend(["", "</details>", ""])

    # Resident Cats & Schedules
    lines.extend(
        [
            "---",
            "",
            "## Resident Cat Neighbors & Schedules",
            "",
            f"Each game day (`06:00` to `06:00`), **{host_row['name']}** tends **{lk['landing']}** permanently, while `3` of the `{len(day_cats)}` Day cats rotate onto the water (`06:00–20:00`, seeded round-robin so every neighbor appears at least once every 3 days) and `1` Night cat watches from `20:00–04:00`. Any cat needed for an active `talk_to` step or ready quest turn-in is automatically pinned onto the water! On **Sundays from 5:00 PM to 8:00 PM (`17:00–20:00`)**, the entire cast gathers on the landing piers for the weekly cookout.",
            "",
            "| Cat | Role & Schedule | Anchor Zone | Watercraft | Quests & Clues |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    all_local_cats = [host_row, *day_cats, *night_cats]
    boat_names = {b["id"]: b["name"] for b in BOAT_DATA}
    for cat in all_local_cats:
        slot_lbl = (
            "Permanent Host (Landing)"
            if cat["role"] == "host"
            else ("Day Pool (`06:00–20:00`)" if cat["slot"] == "day" else "Night Pool (`20:00–04:00`)")
        )
        anc = ctx.zone_label(lake_id, cat["anchor"])
        b_lbl = boat_names.get(cat["boat"], cat["boat"].replace("_", " ").title()) if cat["boat"] else "Landing Pier"
        q_links = []
        for qid in cat["quests"]:
            if qid in ctx.narrative.quests:
                qt = ctx.narrative.quests[qid]["title"]
                q_links.append(f"[{qt}](../quests/side-quests.md#{_slug_anchor(qt)})")
        # Check if clue teller
        clues = [lg["name"] for lg in LEGENDARY_DATA.values() if lg["teller"] == cat["name"]]
        if clues:
            q_links.append(f"*Clue: {', '.join(clues)}*")
        lines.append(
            f"| **[{cat['name']}](../characters/README.md#{_slug_anchor(cat['name'])})** | {slot_lbl} | {anc} | {b_lbl} | {' · '.join(q_links)} |"
        )

    lines.extend(
        [
            "",
            "**Visiting Travelers:**",
            "- **[Postmaster Pounce](../characters/README.md#postmaster-pounce):** Visits one unlocked lake per day (`08:00–16:00`) at the mail mooring, delivering Friend letters.",
            "- **[Tinker Thistle](../characters/README.md#tinker-thistle):** Moors at your active lake every **Saturday (`10:00–18:00`)** with hull paints, trims, and jokes.",
            "",
            "---",
            "",
            "## Local Kitchen, Recipe Baits & Fleet",
            "",
        ]
    )
    for p in local_pantry:
        lines.append(f"- **Host Pantry Specialty:** **{p.name}** (`${p.price:g}`, max `20` in pantry) sold by **{host_row['name']}**.")
    for d in local_dishes:
        lines.append(
            f"- **Chapter {d.chapter} Dish:** **[{d.name}](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× {d.food}` fish + `1× {PANTRY[d.ingredient].name}`) — {d.blurb}"
        )
    for bid, rec in local_recipes:
        parents = " + ".join(BAIT_BY_ID[p].name for p in rec.parents)
        lines.append(
            f"- **Local Recipe Bait:** **[{BAIT_BY_ID[bid].name}](../equipment/baits-and-kitchen.md#recipe-baits)** (`{parents} + {PANTRY[rec.ingredient].name}` → `12` pieces), taught by **{ctx.cat_name(rec.teller)}**."
        )
    if exclusive_boats:
        for b in exclusive_boats:
            ch = 0 if b["id"] in LEGACY_BOATS else UNLOCK_AFTER_CHAPTER[b["tier"]]
            ch_txt = "from start" if ch == 0 else f"after Chapter {ch}"
            lines.append(
                f"- **Landing-Exclusive Boat:** **[{b['name']}](../equipment/boats-and-gear.md#complete-24-boat-fleet-table)** (`${b['price']:,}`, Tier {b['tier']}, unlocks {ch_txt}) — {b['blurb']}"
            )

    # Loading quips
    quips = LAKE_LOADING_QUIPS.get(lake_id, ())
    if quips:
        lines.extend(["", "---", "", f"## {LAKE_FULL_NAMES[lake_id]} Loading-Card Quips", ""])
        for q in quips:
            lines.append(f"- *“{q}”*")

    lines.extend(["", "---", "", f"{prev_link} · **[Five Waters Atlas](README.md)** · {next_link}", ""])
    return "\n".join(lines)


def render_lakes_atlas(ctx: WikiContext) -> str:
    """Generate ``wiki/lakes/README.md`` — Atlas of the Five Waters."""
    lines = [
        nav_bar(".."),
        "",
        "# Atlas of the Five Waters",
        "",
        "*Trotline Purridise* spans **five distinct, separately loaded waters**. You begin with **Little Briar** and **Cedar Creek Lake** open from your very first morning, and unlock the remaining three waters as you gather notes for *[The Book of Five Waters](../quests/story-walkthrough.md)*.",
        "",
        "## How Lake Travel Works",
        "",
        "1. **Pull Deployed Trotlines First:** Before traveling to another water, haul and coil any trotlines you currently have soaking on the lake (`E` / `A` → Pull line). Unused hooks refund their bait directly back into your bait box.",
        "2. **Dock at the Landing (`E` / `A` → Lakes Tab):** Nose into the landing slip, open the landing menu, switch to the **Lakes** tab (`A/D` or D-pad), and select your destination.",
        "3. **Everything Travels With You:** Your cash, livewell catches, coiled trotlines, bait box stock, pantry ingredients, gear upgrades, owned boats (and each powered boat's individual fuel level), journal records, and two-week weather forecasts travel seamlessly across every water.",
        "",
        "---",
        "",
        "## The Five Waters at a Glance",
        "",
        "| # | Water | Landing Hub & Host | Unlock | Species (Excl.) | Legendaries | Signature Features |",
        "| ---: | --- | --- | --- | ---: | ---: | --- |",
    ]
    sigs = {
        "briar": "Reed Passage (`reeds`), lily coves, cypress shore, warm mist",
        "cedar": "TWDB survey contours, creek channels, Marked Pool, `2.6×` hybrid stripers",
        "flathead": "Alpine snow mist (`0.8×` non-ice hulls), shifting `12 m` cold thermocline",
        "crater": "Volcanic `springs`, morning fog banks, `18 m` deep thermocline, sky mirror",
        "nebula": "Drifting `current` lanes, `1.25×` aurora nights, glowing `reeds`, Calm Reflection",
    }
    for idx, lid in enumerate(LAKE_ORDER, 1):
        lk = LAKES[lid]
        host = next(r for r in ctx.gameplay.roster.values() if r["role"] == "host" and r["lake"] == lid)
        sids = LAKE_SPECIES_IDS[lid]
        excl = sum(1 for s in sids if len(SPECIES_BY_ID[s].lakes) == 1)
        legs = sum(1 for lg in LEGENDARY_DATA.values() if lg["lake"] == lid)
        unl = "Open at start" if lk["unlock_chapter"] == 0 else f"After Chapter {lk['unlock_chapter']}"
        lines.append(
            f"| `{idx}` | **[{LAKE_FULL_NAMES[lid]}]({lid}.md)** | **{lk['landing']}** · {host['name']} | {unl} | `{len(sids)}` (`{excl}`) | `{legs}` | {sigs[lid]} |"
        )

    # Habitat Zone Cross-Reference Matrix across all 5 lakes
    lines.extend(
        [
            "",
            "---",
            "",
            "## Habitat Zone Cross-Reference Matrix",
            "",
            "Each water maps shared canonical habitat IDs to local geographical features on your chart (`Tab` / `Back`). Use this matrix to translate any quest or Pescapedia habitat note into its local chart label:",
            "",
            "| Canonical ID | Base Name | Little Briar | Cedar Creek | Flathead Alpine | Crater Caldera | Starlight Nebula |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    all_zones = list(ZONE_ORDER) + [z for z in ("springs", "current") if z not in ZONE_ORDER]
    for zid in all_zones:
        if zid == "shore":
            continue
        cells = []
        for lid in LAKE_ORDER:
            if zid in LAKES[lid]["zone_ids"]:
                cells.append(ctx.zone_label(lid, zid))
            else:
                cells.append("—")
        lines.append(f"| `{zid}` | **{ZONE_NAME.get(zid, zid.title())}** | " + " | ".join(cells) + " |")

    # Shared Loading Quips
    lines.extend(
        [
            "",
            "---",
            "",
            "## Shared Loading-Card Quips",
            "",
            "In addition to each water's own 12+ local quips (listed at the foot of each lake's page), these shared lines appear across every water without repeating twice in a row:",
            "",
        ]
    )
    for q in LOADING_QUIPS:
        lines.append(f"- *“{q}”*")
    lines.append("")
    return "\n".join(lines)


def generate_lake_pages(ctx: WikiContext) -> dict[str, str]:
    pages = {"lakes/README.md": render_lakes_atlas(ctx)}
    for lid in LAKE_ORDER:
        pages[f"lakes/{lid}.md"] = _render_lake_page(ctx, lid)
    return pages
