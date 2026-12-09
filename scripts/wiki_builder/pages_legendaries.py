"""Generators for the Legendary overview page and all 12 dedicated Legendary pages."""

from __future__ import annotations

from .loader import (
    BAIT_BY_ID,
    BAIT_RECIPES,
    CONTENT_V2_RAW,
    FAMILY_LABELS,
    LAKE_FULL_NAMES,
    LEGENDARY_DATA,
    LEGENDARY_WINDOWS,
    PANTRY,
    SPECIES,
    WikiContext,
    fmt_hour_24,
    github_slug,
    hex_chip,
    nav_bar,
    rgb_to_hex,
)


def _slug_anchor(text: str) -> str:
    return github_slug(text)


def _location_text(ctx: WikiContext, data: dict) -> str:
    if "area_id" in data:
        return f"**{ctx.place_label(data['area_id'])}** (`{data['area_id']}`)"
    zones = data.get("zones", ())
    labels = [f"**{ctx.zone_label(data['lake'], z)}** (`{z}`)" for z in zones]
    return " or ".join(labels)


def _weather_text(data: dict) -> str:
    if data.get("recent_rain"):
        return "Drizzle within the preceding 6 game hours (`recent_rain`)"
    weathers = data.get("weathers", ())
    if not weathers:
        return "Any weather"
    return " or ".join(w.replace("_", " ").title() for w in weathers)


def _window_text(data: dict) -> str:
    return f"{fmt_hour_24(data['start_hour'])} – {fmt_hour_24(data['end_hour'])}"


def _render_legendary_page(ctx: WikiContext, lid: str, idx: int, leg_order: list[str]) -> str:
    data = LEGENDARY_DATA[lid]
    raw_rows = {row["id"]: row for row in CONTENT_V2_RAW["legendaries.json"]["legendaries"]}
    raw = raw_rows[lid]
    look = raw["look"]
    idle = raw["idle"]
    story_entry = ctx.book.legendaries[lid]
    lnum = idx + 1
    lake_id = data["lake"]
    is_caught = data["kind"] == "caught"

    prev_link = (
        f"[← L{idx:02d} {LEGENDARY_DATA[leg_order[idx - 1]]['name']}]({leg_order[idx - 1]}.md)"
        if idx > 0
        else f"[← #144 {SPECIES[-1].name}](../fish/species/{SPECIES[-1].id}.md)"
    )
    next_link = (
        f"[L{idx + 2:02d} {LEGENDARY_DATA[leg_order[idx + 1]]['name']} →]({leg_order[idx + 1]}.md)"
        if idx + 1 < len(leg_order)
        else "[Legendary Overview →](README.md)"
    )

    if data["weight_lb"] is not None:
        nom = float(data["weight_lb"])
        wt_str = f"`{nom:g} lb` nominal (rolls `{nom * 0.95:.2f} – {nom * 1.05:.2f} lb`, ±5%)"
    else:
        wt_str = "Unweighed (*Witnessed sighting — never hooked*)"

    bait_id = data.get("bait")
    if bait_id is None:
        bait_str = "None (*Witnessed encounter — no trotline required*)"
    elif bait_id in BAIT_RECIPES:
        rec = BAIT_RECIPES[bait_id]
        parents = " + ".join(BAIT_BY_ID[p].name for p in rec.parents)
        ing = PANTRY[rec.ingredient].name
        bait_str = (
            f"**[{BAIT_BY_ID[bait_id].name}](../equipment/baits-and-kitchen.md#recipe-baits)** (`{bait_id}`) — "
            f"Crafted from {parents} + {ing} (recipe taught by **{ctx.cat_name(rec.teller)}**)"
        )
    else:
        b = BAIT_BY_ID[bait_id]
        bait_str = f"**[{b.name}](../equipment/baits-and-kitchen.md#ordinary-baits)** (`{bait_id}`) — Ordinary bait (${b.price:g}/doz)"

    win_obj = LEGENDARY_WINDOWS.get(lid)
    min_win_str = (
        f"Guaranteed ≥ `{win_obj.minimum_minutes}`-minute window every 3 game days in forecast"
        if win_obj is not None
        else "Deterministic forecast schedule"
    )

    colors = look["colors"]
    palette_str = (
        f"Back `{rgb_to_hex(colors['top'])}` · "
        f"Flank `{rgb_to_hex(colors['side'])}` · "
        f"Belly `{rgb_to_hex(colors['belly'])}`"
    )

    lines = [
        nav_bar(".."),
        "",
        f"{prev_link} · **[Legendary Index](README.md)** · **[Pescapedia](../fish/README.md)** · {next_link}",
        "",
        f"# L{lnum:02d} — {data['name']}",
        "",
        f"*Legendary {data['kind'].title()} Encounter · [{LAKE_FULL_NAMES[lake_id]}](../lakes/{lake_id}.md) · Clue Teller: **{data['teller']}***",
        "",
    ]

    if lid == "caldera_fire_lizard":
        lines.extend(
            [
                "> [!NOTE]",
                "> **“NOT A FISH!”** — The Caldera Fire-Lizard is actually a glowing giant volcanic salamander (`salamander` body plan with four legs and external gills). The Inherited Book stamps **“NOT A FISH!”** directly onto its illustrated page in delight.",
                "",
            ]
        )
    elif lid == "spillway_monster":
        lines.extend(
            [
                "> [!TIP]",
                "> **Day-One Exception:** Unlike story-gated legendaries, **The Spillway Monster** can be hooked as soon as you earn enough cash for a **24-hook Heavy Trotline ($250)** and a dozen **Cut Shad ($10)**, since Cedar Creek Lake is open from your very first morning!",
                "",
            ]
        )
    elif not is_caught:
        lines.extend(
            [
                "> [!IMPORTANT]",
                f"> **Witnessed Legendary (*Wu Wei*):** **{data['name']}** is never hooked on a trotline. Instead, it rises when you are present under the right conditions and simply watch. It leaves an illustrated first-hand sighting in your Book (no rail plaque is carved, as nothing was taken from the water).",
                "",
            ]
        )

    lines.extend(
        [
            "## Encounter Summary",
            "",
            "| Attribute | Requirement / Detail |",
            "| --- | --- |",
            f"| **Book Entry #** | `L{lnum:02d}` (ID: `{lid}`) |",
            f"| **Home Water** | [{LAKE_FULL_NAMES[lake_id]}](../lakes/{lake_id}.md) |",
            f"| **Encounter Type** | **{data['kind'].title()}** {'(Released after 5-second Book reveal; awards Gold Trophy Replica)' if is_caught else '(Observed on the water; recorded in Book)'} |",
            f"| **Weight** | {wt_str} |",
            f"| **Clue Teller** | **{data['teller']}** ({data['teller_location']}) |",
            f"| **Location / Zone** | {_location_text(ctx, data)} |",
            f"| **Time Window** | {_window_text(data)} |",
            f"| **Weather Condition** | {_weather_text(data)} ({min_win_str}) |",
            f"| **Required Bait** | {bait_str} |",
            f"| **Progression / Gear Gate** | **{data['gate_desc']}** (`{data['gate_type']}`) |",
            f"| **Weekly Cooldown** | {'Up to 1 catch per Sunday–Saturday game week (repeats log new weight records)' if is_caught else 'Recorded permanently upon sighting'} |",
            f"| **Trophy Rail Plaque** | {'Yes — carved plaque mountable on `trophy_rail` boats (`F` on Trophy shelf)' if is_caught else 'Sighting memory on Trophy shelf (not rail-mounted)'} |",
            f"| **Color Palette** | {palette_str} |",
            "",
            "---",
            "",
            "## *What we heard* (Legendary Folklore)",
            "",
            f"> *“{story_entry.story}”*",
            f"> — **{story_entry.teller}**",
            "",
            "---",
            "",
            "## Step-by-Step Encounter Walkthrough",
            "",
        ]
    )

    if lid == "whiskered_guardian":
        lines.extend(
            [
                "1. **Earn Any 8 of the 10 Classic V3 Ripples:** Complete at least 8 of the 10 original Briar & Cedar water-cat Quest A stories (`q03` through `q12` — see [Ripples & Keepsakes](../quests/ripples-and-keepsakes.md#classic-v3-ripples-guardian-gate)).",
                "2. **Sail to Cedar Creek's Southern Basin (`cedar:deep`):** Travel to [Cedar Creek Lake](../lakes/cedar.md) and steer out into the deep open basin.",
                "3. **Watch Between 6:00 PM and 8:00 PM (`18:00–20:00`):** No trotline or bait is needed. During twilight in deep water with 8 V3 Ripples earned, the lake hushes and **The Whiskered Guardian** surfaces in a calm twilight sighting, permanently recording its page in your Book.",
            ]
        )
    elif lid == "star_whale":
        lines.extend(
            [
                "1. **Reach Chapter 5 (*Starlight Nebula Lagoon*):** Complete Chapters 1–4 of *[The Book of Five Waters](../quests/story-walkthrough.md)* to unlock Cosmic Drift Station and speak with **Professor Astra-9** (`story_c5_s1`).",
                "2. **Anchor Near the Calm Reflection (`nebula:calm_reflection`):** Motor or glide into **Nebula Open Water** within `200 m` of the marked reflection (`x=320, z=404`) and drop anchor (`Space`).",
                "3. **Choose “Settle in” (`C` / `RB`) and Keep Still for 45 Real Seconds:** Watch the three quiet cues unfold (*15s: stars stop wobbling* → *30s: Astra-9 drifts alongside and lilies gather* → *45s: something rises without hurry*). **The Celestial Star-Whale** emerges, Bot hands you his pencil stub, and your Skipper sketches its entry directly into the Book.",
            ]
        )
    else:
        step_n = 1
        lines.append(
            f"{step_n}. **Speak with {data['teller']}:** Hail **{data['teller']}** on [{LAKE_FULL_NAMES[lake_id]}](../lakes/{lake_id}.md) to hear the Watch Card lead"
            + (" and learn the **" + BAIT_BY_ID[bait_id].name + "** recipe card." if bait_id in BAIT_RECIPES else ".")
        )
        step_n += 1
        lines.append(f"{step_n}. **Satisfy the Gate ({data['gate_desc']}):**")
        if data["gate_type"] == "spotlight":
            lines.append("   - Purchase the **Bow Spotlight ($80)** from the Gear tab at any landing.")
        elif data["gate_type"] == "heavy_line":
            lines.append("   - Purchase a **24-hook Heavy Trotline ($250)** from the Lines tab and deploy that Heavy line for this set.")
        elif data["gate_type"] == "chapter":
            lines.append(
                f"   - Complete **Chapter {data['gate_value']}** of *[The Book of Five Waters](../quests/story-walkthrough.md)*."
            )
        elif data["gate_type"] == "cold_band":
            lines.append(
                "   - Equip/own the **[Thermocline Scanner](../characters/bot.md#bot-tools)** (granted free in Chapter 3, or $260) so the HUD displays `Cold layer X m`, and set your line at a spot whose water depth lies inside `[cold_layer, cold_layer + 6.0 m]`."
            )
        elif data["gate_type"] == "whopper_story":
            lines.append(
                "   - Hail **Captain Huckleberry** at Glacial Peak Outpost across **3 distinct game days** to hear all three parts of his tall tale (*The Long Story* / *Uncle's Stories*)."
            )
        elif data["gate_type"] == "mist_poem":
            lines.append(
                "   - Complete **[Mist's Quest A: The Poem](../quests/side-quests.md#the-poem)** (`wc_mist_a`) on Crater Caldera so you have listened to her fog poem all the way through."
            )
        elif data["gate_type"] == "zero_g_winch":
            lines.append(
                "   - Earn **Astral Starlight Bot** in Chapter 5 and purchase the **[Zero-G Winch ($400)](../characters/bot.md#bot-tools)** from the landing's Bot tab so your line holds fast in Nebula currents."
            )
        step_n += 1
        if bait_id in BAIT_RECIPES:
            rec = BAIT_RECIPES[bait_id]
            p1, p2 = (BAIT_BY_ID[p].name for p in rec.parents)
            ing_item = PANTRY[rec.ingredient]
            lines.append(
                f"{step_n}. **Cook {BAIT_BY_ID[bait_id].name}:** In the Kitchen (`K` at a landing or anchored on a `galley` boat), combine `1× {p1}` + `1× {p2}` + `1× {ing_item.name}` (${ing_item.price:g} at {LAKE_FULL_NAMES.get(ing_item.lake, 'landings')}) to cook **12 pieces**."
            )
            step_n += 1
        lines.append(
            f"{step_n}. **Check the Book's Watch Tab (`J` → Watch):** The Watch Card tracks every requirement with `✓`/`✗` marks and calculates the exact **next ≥ 2-hour eligible weather & time window** ({_window_text(data)}, {_weather_text(data)})."
        )
        step_n += 1
        lines.append(
            f"{step_n}. **Set & Check Your Trotline** in {_location_text(ctx, data)}: Have at least one section of your deployed trotline baited with **{BAIT_BY_ID[bait_id].name}**. When you check (`E` / `A`) that line while **all** requirements are simultaneously active (and you haven't already caught {data['name']} this Sunday–Saturday week), the hook is **guaranteed** to hold **{data['name']}**! Enjoy the calm 5-second reveal (with a floating-line variant if you own the Zero-G Winch); the catch is recorded and gently released."
        )

    # Anatomy & Idle Motion
    features = look.get("features", [])
    feat_str = ", ".join(f"`{f}`" for f in features) if features else "Classic legendary silhouette"
    extra_chips = []
    for k, lbl in (("marks", "Markings"), ("band", "Band/Accent"), ("fins", "Fins"), ("fin_edge", "Fin Edge")):
        if k in look:
            extra_chips.append(f"{lbl}: {hex_chip(look[k])}")
    loop_s = 2.0 / float(idle["rate"]) if float(idle["rate"]) > 0 else 0.0

    lines.extend(
        [
            "",
            "---",
            "",
            "## Anatomy, Palette & Underwater Motion",
            "",
            f"- **Anatomical Family:** {FAMILY_LABELS.get(look['family'], look['family'].title())} (`{look['family']}`) · Length-to-depth ratio `{look['length_depth_ratio']:g}` (body depth `{look['body_depth']:g}`)",
            f"- **Head, Mouth & Fins:** `{look['head_shape']}` head · `{look['mouth']}` mouth · Snout `{look['snout']:g}` · `{look['dorsal_count']}` dorsal fin(s) (`{look.get('dorsal_style', 'normal')}`) · Adipose: `{'Yes' if look['adipose'] else 'No'}` · `{look['tail_shape']}` tail · Barbels: `{look['barbels'] * 2}`",
            f"- **Markings & Signature Features:** `{look['scale_pattern']}` pattern · Features: {feat_str}"
            + (f" · Emissive glow: `{look['glow']:g}`" if look.get("glow") else ""),
            f"- **Primary Colors:** {palette_str}" + (f" · {' · '.join(extra_chips)}" if extra_chips else ""),
            f"- **Underwater Reveal Idle:** Tail sway `{idle['sway']:g}` mesh units at `{idle['rate']:g} Hz` (full two-beat bob cycle every `{loop_s:.1f} s`, vertical bob `{idle['bob']:g}`; holds still when **Reduced Motion** is enabled).",
            "",
        ]
    )

    rel_qids = ctx.quests_by_species.get(lid, [])
    if rel_qids:
        lines.extend(["---", "", "## Related Quests", ""])
        for qid in rel_qids:
            q = ctx.narrative.quests[qid]
            giver = ctx.cat_name(q["giver_id"])
            ks_id = (q.get("reward") or {}).get("keepsake_id")
            ks_note = (
                f" (awards Keepsake **{ctx.gameplay.keepsakes[ks_id]['name']}**)"
                if ks_id and ks_id in ctx.gameplay.keepsakes
                else ""
            )
            lines.append(
                f"- **[{q['title']}](../quests/side-quests.md#{_slug_anchor(q['title'])})** (`{qid}`) — **{giver}**'s Quest B{ks_note}. Recording {data['name']} before accepting this quest completes it immediately upon acceptance!"
            )
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            f"{prev_link} · **[Legendary Index](README.md)** · **[Pescapedia](../fish/README.md)** · {next_link}",
            "",
        ]
    )
    return "\n".join(lines)


def render_legendaries_overview(ctx: WikiContext) -> str:
    """Generate ``wiki/legendaries/README.md`` with spoiler-aware collapsible blocks."""
    leg_order = list(LEGENDARY_DATA.keys())
    lines = [
        nav_bar(".."),
        "",
        "# The Twelve Legendaries",
        "",
        "Across the Five Waters live **12 Legendary Encounters** (`L01`–`L12`). In keeping with *Trotline Purridise*'s philosophy of gentle observation (*wu wei*), **10 are caught** on trotlines and always released after a calm five-second reveal, while **2 are witnessed** simply by being in the right place and keeping still.",
        "",
        "> [!NOTE]",
        "> **Spoiler Policy:** The summary table below lists each Legendary's home water, encounter kind, and clue-telling neighbor without spoiling exact secret gates or bait recipes. Open the collapsible **Spoiler** block below (or click into any Legendary's dedicated reference article) whenever you want exact coordinates, recipes, and clock windows!",
        "",
        "## How Legendary Encounters Work",
        "",
        "1. **Watch Cards (`J` → Watch Tab):** Every Legendary has a Watch Card showing the local cat who tells its story, its revealed requirements (`✓` / `✗`), and—thanks to the deterministic [two-week weather forecast](../guides/calendar-and-weather.md)—the **exact next ≥ 2-hour window** within the next three game days when time and rare weather align.",
        "2. **Guaranteed Hook (Zero RNG Frustration):** Once a deployed trotline satisfies **every** requirement for a Caught Legendary (correct water, zone or named area, bait on at least one section, active clock window, active weather/rain condition, and progression/gear gate) and that Legendary hasn't been caught yet in the current Sunday–Saturday game week, **checking the line (`E` / `A`) guarantees the Legendary on the hook**.",
        "3. **Calm Reveal & Automatic Release:** First-time catches play a five-second underwater reveal (later catches can be hurried or skipped; owning the **Zero-G Winch** gives every haul a floating-line flourish). Legendaries are never kept in the livewell, sold, or cooked, and they do not roll shinies.",
        "4. **Trophy Rail Replicas & Weekly Records:** Catching any of the 10 Caught Legendaries awards a **Gold Legendary Replica** on the Book's Trophy shelf (`F` mounts up to 4 plaques on any boat with the `trophy_rail` trait). Re-catching a Legendary in future game weeks logs additional weight records (`±5%` around its nominal weight).",
        "5. **Retroactive Quest Credit:** Every Legendary is tied to a neighbor's Quest B. If you have already recorded a Legendary in your Book before accepting that neighbor's Quest B, the quest step completes immediately!",
        "",
        "---",
        "",
        "## Spoiler-Free Directory (L01–L12)",
        "",
        "| # | Legendary | Water | Kind | Nominal Weight | Who to Ask for Clues |",
        "| ---: | --- | --- | --- | ---: | --- |",
    ]
    for idx, lid in enumerate(leg_order):
        lg = LEGENDARY_DATA[lid]
        wt = f"{lg['weight_lb']:g} lb" if lg["weight_lb"] is not None else "Witnessed"
        lines.append(
            f"| `L{idx + 1:02d}` | **[{lg['name']}]({lid}.md)** | [{LAKE_FULL_NAMES[lg['lake']]}](../lakes/{lg['lake']}.md) | {lg['kind'].title()} | {wt} | **{lg['teller']}** ({lg['teller_location']}) |"
        )

    lines.extend(
        [
            "",
            "<details>",
            "<summary><strong> Spoilers: Full Catch & Sighting Requirements Table (All 12 Legendaries)</strong></summary>",
            "",
            "| # | Legendary | Water | Location / Area | Hours | Weather | Bait | Progression / Gear Gate |",
            "| ---: | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for idx, lid in enumerate(leg_order):
        lg = LEGENDARY_DATA[lid]
        loc = _location_text(ctx, lg)
        hrs = f"`{lg['start_hour']:02d}:00–{lg['end_hour']:02d}:00`"
        wea = _weather_text(lg)
        bid = lg.get("bait")
        b_label = BAIT_BY_ID[bid].name if bid else "*(Witnessed)*"
        lines.append(
            f"| `L{idx + 1:02d}` | **[{lg['name']}]({lid}.md)** | {LAKE_FULL_NAMES[lg['lake']]} | {loc} | {hrs} | {wea} | {b_label} | {lg['gate_desc']} |"
        )
    lines.extend(
        [
            "",
            "</details>",
            "",
        ]
    )
    return "\n".join(lines)


def generate_legendary_pages(ctx: WikiContext) -> dict[str, str]:
    leg_order = list(LEGENDARY_DATA.keys())
    pages = {"legendaries/README.md": render_legendaries_overview(ctx)}
    for idx, lid in enumerate(leg_order):
        pages[f"legendaries/{lid}.md"] = _render_legendary_page(ctx, lid, idx, leg_order)
    return pages
