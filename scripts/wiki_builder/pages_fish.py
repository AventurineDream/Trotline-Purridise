"""Generators for the Pescapedia master index, Shiny Dex, and 144 Bulbapedia-style species pages."""

from __future__ import annotations

from .loader import (
    BAIT_BY_ID,
    BAIT_FALLBACK_MULTIPLIER,
    BAIT_RECIPES,
    FAMILY_LABELS,
    FOOD_GROUP_LABELS,
    LAKE_FULL_NAMES,
    LAKE_ORDER,
    LAKE_RATE_MULTIPLIERS,
    LAKE_SPECIES_IDS,
    LAKES,
    LEGENDARY_DATA,
    PANTRY,
    SHINY_LABELS,
    SHINY_PALETTES,
    SPECIES,
    SPECIES_BY_ID,
    TAG_LABELS,
    TIME_BAND_HOURS,
    TIME_BAND_SHORT,
    WEEKDAYS,
    WikiContext,
    ZONE_FALLBACK_MULTIPLIER,
    _BOTTOOLS_CONSTS,
    fmt_depth_range,
    fmt_dollars,
    fmt_weight,
    fmt_weight_range,
    github_slug,
    hex_chip,
    m_to_ft,
    nav_bar,
    rgb_to_hex,
    weather_mult,
)
from fishing.data import time_mult


_REP_HOUR = {"dawn": 6.5, "day": 12.0, "dusk": 18.5, "night": 23.0}


def _slug_anchor(text: str) -> str:
    return github_slug(text)


def _sold_at_label(sold_at: tuple[str, ...]) -> str:
    if "all" in sold_at:
        return "All landings"
    if not sold_at:
        return "Crafted in Kitchen / Galley"
    return ", ".join(LAKE_FULL_NAMES.get(lk, lk) for lk in sold_at)


def _tier_label(raw_row: dict, rate: float) -> str:
    tier = raw_row.get("tier")
    if tier:
        names = {
            "C": "Common (`C`)",
            "U": "Uncommon (`U`)",
            "R": "Rare (`R`)",
            "V": "Very Rare (`V`)",
        }
        return names.get(tier, f"Tier `{tier}`")
    if rate >= 0.04:
        return "Abundant (Legacy)"
    if rate >= 0.02:
        return "Common (Legacy)"
    if rate >= 0.008:
        return "Uncommon (Legacy)"
    return "Rare (Legacy)"


def _render_species_page(ctx: WikiContext, index: int) -> str:
    sp = SPECIES[index]
    num = index + 1
    raw = ctx.species_raw_by_id[sp.id]
    look = raw["look"]
    rumor = ctx.book.rumors[sp.id]
    protected = "protected" in sp.tags

    prev_link = (
        f"[← #{index:03d} {SPECIES[index - 1].name}]({SPECIES[index - 1].id}.md)"
        if index > 0
        else "[← Master Pescapedia](../README.md)"
    )
    next_link = (
        f"[#{index + 2:03d} {SPECIES[index + 1].name} →]({SPECIES[index + 1].id}.md)"
        if index + 1 < len(SPECIES)
        else "[Legendaries (L01 Old Lantern) →](../../legendaries/old_lantern.md)"
    )

    lake_links = []
    for lk in sp.lakes:
        mult = LAKE_RATE_MULTIPLIERS[lk].get(sp.id, 1.0)
        suffix = f" ({mult:g}× local rate)" if abs(mult - 1.0) > 1e-6 else ""
        lake_links.append(f"[{LAKE_FULL_NAMES[lk]}](../../lakes/{lk}.md){suffix}")

    shiny_rgb = SHINY_PALETTES[sp.shiny]
    shiny_chips = " · ".join(
        [
            f"Back `{rgb_to_hex(shiny_rgb[0])}`",
            f"Flank `{rgb_to_hex(shiny_rgb[1])}`",
            f"Belly `{rgb_to_hex(shiny_rgb[2])}`",
        ]
    )
    norm_colors = look["colors"]
    norm_chips = " · ".join(
        [
            f"Back `{rgb_to_hex(norm_colors['top'])}`",
            f"Flank `{rgb_to_hex(norm_colors['side'])}`",
            f"Belly `{rgb_to_hex(norm_colors['belly'])}`",
        ]
    )

    trophy_low = sp.min_lb + (sp.max_lb - sp.min_lb) * 0.84
    if protected:
        price_str = "Protected ($0.00 — Automatically released)"
        prime_range_str = "Not sold (conservation release)"
        shiny_price_str = "Protected ($0.00 — Automatically released; records ✦ Shiny Trophy)"
    else:
        min_val = round(sp.price * sp.min_lb, 2)
        max_val = round(sp.price * sp.max_lb, 2)
        price_str = f"${sp.price:.2f} / lb (Good: ${sp.price * 0.72:.2f}/lb · Tired: ${sp.price * 0.42:.2f}/lb)"
        prime_range_str = f"${min_val:.2f} – ${max_val:.2f} (Prime 1.0×)"
        shiny_price_str = f"${sp.price * 3:.2f} / lb (Prime ✦ Shiny: ${min_val * 3:.2f} – ${max_val * 3:.2f})"

    tags_str = ", ".join(TAG_LABELS.get(t, f"`{t}`") for t in sp.tags) if sp.tags else "None"

    eligible_dishes = []
    if not protected and sp.food != "none":
        for d in (*ctx.dishes_by_food.get(sp.food, ()), *ctx.dishes_by_food.get("any", ())):
            eligible_dishes.append(f"[{d.name}](../../equipment/baits-and-kitchen.md#{_slug_anchor(d.name)})")
    food_str = FOOD_GROUP_LABELS.get(sp.food, sp.food.title())
    if eligible_dishes:
        food_str += f" ({', '.join(eligible_dishes)})"

    lines = [
        nav_bar("../.."),
        "",
        f"{prev_link} · **[Pescapedia Index](../README.md)** · **[Shiny Dex](../shinies.md)** · {next_link}",
        "",
        f"# #{num:03d} — {sp.name}",
        "",
        f"*Cat Folk Name: **“{sp.folk_name or sp.name}”** · Family: **{FAMILY_LABELS.get(look['family'], look['family'].title())}** (`{look['family']}`)*",
        "",
    ]

    if protected:
        lines.extend(
            [
                "> [!IMPORTANT]",
                f"> **Protected Species:** {sp.name} is a protected conservation fish. When hooked, it is immediately recorded in your Inherited Book (including weight records and any **✦ Shiny** Trophy credit) and kindly released back into the water. It is never placed in the livewell, sold, or cooked.",
                "",
            ]
        )

    lines.extend(
        [
            "## Species Profile",
            "",
            "| Attribute | Value |",
            "| --- | --- |",
            f"| **Pescapedia #** | `#{num:03d}` (ID: `{sp.id}`) |",
            f"| **Folk Name** | *{sp.folk_name or sp.name}* (shown before your first catch) |",
            f"| **Anatomical Family** | {FAMILY_LABELS.get(look['family'], look['family'].title())} (`{look['family']}`) |",
            f"| **Rarity / Base Bite Rate** | {_tier_label(raw, sp.rate)} — `{sp.rate:g}` bites / game hour |",
            f"| **Native Waters** | {', '.join(lake_links)} |",
            f"| **Preferred Time** | {TIME_BAND_HOURS[sp.pref_time]} |",
            f"| **Preferred Depth** | {fmt_depth_range(sp.depth[0], sp.depth[1])} |",
            f"| **Weight Range** | {fmt_weight_range(sp.min_lb, sp.max_lb)} |",
            f"| **Trophy Roll** | `{sp.trophy * 100:g}%` chance per bite → **{fmt_weight_range(trophy_low, sp.max_lb)}** (`84%–100%` of span) |",
            f"| **Market Price** | {price_str} |",
            f"| **Prime Catch Value** | {prime_range_str} |",
            f"| **✦ Shiny Variant** | **{SHINY_LABELS[sp.shiny]}** (`{sp.shiny}`) — {shiny_chips} |",
            f"| **✦ Shiny Value (3×)** | {shiny_price_str} |",
            f"| **Field Palette** | {norm_chips} |",
            f"| **Behavior Tags** | {tags_str} |",
            f"| **Kitchen Food Group** | {food_str} |",
            "",
            "---",
            "",
            "## Inherited Book Entry",
            "",
            "### *What we heard* (Attributed Cat Folklore)",
            "",
            f"> *“{rumor.text}”*",
            f"> — **{rumor.teller}**",
            "",
            "### *Field Guide Description*",
            "",
            f"> {sp.blurb}",
            "",
            "### Book Stage Progression",
            "",
            "| Catches | Book Stage | What Unlocks on the Page |",
            "| ---: | --- | --- |",
            f"| `0` | **Rumor** | Displays silhouette, folk name (*{sp.folk_name or sp.name}*), and {rumor.teller}'s rumor. |",
            f"| `1` | **Identified** | Reveals true name (**{sp.name}**), painted watercolor card, and first catch observation. |",
            "| `3` | **Bait Known** | Stamps confirmed bait notes alongside your catch history. |",
            "| `5` | **Verified** | Completes *What we found* verification, counts toward the *Pescapedia* rename, and unlocks **Track Shiny** (`50`-catch pity guarantee). |",
            "| `10` | **Mastered** | Earns the final Mastered stamp on the species page. |",
            "",
            "---",
            "",
            "## Where & How to Catch",
            "",
            "### Optimal Trotline Setups (Per Native Water)",
            "",
            "| Water | Best Habitat Zone | Target Depth | Best Ordinary Bait | Best Time & Weather | Tool / Lake Day Boosts | Peak Bite Rate |",
            "| --- | --- | --- | --- | --- | --- | ---: |",
        ]
    )

    for lk in sp.lakes:
        plan = ctx.best_setup_for_lake(sp.id, lk)
        z_label = ctx.zone_label(lk, plan["zone"])
        b_name = BAIT_BY_ID[plan["bait"]].name
        tw = f"{TIME_BAND_SHORT[plan['time_band']]} ({plan['time_mult']:g}×) · {plan['weather'].replace('_', ' ').title()} ({plan['weather_mult']:g}×)"
        extras = list(plan["tool_notes"])
        if plan["lake_day"] is not None:
            ld = plan["lake_day"]
            extras.append(f"{ld.name} ({WEEKDAYS[ld.weekday]}, {ld.multiplier:g}×)")
        extra_str = "; ".join(extras) if extras else "None"
        rate_str = f"`{plan['base_peak']:.4f}`/hr"
        if plan["max_peak"] > plan["base_peak"] + 1e-7:
            rate_str += f" (`{plan['max_peak']:.4f}` boosted)"
        lines.append(
            f"| [{LAKE_FULL_NAMES[lk]}](../../lakes/{lk}.md) | **{z_label}** (`{plan['zone']}`, `{plan['zone_mult']:g}×`) | {fmt_depth_range(sp.depth[0], sp.depth[1])} | **{b_name}** (`{plan['bait_mult']:g}×`) | {tw} | {extra_str} | {rate_str} |"
        )

    # Habitat multipliers
    lines.extend(
        [
            "",
            "### Habitat Zone Multipliers",
            "",
            "| Canonical Zone | Local Name(s) on Native Waters | Multiplier | Notes |",
            "| --- | --- | ---: | --- |",
        ]
    )
    top_zones = ctx.top_zones_global(sp.id)
    for zid, zmult in top_zones:
        local_names = []
        for lk in sp.lakes:
            if zid in LAKES[lk]["zone_ids"]:
                local_names.append(f"{LAKE_FULL_NAMES[lk]}: *{ctx.zone_label(lk, zid)}*")
        note = "Primary habitat" if zmult >= 1.0 else "Secondary habitat"
        if zid == "reeds":
            note += " (requires Frog Bot's Reed Anchor or Reed Skiff Dugout)"
        elif zid == "current":
            note += " (drifts without Astral Bot's Zero-G Winch)"
        lines.append(f"| `{zid}` | {'; '.join(local_names)} | `{zmult:g}×` | {note} |")
    lines.append(
        f"| *All other fishable zones* | Off-habitat water | `{ZONE_FALLBACK_MULTIPLIER:g}×` | Fallback rate when set outside preferred structure |"
    )

    # Bait multipliers
    lines.extend(
        [
            "",
            "### Bait Preferences",
            "",
            "| Bait | Category | Price / Source | Multiplier |",
            "| --- | --- | --- | ---: |",
        ]
    )
    for bid, bmult in ctx.top_ordinary_baits(sp.id):
        b = BAIT_BY_ID[bid]
        lines.append(
            f"| **[{b.name}](../../equipment/baits-and-kitchen.md#ordinary-baits)** (`{bid}`) | Ordinary Bait | ${b.price:g}/doz (${b.price / 12:.2f}/hook) · {_sold_at_label(b.sold_at)} | `{bmult:g}×` |"
        )
    rec_matches = [pair for pair in ctx.top_recipe_baits(sp.id) if pair[1] >= 0.5]
    for bid, bmult in rec_matches:
        b = BAIT_BY_ID[bid]
        rec = BAIT_RECIPES[bid]
        parents = " + ".join(BAIT_BY_ID[p].name for p in rec.parents)
        ing = PANTRY[rec.ingredient].name
        lines.append(
            f"| **[{b.name}](../../equipment/baits-and-kitchen.md#recipe-baits)** (`{bid}`) | Crafted Recipe Bait | {parents} + {ing} (from {ctx.cat_name(rec.teller)}) | `{bmult:g}×` |"
        )
    lines.append(
        f"| *Unmatched baits* | Fallback | Any other bait | `{BAIT_FALLBACK_MULTIPLIER:g}×` |"
    )

    # Time, Weather, Depth & Tool modifiers
    lines.extend(
        [
            "",
            "### Time, Weather, Depth & Tool Modifiers",
            "",
            "| Condition Type | Condition | Multiplier | Details |",
            "| --- | --- | ---: | --- |",
        ]
    )
    for band in ("dawn", "day", "dusk", "night"):
        tm = time_mult(sp.pref_time, _REP_HOUR[band])
        tag = "**Preferred window**" if (sp.pref_time == band or sp.pref_time == "any") else (
            "Adjacent time band" if tm > 0.2 else "Opposite time band"
        )
        lines.append(f"| **Time Band** | {TIME_BAND_HOURS[band]} | `{tm:g}×` | {tag} |")

    weathers_to_show = ["clear", "fair", "overcast", "drizzle"]
    for special_w, special_lk in (("mist", "briar"), ("snow_mist", "flathead"), ("fog", "crater"), ("aurora", "nebula")):
        if special_lk in sp.lakes or special_w in sp.weather_affinities:
            weathers_to_show.append(special_w)
    for w in weathers_to_show:
        wm = weather_mult(sp.id, w)
        w_note = "Favored weather" if wm > 1.0 else ("Quieter bite" if wm < 1.0 else "Neutral")
        lines.append(f"| **Weather** | {w.replace('_', ' ').title()} | `{wm:g}×` | {w_note} |")

    lines.append(
        f"| **Depth** | {fmt_depth_range(sp.depth[0], sp.depth[1])} | `1.0×` | Inside preferred depth band |"
    )
    lines.append(
        f"| **Depth (Shallow)** | Above {m_to_ft(sp.depth[0]):.1f} ft ({sp.depth[0]:g} m) | `1.0 → 0.20×` | Drops by `1 / 3.5` per metre shallower (floor `0.20×`) |"
    )
    lines.append(
        f"| **Depth (Deep)** | Below {m_to_ft(sp.depth[1]):.1f} ft ({sp.depth[1]:g} m) | `1.0 → 0.20×` | Drops by `1 / 5.0` per metre deeper (floor `0.20×`) |"
    )

    if "cold" in sp.tags:
        lines.append(
            f"| **Thermocline (`cold`)** | Flathead / Crater Cold Band (`6 m` thick) | `1.0×` / `0.35×` | Full rate inside cold layer; `{_BOTTOOLS_CONSTS['COLD_OUTSIDE']:g}×` outside (track with [Thermocline Scanner](../../characters/bot.md#bot-tools)) |"
        )
    if "surface" in sp.tags:
        lines.append(
            f"| **Bot Tool (`surface`)** | [Wave Chime](../../characters/bot.md#bot-tools) (`G` within 30 m) | `{_BOTTOOLS_CONSTS['CHIME_SURFACE_MULT']:g}×` | Boosts surface-feeding bites for 60 game minutes |"
        )
    if "current" in sp.tags:
        lines.append(
            f"| **Bot Tool (`current`)** | [Zero-G Winch](../../characters/bot.md#bot-tools) owned | `{_BOTTOOLS_CONSTS['WINCH_CURRENT_MULT']:g}×` | Anchors drifting lines and boosts current-rider bites |"
        )
    if "shy" in sp.tags:
        lines.append(
            f"| **Boat Trait (`shy`)** | `silent` hull active | `{_BOTTOOLS_CONSTS['SILENT_SHY_MULT']:g}×` | Quiet hull approach boosts boat-shy species |"
        )

    lds = ctx.lake_days_by_species.get(sp.id, [])
    if lds:
        for ld in lds:
            z_req = (
                " in " + ", ".join(ctx.zone_label(ld.lake, z) for z in ld.zones)
                if ld.zones
                else " (all zones)"
            )
            lines.append(
                f"| **Lake Day** | **{ld.name}** ({LAKE_FULL_NAMES[ld.lake]}, {WEEKDAYS[ld.weekday]} {TIME_BAND_SHORT[ld.band]}) | `{ld.multiplier:g}×` | Active weekly bonus{z_req} |"
            )

    # Appearance & Shiny section
    features = look.get("features", [])
    feat_str = ", ".join(f"`{f}`" for f in features) if features else "Standard proportions"
    extra_color_rows = []
    for key, label in (
        ("marks", "Markings"),
        ("band", "Lateral Band / Accent"),
        ("slash", "Throat Slash"),
        ("ear", "Opercular Ear Flap"),
        ("fins", "Fin Wash"),
        ("fin_edge", "Fin Margin"),
    ):
        if key in look:
            extra_color_rows.append(f"{label}: {hex_chip(look[key])}")

    lines.extend(
        [
            "",
            "---",
            "",
            "## Appearance & ✦ Shiny Palette",
            "",
            "### Field-Guide Anatomy",
            "",
            f"- **Body Plan:** `{look['family']}` family · Length-to-depth ratio `{look['length_depth_ratio']:g}` (body depth scale `{look['body_depth']:g}`)",
            f"- **Head & Mouth:** `{look['head_shape']}` head · `{look['mouth']}` mouth · Snout projection `{look['snout']:g}` · Barbels: `{look['barbels'] * 2}` (`{look['barbels']}` pairs)",
            f"- **Fins & Tail:** `{look['dorsal_count']}` dorsal fin(s) (style: `{look.get('dorsal_style', 'normal')}`) · Adipose fin: `{'Yes' if look['adipose'] else 'No'}` · Pectoral: `{look.get('pectoral', 'normal')}` · `{look['tail_shape']}` caudal tail",
            f"- **Pattern & Features:** `{look['scale_pattern']}` pattern · Signature traits: {feat_str}"
            + (f" · Bioluminescent glow: `{look['glow']:g}`" if look.get("glow") else ""),
            "",
            "### Normal vs. ✦ Shiny Color Swatches",
            "",
            f"{sp.name}'s shiny form uses the **{SHINY_LABELS[sp.shiny]}** (`{sp.shiny}`) palette:",
            "",
            "| Body Region | Normal Field Palette | ✦ Shiny Palette (`" + sp.shiny + "`) |",
            "| --- | --- | --- |",
            f"| **Back (Dorsal)** | `{rgb_to_hex(norm_colors['top'])}` | `{rgb_to_hex(shiny_rgb[0])}` |",
            f"| **Flank (Lateral)** | `{rgb_to_hex(norm_colors['side'])}` | `{rgb_to_hex(shiny_rgb[1])}` |",
            f"| **Belly (Ventral)** | `{rgb_to_hex(norm_colors['belly'])}` | `{rgb_to_hex(shiny_rgb[2])}` |",
        ]
    )
    if extra_color_rows:
        lines.append(f"| **Detail Accents** | {' · '.join(extra_color_rows)} | Tinted with `{sp.shiny}` wash & `✦` stamp |")

    lines.extend(
        [
            "",
            "- **Shiny Odds:** `1 in 64` (`1.5625%`) on every standard hook bite.",
            f"- **Shiny Tracker Pity:** Catch **5 {sp.name}** to reach **Verified** in the Book, then press `F` (or gamepad `X`) on its page to track it. Your **50th** catch since your last shiny {sp.name} is guaranteed to be shiny (and [Moon-Milk Pudding](../../equipment/baits-and-kitchen.md#cooked-picnic-dishes) doubles tracker credit for 3 line checks).",
            "- **Trophy Plaque:** Keeping or releasing a shiny awards a permanent carved wooden **✦ Shiny Replica** on the Book's Trophy shelf, mountable on any boat with the `trophy_rail` trait.",
            "",
            "---",
            "",
            "## Quests & Kitchen Uses",
            "",
        ]
    )

    direct_qids = ctx.quests_by_species.get(sp.id, [])
    if direct_qids:
        lines.append("### Quests Naming This Species")
        lines.append("")
        for qid in direct_qids:
            q = ctx.narrative.quests[qid]
            giver = ctx.cat_name(q["giver_id"])
            lk_name = LAKE_FULL_NAMES.get(q["lake_id"], q["lake_id"])
            lines.append(
                f"- **[{q['title']}](../../quests/side-quests.md#{_slug_anchor(q['title'])})** (`{qid}`) — Given by **{giver}** on {lk_name}."
            )
        lines.append("")
    else:
        lines.append(
            f"- **Direct Species Quests:** No single quest demands {sp.name} exclusively by species ID, though it counts toward `{ '`, `'.join(sp.lakes) }` regional Book Stage census quests"
            + (f" and `{sp.tags[0]}` tag objectives." if sp.tags else ".")
        )
        lines.append("")

    if protected:
        lines.append(
            "- **Kitchen & Cookout Safety:** Because this species is **protected**, it is released at the hook and never consumed in Kitchen recipes or Sunday cookouts."
        )
    elif sp.food == "none":
        lines.append(
            "- **Kitchen & Cookout Use:** Marked `none` for culinary dish groups (not used in the 9 typed food-group dishes, though non-Treasured, non-Shiny catches can still be shared at a [Sunday Landing Cookout](../../guides/calendar-and-weather.md#sunday-landing-cookouts) or cooked in **Starlight Soup**)."
        )
    else:
        lines.append(
            f"- **Kitchen Dishes (`{sp.food}`):** Ordinary (non-Shiny, non-Treasured) catches can be cooked into {', '.join(eligible_dishes)} (the confirmation menu automatically selects your smallest eligible fish first)."
        )

    lines.extend(
        [
            "",
            "---",
            "",
            f"{prev_link} · **[Pescapedia Index](../README.md)** · **[Shiny Dex](../shinies.md)** · {next_link}",
            "",
        ]
    )
    return "\n".join(lines)


def render_fish_index(ctx: WikiContext) -> str:
    """Generate ``wiki/fish/README.md`` — the Master Pescapedia directory."""
    lines = [
        nav_bar(".."),
        "",
        "# Pescapedia — Master Fish Database",
        "",
        "Welcome to the complete **Pescapedia** for *Trotline Purridise*: **144 standard catchable species** across the Five Waters, plus **[12 Legendary Encounters](../legendaries/README.md)** (`156` total Book entries).",
        "",
        "Every standard species below links to its own dedicated **Bulbapedia-style species article** with attributed cat folklore (*What we heard*), exact habitat/bait/time/weather/depth multipliers, optimal trotline setups per lake, anatomical look attributes, **Normal vs. ✦ Shiny** `#RRGGBB` palettes, and quest/kitchen cross-references.",
        "",
        "> [!TIP]",
        "> Looking specifically for shiny hunting rules, pity mechanics, and a side-by-side color swatch table of all 144 shiny variants? Visit the **[Complete Shiny Dex](shinies.md)** and **[The Inherited Book & Shiny Guide](../guides/the-book-and-shinies.md)**.",
        "",
        "## Quick Jump",
        "",
        "- [Regional Rosters by Lake](#regional-rosters-by-lake)",
        "- [Master Pescapedia Table (#001–#144)](#master-pescapedia-table-001144)",
        "- [Species by Anatomical Family](#species-by-anatomical-family)",
        "- [Species by Kitchen Food Group](#species-by-kitchen-food-group)",
        "- [Species by Special Behavior Tag](#species-by-special-behavior-tag)",
        "- [Legendary Entries (L01–L12)](#legendary-entries-l01l12)",
        "",
        "---",
        "",
        "## Regional Rosters by Lake",
        "",
        "| Water | Standard Species | Exclusive Standard Species | Legendaries | Regional Dex Link |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for lk in LAKE_ORDER:
        sids = LAKE_SPECIES_IDS[lk]
        exclusives = [sid for sid in sids if len(SPECIES_BY_ID[sid].lakes) == 1]
        legs = [lg for lg in LEGENDARY_DATA.values() if lg["lake"] == lk]
        lines.append(
            f"| **[{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md)** | `{len(sids)}` | `{len(exclusives)}` | `{len(legs)}` | [View {LAKE_FULL_NAMES[lk]} Roster](../lakes/{lk}.md#regional-fish-roster) |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Master Pescapedia Table (#001–#144)",
            "",
            "| # | Species | Folk Name | Waters | Weight | $/lb | Time | Depth | Top Bait | Top Zone | ✦ Shiny |",
            "| ---: | --- | --- | --- | --- | ---: | --- | --- | --- | --- | --- |",
        ]
    )

    for idx, sp in enumerate(SPECIES):
        num = idx + 1
        protected = "protected" in sp.tags
        waters = ", ".join(f"[{lk.capitalize()}](../lakes/{lk}.md)" for lk in sp.lakes)
        price_col = "Protected" if protected else f"${sp.price:.2f}"
        ord_baits = ctx.top_ordinary_baits(sp.id)
        top_bait = BAIT_BY_ID[ord_baits[0][0]].name if ord_baits else "Any"
        top_zones = ctx.top_zones_global(sp.id)
        top_zone = top_zones[0][0] if top_zones else "open"
        s_rgb = SHINY_PALETTES[sp.shiny]
        shiny_col = f"`{rgb_to_hex(s_rgb[1])}` {SHINY_LABELS[sp.shiny]}"
        lines.append(
            f"| `#{num:03d}` | **[{sp.name}](species/{sp.id}.md)** | *{sp.folk_name or sp.name}* | {waters} | {fmt_weight_range(sp.min_lb, sp.max_lb)} | {price_col} | {TIME_BAND_SHORT[sp.pref_time]} | {m_to_ft(sp.depth[0]):.0f}–{m_to_ft(sp.depth[1]):.0f} ft | {top_bait} | `{top_zone}` | {shiny_col} |"
        )

    # By family
    lines.extend(["", "---", "", "## Species by Anatomical Family", ""])
    by_fam: dict[str, list] = {}
    for sp in SPECIES:
        fam = ctx.species_raw_by_id[sp.id]["look"]["family"]
        by_fam.setdefault(fam, []).append(sp)
    for fam in sorted(by_fam):
        members = by_fam[fam]
        links = ", ".join(f"[#{ctx.dex_number[s.id]:03d} {s.name}](species/{s.id}.md)" for s in members)
        lines.append(f"- **{FAMILY_LABELS.get(fam, fam.title())}** (`{fam}`, `{len(members)}`): {links}")

    # By food group
    lines.extend(["", "---", "", "## Species by Kitchen Food Group", ""])
    by_food: dict[str, list] = {}
    for sp in SPECIES:
        by_food.setdefault(sp.food, []).append(sp)
    for fg in ("panfish", "catfish", "bass", "trout", "fillet", "hearty", "cosmic", "none"):
        members = by_food.get(fg, [])
        if not members:
            continue
        links = ", ".join(f"[{s.name}](species/{s.id}.md)" for s in members)
        lines.append(f"- **{FOOD_GROUP_LABELS.get(fg, fg)}** (`{fg}`, `{len(members)}`): {links}")

    # By tag
    lines.extend(["", "---", "", "## Species by Special Behavior Tag", ""])
    for tag in ("protected", "cold", "surface", "current", "shy"):
        members = [sp for sp in SPECIES if tag in sp.tags]
        links = ", ".join(f"[{s.name}](species/{s.id}.md)" for s in members)
        lines.append(f"- **{TAG_LABELS.get(tag, tag)}** (`{len(members)}`): {links}")

    # Legendary summary
    lines.extend(
        [
            "",
            "---",
            "",
            "## Legendary Entries (L01–L12)",
            "",
            "Legendaries occupy the final 12 illustrated spreads of the Inherited Book. Ten are caught on trotlines and gently released after their record and gold Trophy Replica are earned; two are witnessed in stillness (*wu wei*). Full requirements and stories live in the **[Legendary Encounters Guide](../legendaries/README.md)**.",
            "",
            "| # | Legendary | Water | Kind | Nominal Weight | Clue Teller |",
            "| ---: | --- | --- | --- | ---: | --- |",
        ]
    )
    for lid, lg in LEGENDARY_DATA.items():
        lnum = ctx.legendary_number[lid]
        wt = f"{lg['weight_lb']:g} lb" if lg["weight_lb"] is not None else "Witnessed"
        lines.append(
            f"| `L{lnum:02d}` | **[{lg['name']}](../legendaries/{lid}.md)** | [{LAKE_FULL_NAMES[lg['lake']]}](../lakes/{lg['lake']}.md) | {lg['kind'].title()} | {wt} | {lg['teller']} |"
        )
    lines.append("")
    return "\n".join(lines)


def render_shiny_dex(ctx: WikiContext) -> str:
    """Generate ``wiki/fish/shinies.md`` — Complete Shiny Dex & Palette Catalog."""
    lines = [
        nav_bar(".."),
        "",
        "# ✦ Complete Shiny Dex & Palette Catalog",
        "",
        "Every one of the **144 standard fish species** in *Trotline Purridise* has a rare **✦ Shiny** variant (`1 in 64` base roll, or guaranteed by catch `50` when tracked in the Book). Legendaries do not roll shinies.",
        "",
        "## Quick Shiny Rules",
        "",
        "| Rule | Exact In-Game Value |",
        "| --- | --- |",
        "| **Base Shiny Chance** | `1 in 64` (`1.5625%`) rolled once when a fish takes a baited hook |",
        "| **Unlocking Shiny Tracker** | Catch `5` of a species (**Verified** stage), then press `F` (or gamepad `X`) on its Book entry |",
        "| **Tracker Pity Guarantee** | Guaranteed on the **50th catch** of the tracked species since its last shiny (untracked catches still increment their own species' counter!) |",
        "| **Picnic Pity Doubler** | **[Moon-Milk Pudding](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** grants `2×` guarantee credit per tracked fish on your next `3` line checks |",
        "| **Escape Refund** | If a hooked shiny spoils/escapes after `13` game hours, no Trophy is awarded and its reserved pity progress is refunded |",
        "| **Sale Multiplier** | **`3×`** normal Prime/Good/Tired market value (starts marked **Treasured** so `Sell All` never sells it by accident) |",
        "| **Trophy Rail Plaque** | Keeping *or* releasing a shiny records a permanent **✦ Shiny Replica** on the Book's Trophy shelf, mountable on `trophy_rail` boats (up to `4` plaques) |",
        "",
        "---",
        "",
        "## The Six Shared Shiny Palettes",
        "",
        "When a fish rolls shiny, its field-guide watercolor card, 3D haul mesh, and carved wooden Trophy Rail plaque are repainted in its assigned variant from six canonical palettes:",
        "",
        "| Variant ID | Display Name | Back (Dorsal) | Flank (Lateral) | Belly (Ventral) | Species Count |",
        "| --- | --- | --- | --- | --- | ---: |",
    ]
    by_pal: dict[str, list] = {}
    for sp in SPECIES:
        by_pal.setdefault(sp.shiny, []).append(sp)
    for pid in ("albino", "golden", "starry", "glow", "ink", "rose"):
        rgb = SHINY_PALETTES[pid]
        lines.append(
            f"| `{pid}` | **{SHINY_LABELS[pid]}** | `{rgb_to_hex(rgb[0])}` | `{rgb_to_hex(rgb[1])}` | `{rgb_to_hex(rgb[2])}` | `{len(by_pal.get(pid, ())) }` |"
        )

    # Top 10 most valuable shiny catches
    valuable = sorted(
        (sp for sp in SPECIES if "protected" not in sp.tags and sp.price > 0),
        key=lambda s: s.price * s.max_lb * 3,
        reverse=True,
    )[:10]
    lines.extend(
        [
            "",
            "---",
            "",
            "## Highest-Value ✦ Shiny Trophy Catches",
            "",
            "| Rank | Species | Waters | Max Weight | Shiny $/lb (3×) | Max Prime ✦ Shiny Value | Palette |",
            "| ---: | --- | --- | ---: | ---: | ---: | --- |",
        ]
    )
    for rank, sp in enumerate(valuable, 1):
        waters = ", ".join(LAKE_FULL_NAMES[lk] for lk in sp.lakes)
        max_shiny = round(sp.price * sp.max_lb * 3, 2)
        s_hex = rgb_to_hex(SHINY_PALETTES[sp.shiny][1])
        lines.append(
            f"| `{rank}` | **[#{ctx.dex_number[sp.id]:03d} {sp.name}](species/{sp.id}.md)** | {waters} | {fmt_weight(sp.max_lb)} | ${sp.price * 3:.2f}/lb | **{fmt_dollars(max_shiny)}** | `{s_hex}` {SHINY_LABELS[sp.shiny]} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Complete Normal vs. ✦ Shiny Comparison (#001–#144)",
            "",
            "> [!NOTE]",
            "> Backticked `#RRGGBB` hex codes render live inline color swatches directly on GitHub, matching the exact 8-bit RGB pigments painted onto each species' 512×256 watercolor card.",
            "",
            "| # | Species | Waters | Normal (Back · Flank · Belly) | ✦ Shiny Variant | Shiny (Back · Flank · Belly) | Shiny $/lb |",
            "| ---: | --- | --- | --- | --- | --- | ---: |",
        ]
    )
    for idx, sp in enumerate(SPECIES):
        num = idx + 1
        nc = ctx.species_raw_by_id[sp.id]["look"]["colors"]
        sc = SHINY_PALETTES[sp.shiny]
        waters = ", ".join(lk.capitalize() for lk in sp.lakes)
        norm_s = f"`{rgb_to_hex(nc['top'])}` `{rgb_to_hex(nc['side'])}` `{rgb_to_hex(nc['belly'])}`"
        shin_s = f"`{rgb_to_hex(sc[0])}` `{rgb_to_hex(sc[1])}` `{rgb_to_hex(sc[2])}`"
        s_price = "Protected" if "protected" in sp.tags else f"${sp.price * 3:.2f}"
        lines.append(
            f"| `#{num:03d}` | **[{sp.name}](species/{sp.id}.md)** | {waters} | {norm_s} | **{SHINY_LABELS[sp.shiny]}** | {shin_s} | {s_price} |"
        )
    lines.append("")
    return "\n".join(lines)


def generate_fish_pages(ctx: WikiContext) -> dict[str, str]:
    pages = {
        "fish/README.md": render_fish_index(ctx),
        "fish/shinies.md": render_shiny_dex(ctx),
    }
    for idx, sp in enumerate(SPECIES):
        pages[f"fish/species/{sp.id}.md"] = _render_species_page(ctx, idx)
    return pages
