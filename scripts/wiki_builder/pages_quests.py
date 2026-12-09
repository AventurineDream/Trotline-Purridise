"""Generators for the Master Quest List, Story Walkthrough, Side Quests, and Ripples & Keepsakes."""

from __future__ import annotations

from .loader import (
    BAIT_BY_ID,
    BOT_SHELLS,
    BOT_TOOLS,
    CONTENT_V2_RAW,
    DISHES,
    FOOD_GROUP_LABELS,
    LAKE_FULL_NAMES,
    LAKE_ORDER,
    LEGENDARY_DATA,
    LINE_TIERS,
    PANTRY,
    QUEST_IDS,
    RIPPLE_BY_QUEST,
    SPECIES_BY_ID,
    TIME_BAND_HOURS,
    WikiContext,
    fmt_clock_minute,
    fmt_dollars,
    github_slug,
    m_to_ft,
    nav_bar,
)


def _slug_anchor(text: str) -> str:
    return github_slug(text)


def _fmt_window(win: list[int]) -> str:
    return f"{fmt_clock_minute(win[0])} – {fmt_clock_minute(win[1])}"


def describe_step(ctx: WikiContext, step: dict) -> str:
    """Translate any V3 or V1.0 quest objective dictionary into clear, complete player instructions."""
    kind = step["type"]
    if kind in ("line_set", "line_scout", "line_check", "line_scout_check"):
        if "tier_id" in step:
            t_info = LINE_TIERS[step["tier_id"]]
            tier_txt = f"a **{t_info['hooks']}-hook ({step['tier_id']})** trotline"
        elif "min_tier" in step:
            t_info = LINE_TIERS[step["min_tier"]]
            tier_txt = f"at least an **{t_info['hooks']}-hook ({step['min_tier']}+)** trotline"
        else:
            tier_txt = "any trotline"

        if "area_id" in step:
            loc_txt = f"**{ctx.place_label(step['area_id'])}**"
        elif "zone_id" in step:
            loc_txt = f"**{ctx.place_label(step['zone_id'])}**"
        else:
            loc_txt = "open water"

        bait_txt = (
            f" with **all sections** baited with **{BAIT_BY_ID[step['bait_id']].name}**"
            if "bait_id" in step
            else ""
        )
        win_txt = f" between **{_fmt_window(step['set_window'])}**" if "set_window" in step else ""
        cold_txt = " at a depth **inside the active Cold Layer**" if step.get("in_cold_band") else ""

        if kind == "line_set":
            return f"Set {tier_txt} in {loc_txt}{bait_txt}{win_txt}{cold_txt}."
        if kind == "line_scout":
            rng = f" (from within `{step['scout_range_lt_m']:g} m`)" if "scout_range_lt_m" in step else ""
            return f"Set {tier_txt} in {loc_txt}{bait_txt}{win_txt}{cold_txt}, then send **Bot (`B` / `Y`)**{rng} to scout it and deliver his report."
        soak = step.get("active_soak_game_minutes", 0)
        soak_txt = f" let it soak for **`{soak:g}` active game minutes**, and" if soak else " and"
        if kind == "line_scout_check":
            rng = f" (within `{step['scout_range_lt_m']:g} m`)" if "scout_range_lt_m" in step else ""
            return (
                f"Set {tier_txt} in {loc_txt}{bait_txt}{win_txt}{cold_txt}, send **Bot (`B` / `Y`)**{rng} "
                f"to scout it **before** checking,{soak_txt} check the line (`E` / `A`)."
            )
        return f"Set {tier_txt} in {loc_txt}{bait_txt}{win_txt}{cold_txt},{soak_txt} check the line (`E` / `A`)."

    if kind == "scout_report":
        if "waypoint_ids" in step:
            targets = ", ".join(f"**{ctx.place_label(w)}**" for w in step["waypoint_ids"])
            target_txt = f"each marked point ({targets})"
        elif "zone_id" in step:
            target_txt = f"**{ctx.place_label(step['zone_id'])}**"
        else:
            target_txt = f"**{LAKE_FULL_NAMES.get(step['lake_id'], step['lake_id'])}**"
        if "windows" in step:
            wins = " and ".join(f"**{_fmt_window(w)}**" for w in step["windows"])
            return f"Send **Bot (`B` / `Y`)** to deliver a depth & habitat scout report in {target_txt} during each time window: {wins}."
        return f"Send **Bot (`B` / `Y`)** to deliver a depth & habitat scout report at {target_txt}."

    if kind in ("visit_zones", "visit_sequence"):
        refs = step.get("waypoint_ids") or step.get("zone_ids") or ()
        places = " → ".join(f"**{ctx.place_label(r)}**" for r in refs) if kind == "visit_sequence" else ", ".join(
            f"**{ctx.place_label(r)}**" for r in refs
        )
        order_txt = "**in exact order** under your own boat control" if kind == "visit_sequence" else "in any order"
        win_txt = (
            " during " + " and ".join(f"**{_fmt_window(w)}**" for w in step["windows"])
            if "windows" in step
            else ""
        )
        return f"Sail/motor through {places} ({order_txt}){win_txt}."

    if kind == "travel_distance":
        d_m = step["distance_m"]
        props = ", ".join(step.get("propulsion", ("motor", "sail", "oar")))
        return (
            f"Travel **`{d_m:g} m` (`{m_to_ft(d_m):.0f} ft`)** inside **{ctx.place_label(step['zone_id'])}** "
            f"under active propulsion ({props}; tows do not count)."
        )

    if kind == "anchor_idle":
        mins = step["continuous_game_minutes"]
        return (
            f"Drop anchor (`Space`) with the engine at idle in **{ctx.place_label(step['zone_id'])}** for "
            f"**`{mins:g}` continuous game minutes** (`{mins / 60:g}` game hours; moving or throttling resets the timer, while `T` time-scale works!)."
        )

    if kind == "wait_weather":
        if "zone_id" in step:
            where = f"**{ctx.place_label(step['zone_id'])}**"
        elif "zone_ids" in step:
            where = " or ".join(f"**{ctx.place_label(z)}**" for z in step["zone_ids"])
        elif "area_ids" in step:
            where = "one of " + ", ".join(f"**{ctx.place_label(a)}**" for a in step["area_ids"])
        else:
            where = f"any zone on **{LAKE_FULL_NAMES.get(step['lake_id'], step['lake_id'])}**"
        w_name = step["weather"].replace("_", " ").title()
        mins = step.get("minutes", 30)
        if "then_weather" in step:
            next_w = step["then_weather"].replace("_", " ").title()
            return (
                f"Wait at anchor in {where} for at least **`{mins:g}` game minutes** of **{w_name}** until the weather transitions to **{next_w}** "
                "(anchored minutes accumulate; catnaps across the change count!)."
            )
        return f"Wait at anchor in {where} during **{w_name}** for **`{mins:g}` game minutes** (catnaps count)."

    if kind == "fish_livewell":
        sp = SPECIES_BY_ID[step["species_id"]]
        b_txt = f" on **{BAIT_BY_ID[step['bait_id']].name}**" if "bait_id" in step else ""
        w_txt = f", hauling it into your livewell between **{_fmt_window(step['entry_window'])}**" if "entry_window" in step else ""
        return (
            f"Catch a **[{sp.name}](../fish/species/{sp.id}.md)** from **{ctx.place_label(step['zone_id'])}**{b_txt}{w_txt} "
            "(your fish stays yours on turn-in)."
        )

    if kind == "catch_species":
        cnt = step.get("count", 1)
        distinct = " distinct" if step.get("distinct") else ""
        if "species_id" in step:
            sid = step["species_id"]
            if sid in SPECIES_BY_ID:
                fish_txt = f"**[{SPECIES_BY_ID[sid].name}](../fish/species/{sid}.md)**"
            elif sid in LEGENDARY_DATA:
                fish_txt = f"**[{LEGENDARY_DATA[sid]['name']}](../legendaries/{sid}.md)** (caught or witnessed record in the Book; retroactive if already recorded!)"
            else:
                fish_txt = f"`{sid}`"
        elif "species_ids" in step:
            names = []
            for sid in step["species_ids"]:
                if sid in SPECIES_BY_ID:
                    names.append(f"**[{SPECIES_BY_ID[sid].name}](../fish/species/{sid}.md)**")
                else:
                    names.append(f"`{sid}`")
            fish_txt = ", ".join(names)
        elif "group" in step:
            fish_txt = f"`{FOOD_GROUP_LABELS.get(step['group'], step['group'])}` (`{step['group']}`) food-group species"
        elif "tag" in step:
            fish_txt = f"`{step['tag']}`-tagged species"
        else:
            fish_txt = "fish"

        conds = []
        if "zone_id" in step:
            conds.append(f"in **{ctx.place_label(step['zone_id'])}**")
        elif "area_id" in step:
            conds.append(f"inside **{ctx.place_label(step['area_id'])}**")
        elif "lake_id" in step:
            conds.append(f"on **{LAKE_FULL_NAMES.get(step['lake_id'], step['lake_id'])}**")
        if "bait_id" in step:
            conds.append(f"using **{BAIT_BY_ID[step['bait_id']].name}**")
        if "time_band" in step:
            conds.append(f"during **{TIME_BAND_HOURS[step['time_band']]}**")
        if "min_lb" in step:
            conds.append(f"weighing at least **`{step['min_lb']:g} lb`**")
        if step.get("in_cold_band"):
            conds.append("from a line set **inside the Cold Layer**")
        cond_str = (" " + ", ".join(conds)) if conds else ""
        if "species_id" in step and step["species_id"] in LEGENDARY_DATA and cnt == 1:
            return f"Record {fish_txt}{cond_str}."
        return f"Catch **`{cnt}`**{distinct} {fish_txt}{cond_str} (Keep or Release both count!)."

    if kind == "book_stage":
        cnt = step["count"]
        stg = step["stage"].replace("_", " ").title()
        if "lake_id" in step:
            scope = f"**{LAKE_FULL_NAMES[step['lake_id']]}**"
        else:
            scope = "listed"
        return f"Reach **{stg}** stage or higher on **`{cnt}`** {scope} species in your Inherited Book (completes immediately if already met!)."

    if kind == "cook_dish":
        if step.get("any"):
            return "Cook **any picnic dish** in the Kitchen (`K` at a landing or anchored on a `galley` boat)."
        dish = DISHES[step["dish_id"]]
        return f"Cook **[{dish.name}](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× {dish.food}` fish + `1× {PANTRY[dish.ingredient].name}`)."

    if kind == "catnap":
        where = f" in **{ctx.place_label(step['zone_id'])}**" if "zone_id" in step else ""
        return f"Take a 2-hour **Catnap (`Z` / hold `Y`)** at anchor{where}."

    if kind == "tool_use":
        tool = BOT_TOOLS[step["tool_id"]].name
        where = ""
        if "zone_id" in step:
            where = f" in **{ctx.place_label(step['zone_id'])}**"
        elif "lake_id" in step:
            where = f" on **{LAKE_FULL_NAMES[step['lake_id']]}**"
        shell_txt = (
            f" while Bot is wearing the **{BOT_SHELLS[step['shell_id']].name}** shell"
            if "shell_id" in step
            else ""
        )
        return f"Use Bot's **[{tool}](../characters/bot.md#bot-tools)**{where}{shell_txt}."

    if kind == "settle":
        return (
            f"Anchor within `200 m` of **The Calm Reflection** in **{ctx.place_label(step['zone_id'])}**, "
            f"press `C` / `RB` to **Settle in**, and keep still through all **`{step['cues']}`** quiet cues (`45` real seconds)."
        )

    if kind == "talk_to":
        days = step.get("distinct_days", 1)
        cat = ctx.cat_name(step["npc_id"])
        if days > 1:
            return f"Hail and talk to **{cat}** (`C` / `RB`) on **`{days}` different game days** (the day you accept counts as Day 1 if accepted from {cat})."
        return f"Hail and talk to **{cat}** (`C` / `RB`)."

    if kind == "attend_event":
        lk = LAKE_FULL_NAMES[step["lake_id"]]
        host = next(r["name"] for r in ctx.gameplay.roster.values() if r["role"] == "host" and r["lake"] == step["lake_id"])
        return (
            f"Dock at **{LAKES_LANDING(ctx, step['lake_id'])}** on **{lk}** during the **Sunday Cookout (`5:00 PM – 8:00 PM` / `17:00–20:00`)** "
            f"and hail **{host}** (`C` / `RB`)."
        )

    return str(step)


def LAKES_LANDING(ctx: WikiContext, lake_id: str) -> str:
    from .loader import LAKES

    return LAKES[lake_id]["landing"]


def format_reward(ctx: WikiContext, qid: str, q: dict) -> str:
    parts = []
    if "reward_id" in q:
        rew = ctx.narrative.rewards[q["reward_id"]]
    else:
        rew = q.get("reward", {})
    cash = rew.get("cash", 0)
    if cash:
        parts.append(f"**{fmt_dollars(cash)}**")
    rid = rew.get("ripple_id")
    if rid:
        parts.append(f"Ripple **[`{rid}`](ripples-and-keepsakes.md#all-44-ripples)**")
    ks = rew.get("keepsake_id")
    if ks and ks in ctx.gameplay.keepsakes:
        parts.append(f"Keepsake **{ctx.gameplay.keepsakes[ks]['name']}** (`{ks}`)")
    for sh in rew.get("shells", ()):
        parts.append(f"Bot Shell **[{BOT_SHELLS[sh].name}](../characters/bot.md#bot-shells)**")
    for tl in rew.get("tools", ()):
        parts.append(f"Free Bot Tool **[{BOT_TOOLS[tl].name}](../characters/bot.md#bot-tools)**")
    for unl in rew.get("unlocks", ()):
        if unl.startswith("travel:"):
            lk = unl.partition(":")[2]
            parts.append(f"Opens **[{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md)** travel route")
        elif unl == "chart:reeds":
            parts.append("Charts **Reed Passage** on Little Briar map")
        else:
            parts.append(f"Unlocks `{unl}`")
    for item_id, cnt in rew.get("items", {}).items():
        name = BAIT_BY_ID[item_id].name if item_id in BAIT_BY_ID else PANTRY[item_id].name
        parts.append(f"`{cnt}×` **{name}**")
    return ", ".join(parts) if parts else "Story progression"


def format_prerequisites(ctx: WikiContext, q: dict) -> str:
    reqs = []
    kind = q.get("kind")
    if kind == "b":
        cat = ctx.narrative.cats.get(q["giver_id"], {})
        qlist = cat.get("quests", [])
        if q["id"] in qlist[1:]:
            prev_id = qlist[qlist.index(q["id"]) - 1]
            prev_title = ctx.narrative.quests[prev_id]["title"]
            reqs.append(f"Complete **[{prev_title}](#{_slug_anchor(prev_title)})** (`{prev_id}`) and wait until the **next game day** (`06:00`)")
    req_obj = q.get("requires") or {}
    if "chapter_complete" in req_obj:
        reqs.append(f"Chapter `{req_obj['chapter_complete']}` complete")
    if "quest" in req_obj:
        pq = ctx.narrative.quests[req_obj["quest"]]
        reqs.append(f"Complete *{pq['title']}* (`{req_obj['quest']}`)")
    if "travel_unlocked" in req_obj:
        lk = req_obj["travel_unlocked"]
        reqs.append(f"Route to **[{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md)** open")
    return "; ".join(reqs) if reqs else "Available immediately upon meeting giver"


def render_quests_overview(ctx: WikiContext) -> str:
    """Generate ``wiki/quests/README.md`` — Master Quest List & Hub."""
    lines = [
        nav_bar(".."),
        "",
        "# Quests & Story — Master Directory (111 Quests)",
        "",
        "*Trotline Purridise* features **111 authored quests** with zero deadlines, zero missable rewards, and zero lost items:",
        "",
        "- **[The Book of Five Waters (Main Story)](story-walkthrough.md):** `18` story steps (`3` Prologue steps + `5` Chapters × `3` steps each) woven with `19` staged dialogue scenes.",
        "- **[Landing Host Errands](side-quests.md#landing-host-errands):** `5` signature errands, one from each permanent Landing Host.",
        "- **[Water-Cat Quests A & B](side-quests.md#water-cat-quests-by-lake):** `88` neighbor quests (`44` encounters × `2` quests each). Every **Quest A** awards cash and a **[Ripple](ripples-and-keepsakes.md#all-44-ripples)**; the very next game day (`06:00`), **Quest B** unlocks, awarding `1.5×` cash, a **[Keepsake](ripples-and-keepsakes.md#all-44-keepsakes)**, **Friend** status, and a letter delivered by **Postmaster Pounce**!",
        "",
        "## Golden Rules of Quests",
        "",
        "1. **Turn-Ins Never Take Your Fish or Gear:** Even when a cat asks you to catch a specific species or cook a meal, turning in the quest **never** removes fish from your livewell or gear from your boat.",
        "2. **Host Proxy Turn-Ins:** If a water-cat's day/night shift ends before you turn in a `ready` quest, ready quests **pin** their giver on the water—and you can also turn a ready quest in to that lake's **Landing Host**, who passes your news along (the giver warmly acknowledges it next time you meet!).",
        "3. **Quest Places & Objective Markers:** Active quest targets appear on your chart (`Tab` / `Back`) as **gold diamonds** ringed to scale (turning into hollow grey diamonds as you complete each leg), and an optional on-water **Objective Marker** shows distance in `ft` or `m`.",
        "4. **Retroactive Book & Legendary Credit:** Any quest step asking for `N` Book entries at a stage (`book_stage`) or recording one of the 12 Legendaries (`catch_species <legendary_id>`) checks your Book immediately upon acceptance—if you already did it earlier, the step completes on the spot!",
        "",
        "---",
        "",
        "## Main Story: *The Book of Five Waters* (18 Steps)",
        "",
        "Full step-by-step guidance lives in the **[Story Walkthrough](story-walkthrough.md)**. Late-game rewards are tucked inside collapsible spoiler tags on that page.",
        "",
        "| Step ID | Chapter | Quest Title | Water | Lead Speaker | Journal Objective |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    story_qids = sorted(
        (qid for qid, q in ctx.narrative.quests.items() if q.get("kind") == "story"),
        key=lambda x: x,
    )
    for qid in story_qids:
        q = ctx.narrative.quests[qid]
        ch_num = int(qid.split("_")[1][1:])
        ch_lbl = "Prologue" if ch_num == 0 else f"Chapter {ch_num}"
        lines.append(
            f"| `{qid}` | **{ch_lbl}** | **[{q['title']}](story-walkthrough.md#{_slug_anchor(ch_lbl)})** | [{LAKE_FULL_NAMES[q['lake_id']]}](../lakes/{q['lake_id']}.md) | {ctx.cat_name(q['giver_id'])} | {q.get('journal', '')} |"
        )

    # Host Errands summary
    lines.extend(
        [
            "",
            "---",
            "",
            "## Landing Host Errands (5 Quests)",
            "",
            "| Quest ID | Title | Water | Host | Cash Reward |",
            "| --- | --- | --- | --- | ---: |",
        ]
    )
    host_qids = ["q01_tea_leaves_deep_holes", "q02_lonely_star_current", "host_flathead", "host_crater", "host_nebula"]
    for qid in host_qids:
        q = ctx.narrative.quests[qid]
        lines.append(
            f"| `{qid}` | **[{q['title']}](side-quests.md#{_slug_anchor(q['title'])})** | [{LAKE_FULL_NAMES[q['lake_id']]}](../lakes/{q['lake_id']}.md) | **{ctx.cat_name(q['giver_id'])}** | {format_reward(ctx, qid, q)} |"
        )

    # Water-Cat Quests A & B Master Index
    lines.extend(
        [
            "",
            "---",
            "",
            "## Water-Cat Neighbor Quests (88 Quests — 44 Pairs)",
            "",
            "| Water | Neighbor | Slot | Quest A (→ Ripple) | Quest B (→ Keepsake) | Keepsake Earned |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for lk in LAKE_ORDER:
        cats = [r for r in ctx.gameplay.roster.values() if r["role"] == "water" and r["lake"] == lk]
        for cat in cats:
            qa_id, qb_id = cat["quests"][0], cat["quests"][1]
            qa = ctx.narrative.quests[qa_id]
            qb = ctx.narrative.quests[qb_id]
            ks_id = qb["reward"]["keepsake_id"]
            ks_name = ctx.gameplay.keepsakes[ks_id]["name"]
            lines.append(
                f"| [{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md) | **[{cat['name']}](../characters/README.md#{_slug_anchor(cat['name'])})** | {cat['slot'].title()} | **[{qa['title']}](side-quests.md#{_slug_anchor(qa['title'])})** | **[{qb['title']}](side-quests.md#{_slug_anchor(qb['title'])})** | **{ks_name}** |"
            )

    lines.append("")
    return "\n".join(lines)


def render_story_walkthrough(ctx: WikiContext) -> str:
    """Generate ``wiki/quests/story-walkthrough.md`` with spoiler-safe collapsible payoffs."""
    scenes_raw = {s["id"]: s for s in CONTENT_V2_RAW["quests.json"]["scenes"]}
    chapters = [
        (
            0,
            "Prologue",
            "The Inherited Book (Little Briar)",
            ["story_c0_s1", "story_c0_s2", "story_c0_s3"],
            ["pro_01", "pro_02", "pro_03", "pro_04", "pro_05", "pro_05b", "pro_06"],
            "Grandmother Whiskers welcomes you and Bot (`{BotName}`) to Briar Landing, hands over her grandmother's scrapbook—the **Fishypedia**—and asks for *“one useful new note from each water. Not the biggest fish. A useful note.”* Bot discovers a pencil stub tucked into the spine and keeps it safe.",
        ),
        (
            1,
            "Chapter 1",
            "Little Briar — The Reed Passage",
            ["story_c1_s1", "story_c1_s2", "story_c1_s3"],
            [],
            "Pip & Pebble's contour chart gain the **Reed Passage** permanently on your map, Grandmother Whiskers knits Bot his red **Wool Collar**, and you unlock the **Frog Bot** shell alongside the **Reed Anchor** (already gifted free during Step 2!).",
        ),
        (
            2,
            "Chapter 2",
            "Cedar Creek — The Missing Jug & Marked Pool",
            ["story_c2_s1", "story_c2_s2", "story_c2_s3"],
            [],
            "Doc Barnaby updates his marina directions, places a proper barrier and sign around **The Marked Pool**, gifts you the **Rubber Duck Bot** shell (unlocking the **Wave Chime** in the Bot shop), and opens the northern route to **Flathead Alpine Lake** (plus Tier 3–4 boats!).",
        ),
        (
            3,
            "Chapter 3",
            "Flathead Alpine — The Shifting Cold Layer",
            ["story_c3_s1", "story_c3_s2", "story_c3_s3"],
            ["story_c3_cold"],
            "Captain Huckleberry happily writes your cold-layer discovery beside his old depth note! In the brisk mountain wind, Bot's wool collar slips into a **Loose Loop**. You earn the **Clockwork Copper Sub** shell (having already received the **Thermocline Scanner** free from Huckleberry!), unlock Tier 5–6 boats, and open the route to **Crater Caldera**.",
        ),
        (
            4,
            "Chapter 4",
            "Crater Caldera — The Fog Marker & Adjustable Knot",
            ["story_c4_s1", "story_c4_s2", "story_c4_s3"],
            ["story_c4_clear", "story_c4_knot", "story_c4_tied"],
            "Before reading Sora's orange survey spar, Bot asks your help choosing an adjustable knot for his loose collar (**Square knot**, **Bow**, or **Sailor's hitch** — saved permanently on his model!). Sora's completed star reading points *“into the sky”*, unlocking Tier 7 boats and opening travel to **Starlight Nebula Lagoon**.",
        ),
        (
            5,
            "Chapter 5",
            "Starlight Nebula Lagoon — Settle In & The First New Page",
            ["story_c5_s1", "story_c5_s2", "story_c5_s3"],
            ["story_c5_arrive", "story_c5_together", "story_c5_whale", "story_c5_drawn", "end_01", "end_01b", "end_02", "end_03"],
            "During 45 seconds of stillness by **The Calm Reflection**, Professor Astra-9 puts down her survey instruments and watches beside you as **The Celestial Star-Whale** rises. Bot hands you his pencil stub so *you* draw the sketch! Back home at Briar Landing (via an optional free trip or normal travel), Grandmother reads all five notes over Postmaster Pounce's radio, re-stitches the spine as ***The Book of Five Waters*** credited to *the Skipper & {BotName}*, and Bot murmurs: *“Different knot. Still my favorite.”* You earn **Astral Starlight Bot** (unlocking the **Zero-G Winch** and Tier 8 boats), credits roll over dawn water, and free play continues!",
        ),
    ]

    lines = [
        nav_bar(".."),
        "",
        "# *The Book of Five Waters* — Complete Story Walkthrough",
        "",
        "The main story of *Trotline Purridise* is gentle, completely optional, and designed to take **10–12 relaxed hours** while fishing normally. Story steps start automatically as each chapter opens—they can never be failed or missed, and free play continues seamlessly after the credits.",
        "",
        "> [!NOTE]",
        "> **Spoiler Handling:** Every step's gameplay objective is listed clearly below so you never get stuck, while story payoffs, plot twists, and authored scene transcripts are tucked inside collapsible **Spoiler** drawers.",
        "",
        "## Chapter Progression & Major Unlocks Overview",
        "",
        "| Stage | Water | Host / Lead | Gameplay Steps | Unlocks Earned |",
        "| --- | --- | --- | ---: | --- |",
        "| **[Prologue](#prologue)** | [Little Briar](../lakes/briar.md) | Grandmother Whiskers | `3` | Inherited **Fishypedia**, Chapter 1 opens |",
        "| **[Chapter 1](#chapter-1)** | [Little Briar](../lakes/briar.md) | Pip & Pebble | `3` | Free **Reed Anchor**, **Frog Bot**, charted **Reed Passage**, Bot's **Wool Collar**, Ch. 1 dishes |",
        "| **[Chapter 2](#chapter-2)** | [Cedar Creek](../lakes/cedar.md) | Doc Barnaby | `3` | **Rubber Duck Bot** (*Wave Chime* shop unlock), **[Flathead Alpine](../lakes/flathead.md)** travel, Tier 3–4 boats |",
        "| **[Chapter 3](#chapter-3)** | [Flathead Alpine](../lakes/flathead.md) | Captain Huckleberry | `3` | Free **Thermocline Scanner**, **Clockwork Copper Sub**, **[Crater Caldera](../lakes/crater.md)** travel, Tier 5–6 boats |",
        "| **[Chapter 4](#chapter-4)** | [Crater Caldera](../lakes/crater.md) | Sora the Obsidian | `3` | Bot's **Adjustable Collar Knot** choice, **[Starlight Nebula](../lakes/nebula.md)** travel, Tier 7 boats |",
        "| **[Chapter 5](#chapter-5)** | [Starlight Nebula](../lakes/nebula.md) | Professor Astra-9 | `3` | **Astral Starlight Bot** (*Zero-G Winch* shop unlock), **Star-Whale** record, ***The Book of Five Waters*** title, Tier 8 boats |",
        "| **[Post-Story](#post-story-the-pescapedia)** | All Five Waters | Free Play | — | Verify all `144` standard species (`5+` catches each) → ***Pescapedia*** ceremony! |",
        "",
    ]

    for _ch_num, ch_tag, ch_sub, qids, sids, payoff in chapters:
        lines.extend(
            [
                "---",
                "",
                f"## {ch_tag}",
                "",
                f"### {ch_sub}",
                "",
            ]
        )
        for step_idx, qid in enumerate(qids, 1):
            q = ctx.narrative.quests[qid]
            obj = q["objective"]
            steps = obj if isinstance(obj, list) else [obj]
            lines.append(f"#### Step {step_idx}: {q['title']} (`{qid}`)")
            lines.append("")
            lines.append(f"- **Journal Prompt:** *{q.get('journal', '')}*")
            lines.append(f"- **Water & Contact:** [{LAKE_FULL_NAMES[q['lake_id']]}](../lakes/{q['lake_id']}.md) · **{ctx.cat_name(q['giver_id'])}**")
            for sub_i, st in enumerate(steps, 1):
                prefix = f"Sub-step {sub_i}: " if len(steps) > 1 else ""
                lines.append(f"- **How to Complete:** {prefix}{describe_step(ctx, st)}")
            lines.append(f"- **Step Reward:** {format_reward(ctx, qid, q)}")
            lines.append("")

        lines.extend(
            [
                "<details>",
                f"<summary><strong>Spoilers: {ch_tag} Story Payoff & Staged Scene Highlights</strong></summary>",
                "",
                payoff,
                "",
            ]
        )
        if sids:
            lines.append("**Authored Scene Beats:**")
            lines.append("")
            for sid in sids:
                sc = scenes_raw.get(sid)
                if not sc:
                    continue
                spk = ctx.cat_name(sc["speaker_id"])
                joined = " / ".join(f"*“{ln}”*" for ln in sc["lines"])
                choice_note = ""
                if "choices" in sc:
                    opts = ", ".join(f"`{c['text']}`" for c in sc["choices"])
                    choice_note = f" → Player choice: {opts}"
                lines.append(f"- `{sid}` (**{spk}**): {joined}{choice_note}")
            lines.append("")
        lines.extend(["</details>", ""])

    lines.extend(
        [
            "---",
            "",
            "## Post-Story: The *Pescapedia*",
            "",
            "After the credits roll over still dawn water, every water, neighbor, Legendary, and boat remains open:",
            "",
            "- **Earning the *Pescapedia* Title:** Once all **144 standard species** in your Book reach **Verified** (`5` catches each — Legendaries and Shinies are not required for this rename!), returning to Briar Landing triggers a special title-page ceremony renaming *The Book of Five Waters* to the **Pescapedia**.",
            "- **Optional Mastery Goals:** Collect all **[44 Ripples & 44 Keepsakes](ripples-and-keepsakes.md)**, record all **[12 Legendaries](../legendaries/README.md)**, cook all **[10 Picnic Dishes](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)**, or hunt **[✦ Shiny Variants](../fish/shinies.md)** for your boat's Trophy Rail!",
            "",
        ]
    )
    return "\n".join(lines)


def _extract_v3_dialogue_preview(ctx: WikiContext, qid: str) -> tuple[str, str]:
    q = ctx.narrative.quests[qid]
    # Check extends first (recopied V1.0 lines) or narrative.dialogue
    ext = ctx.gameplay.extends.get(qid)
    if ext and isinstance(ext.get("lines"), dict):
        lns = ext["lines"]
        return lns.get("offer", ""), lns.get("done", "")
    dlg = q.get("dialogue", {})
    avail_id = dlg.get("available")
    ready_id = dlg.get("ready")
    offer = ctx.narrative.dialogue.get(avail_id, {}).get("text", "") if avail_id else ""
    done = ctx.narrative.dialogue.get(ready_id, {}).get("text", "") if ready_id else ""
    return offer, done


def render_side_quests(ctx: WikiContext) -> str:
    """Generate ``wiki/quests/side-quests.md`` — All 5 Host Errands + 88 Water-Cat Quests."""
    lines = [
        nav_bar(".."),
        "",
        "# Complete Side Quests Guide (93 Quests)",
        "",
        "Every non-story quest in *Trotline Purridise*—all **5 Landing Host Errands** and **88 Water-Cat Neighbor Quests (44 A/B pairs)**—is documented below with exact mechanics, prerequisites, on-accept gifts, rewards, and collapsible dialogue transcripts.",
        "",
        "## Quick Jump",
        "",
        "- [Landing Host Errands (5)](#landing-host-errands)",
        "- [Little Briar Neighbor Quests (16)](#little-briar-water-cat-quests)",
        "- [Cedar Creek Neighbor Quests (18)](#cedar-creek-lake-water-cat-quests)",
        "- [Flathead Alpine Neighbor Quests (18)](#flathead-alpine-lake-water-cat-quests)",
        "- [Crater Caldera Neighbor Quests (18)](#crater-caldera-water-cat-quests)",
        "- [Starlight Nebula Neighbor Quests (18)](#starlight-nebula-lagoon-water-cat-quests)",
        "",
        "---",
        "",
        "## Landing Host Errands",
        "",
        "Landing Hosts stay permanently on their docks. Unlike water-cat quests, Host Errands award cash directly (no Ripple or Keepsake).",
        "",
    ]

    host_qids = ["q01_tea_leaves_deep_holes", "q02_lonely_star_current", "host_flathead", "host_crater", "host_nebula"]
    for qid in host_qids:
        lines.extend(_render_single_quest_block(ctx, qid, "Host Errand"))

    lines.extend(
        [
            "---",
            "",
            "## Water-Cat Quests by Lake",
            "",
            "Every water-cat encounter offers a **Quest A** (earning cash and a **Ripple**), followed the next game day (`06:00`) by **Quest B** (`1.5×` cash, a **Keepsake**, **Friend** status, and a letter delivered by **Postmaster Pounce**).",
            "",
        ]
    )

    for lk in LAKE_ORDER:
        lines.extend(
            [
                "---",
                "",
                f"## {LAKE_FULL_NAMES[lk]} Water-Cat Quests",
                "",
            ]
        )
        cats = [r for r in ctx.gameplay.roster.values() if r["role"] == "water" and r["lake"] == lk]
        for cat in cats:
            slot_txt = "Day (`06:00–20:00`)" if cat["slot"] == "day" else "Night (`20:00–04:00`)"
            anc_txt = ctx.zone_label(lk, cat["anchor"])
            lines.append(
                f"*Neighbor:* **[{cat['name']}](../characters/README.md#{_slug_anchor(cat['name'])})** — {slot_txt} · Anchored in **{anc_txt}**"
            )
            lines.append("")
            for idx, qid in enumerate(cat["quests"]):
                label = "Quest A (Acquaintance · Ripple)" if idx == 0 else "Quest B (Friend · Keepsake & Letter)"
                lines.extend(_render_single_quest_block(ctx, qid, label))

    return "\n".join(lines)


def _render_single_quest_block(ctx: WikiContext, qid: str, kind_label: str) -> list[str]:
    q = ctx.narrative.quests[qid]
    giver = ctx.cat_name(q["giver_id"])
    lk = q["lake_id"]
    obj = q["objective"]
    steps = obj if isinstance(obj, list) else [obj]

    out = [
        f"### {q['title']}",
        "",
        f"- **Quest ID & Type:** `{qid}` · **{kind_label}**",
        f"- **Giver & Water:** **[{giver}](../characters/README.md#{_slug_anchor(giver)})** on **[{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md)**",
        f"- **Prerequisites:** {format_prerequisites(ctx, q)}",
    ]
    if q.get("journal"):
        out.append(f"- **Book Journal Line:** *{q['journal']}*")
    on_acc = q.get("on_accept")
    if on_acc:
        gifts = []
        for item_id, cnt in on_acc.get("items", {}).items():
            nm = BAIT_BY_ID[item_id].name if item_id in BAIT_BY_ID else PANTRY[item_id].name
            gifts.append(f"`{cnt}×` **{nm}**")
        if gifts:
            out.append(f"- **On-Accept Gift:** {', '.join(gifts)} (credited once when you accept)")
    if len(steps) == 1:
        out.append(f"- **Objective:** {describe_step(ctx, steps[0])}")
    else:
        out.append("- **Objectives (Completed in Order):**")
        for s_i, st in enumerate(steps, 1):
            out.append(f"  {s_i}. {describe_step(ctx, st)}")
    out.append(f"- **Turn-In Reward:** {format_reward(ctx, qid, q)}")

    if "lines" in q and isinstance(q["lines"], dict):
        offer = q["lines"].get("offer", "")
        done = q["lines"].get("done", "")
    else:
        offer, done = _extract_v3_dialogue_preview(ctx, qid)

    if offer or done:
        out.extend(
            [
                "",
                "<details>",
                f"<summary>Dialogue Preview — {q['title']}</summary>",
                "",
            ]
        )
        if offer:
            out.append(f"- **Offer:** *“{offer}”*")
        if done:
            out.append(f"- **Turn-In:** *“{done}”*")
        out.extend(["", "</details>"])
    out.append("")
    return out


def render_ripples_and_keepsakes(ctx: WikiContext) -> str:
    """Generate ``wiki/quests/ripples-and-keepsakes.md`` — All 44 Ripples, 44 Keepsakes & Trophies."""
    lines = [
        nav_bar(".."),
        "",
        "# Ripples, Keepsakes & Trophy Shelf Catalog",
        "",
        "Tab 3 of your Inherited Book (`J` → **Ripples & Keepsakes**) cycles across three permanent memory shelves as you turn its pages:",
        "",
        "1. **Ripples (`44` total):** Short remembered moments earned by completing each water-cat's **Quest A**.",
        "2. **Keepsakes (`44` total):** Small handmade tokens gifted upon completing each water-cat's **Quest B** (which also promotes that neighbor to **Friend** and queues a letter with **Postmaster Pounce**).",
        "3. **Trophies (`12` Legendaries + `144` ✦ Shinies):** Illustrated Legendary records and carved wooden plaques for every Caught Legendary (`10`) and confirmed ✦ Shiny species (`144`).",
        "",
        "---",
        "",
        "## All 44 Ripples",
        "",
        "### Classic V3 Ripples (Guardian Gate)",
        "",
        "> [!TIP]",
        "> **Whiskered Guardian Requirement:** Earning **any 8 of these 10 Classic Ripples** (`ripple_01`–`ripple_10`) unlocks the twilight sighting of **[The Whiskered Guardian](../legendaries/whiskered_guardian.md)** in Cedar Creek's Southern Basin (`18:00–20:00`).",
        "",
        "| Ripple ID | Quest A Source | Neighbor | Water | Book Shelf Entry |",
        "| --- | --- | --- | --- | --- |",
    ]
    for qid in QUEST_IDS[2:]:
        rid = RIPPLE_BY_QUEST[qid]
        q = ctx.narrative.quests[qid]
        giver = ctx.cat_name(q["giver_id"])
        lk = q["lake_id"]
        lines.append(
            f"| `{rid}` | **[{q['title']}](side-quests.md#{_slug_anchor(q['title'])})** | **{giver}** | [{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md) | *Remembered with {giver}.* |"
        )

    lines.extend(
        [
            "",
            "### V1.0 Five-Waters Ripples (`ripple_11`–`ripple_44`)",
            "",
            "| Ripple ID | Quest A Source | Neighbor | Water | Remembered Quote |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    # Map ripple_id -> quest
    q_by_ripple = {}
    for qid, q in ctx.narrative.quests.items():
        rew = q.get("reward")
        if isinstance(rew, dict) and rew.get("ripple_id"):
            q_by_ripple[rew["ripple_id"]] = q
    for rid in sorted(ctx.gameplay.ripples):
        entry = ctx.gameplay.ripples[rid]
        q = q_by_ripple.get(rid)
        q_link = f"**[{q['title']}](side-quests.md#{_slug_anchor(q['title'])})**" if q else "—"
        giver = ctx.cat_name(q["giver_id"]) if q else "—"
        lk_link = f"[{LAKE_FULL_NAMES[q['lake_id']]}](../lakes/{q['lake_id']}.md)" if q else "—"
        lines.append(f"| `{rid}` | {q_link} | **{giver}** | {lk_link} | *“{entry['text']}”* |")

    # Keepsakes
    lines.extend(
        [
            "",
            "---",
            "",
            "## All 44 Keepsakes",
            "",
            "| Keepsake ID | Keepsake Name | Gifted By (Friend) | Water | Quest B Source |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    q_by_ks = {}
    for qid, q in ctx.narrative.quests.items():
        rew = q.get("reward")
        if isinstance(rew, dict) and rew.get("keepsake_id"):
            q_by_ks[rew["keepsake_id"]] = q

    for lk in LAKE_ORDER:
        cats = [r for r in ctx.gameplay.roster.values() if r["role"] == "water" and r["lake"] == lk]
        for cat in cats:
            ks_id = f"ks_{cat['id']}"
            ks = ctx.gameplay.keepsakes.get(ks_id)
            if not ks:
                continue
            q = q_by_ks.get(ks_id)
            q_link = f"**[{q['title']}](side-quests.md#{_slug_anchor(q['title'])})**" if q else "—"
            lines.append(
                f"| `{ks_id}` | **{ks['name']}** | **[{cat['name']}](../characters/README.md#{_slug_anchor(cat['name'])})** | [{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md) | {q_link} |"
            )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Trophy Shelf & Rail Plaques",
            "",
            "- **How Replicas Are Earned:** Every **Caught Legendary** (`10` total) and every species whose **✦ Shiny** you Keep or Release (`144` possible) adds a carved wooden plaque with a brass nameplate to your Book's **Trophies** shelf. Witnessed Legendaries (**The Whiskered Guardian** & **The Celestial Star-Whale**) record a permanent sighting card on the shelf without a wooden mount.",
            "- **Mounting on Your Boat (`F` / `X`):** While piloting one of the **7 Trophy Rail boats** (*Deep-V Bass Skiff*, *Classic Mahogany Runabout*, *Small Sloop*, *Triple-Hull Party Barge*, *Lake Houseboat*, *Nebula Cruiser*, or *Celestial Flagship*), select any replica on the Trophy shelf and press `F` (or gamepad `X`) to hang up to **`4` plaques** side by side along the cockpit rail. Mounting never consumes your Book entry, and pressing `F` again takes a plaque down.",
            "",
        ]
    )
    return "\n".join(lines)


def generate_quest_pages(ctx: WikiContext) -> dict[str, str]:
    return {
        "quests/README.md": render_quests_overview(ctx),
        "quests/story-walkthrough.md": render_story_walkthrough(ctx),
        "quests/side-quests.md": render_side_quests(ctx),
        "quests/ripples-and-keepsakes.md": render_ripples_and_keepsakes(ctx),
    }
