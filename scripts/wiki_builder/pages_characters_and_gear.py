"""Generators for Cat Neighbors, Bot & Tools, Boats & Gear, and Baits & Kitchen pages."""

from __future__ import annotations

from .loader import (
    BAIT_BY_ID,
    BAIT_MATCH,
    BAIT_RECIPES,
    BATTERY_CHARGE_KWH,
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
    COAST_RATE,
    CONTENT_V2_RAW,
    DISH_CARD_PRICE,
    DISHES,
    DOZEN,
    ELECTRICITY_PRICE,
    FINDER_PRICE,
    FOOD_GROUP_LABELS,
    FUEL_PRICE,
    LAKE_FULL_NAMES,
    LAKE_ORDER,
    LAKES,
    LEGACY_BOATS,
    LEGENDARY_DATA,
    LIGHT_PRICE,
    LINE_TIERS,
    MOTORS,
    PAINT,
    PAINT_LABEL,
    PANTRY,
    PANTRY_CAPACITY,
    ROWBOAT_BATTERY_KWH,
    ROWBOAT_ELECTRIC_SPEED,
    ROWBOAT_MOTOR_POWER_KW,
    ROWBOAT_MOTOR_PRICE,
    ROWBOAT_ROW_SPEED,
    SPECIES,
    SPECIES_BY_ID,
    UNLOCK_AFTER_CHAPTER,
    WELL_PRICE,
    WELLS,
    WikiContext,
    _BOTTOOLS_CONSTS,
    fmt_dollars,
    github_slug,
    line_length,
    m_to_ft,
    nav_bar,
    rgb_to_hex,
)


def _slug_anchor(text: str) -> str:
    return github_slug(text)


def render_characters_page(ctx: WikiContext) -> str:
    """Generate ``wiki/characters/README.md`` — All 52 Cat Neighbors."""
    boat_names = {b["id"]: b["name"] for b in BOAT_DATA}
    quest_cats_raw = {c["id"]: c for c in CONTENT_V2_RAW["quests.json"]["cats"]}

    lines = [
        nav_bar(".."),
        "",
        "# Cat Neighbors — All 52 Residents & Travelers",
        "",
        "The world of *Trotline Purridise* is populated entirely by bipedal talking water-cats—**52 visible neighbors** across **51 roster moorings** (**Pip & Pebble** share one rowboat!), alongside your own customizable **[Skipper](../guides/skipper-and-controls.md#skipper-creator--customization)** and bow deckhand **[Bot](bot.md)**.",
        "",
        "## Presence, Schedules & Friendship Rules",
        "",
        "| Cast Group | Count | Schedule (`06:00` Dawn Rollover) | How They Work |",
        "| --- | ---: | --- | --- |",
        "| **[Landing Hosts](#landing-hosts-5)** | `5` | **Permanent** (`24/7` at their landing) | Teach `2` chapter dishes, sell their specialty pantry item & `$3` Kibble Tins, offer `1` Host Errand, and accept proxy quest turn-ins for absent local cats. |",
        "| **[Traveling Cats](#travelers-2)** | `2` | **Postmaster Pounce:** `08:00–16:00` (1 unlocked lake/day)<br>**Tinker Thistle:** Saturdays `10:00–18:00` (your active lake) | Pounce delivers handwritten **Friend Letters** and carries the Chapter 5 radio; Thistle moors her tinker barge with paints, trims, and jokes. |",
        "| **Water-Cat Day Pool** | `36` (`35` boats) | **`06:00–20:00`** (`3` active per lake per day) | Seeded round-robin rotation guarantees **every day cat appears at least once in any 3 consecutive days**. |",
        "| **Water-Cat Night Pool** | `9` | **`20:00–04:00`** (`1` active per lake per night) | Alternates nightly (Little Briar's night slot is always **Master Cinder**; the other four waters alternate `2` night neighbors). |",
        "| **Quest Pinning** | Automatic | Active `talk_to` step or `ready` turn-in | Any water-cat needed for your current `talk_to` step or waiting for a `ready` quest turn-in takes an extra pinned slot during their day/night band so you never miss them. |",
        "| **Sunday Cookout** | Whole Lake | **Sundays `17:00–20:00` (`5:00–8:00 PM`)** | Every resident cat on the active lake stands along the landing piers together! |",
        "",
        "- **Hailing (`C` / Gamepad `RB`):** Idle or slow down below `3 knots` within **`20 m`** of a neighbor; when they wave a paw, press `C` (`RB`) to talk.",
        "- **Friendship Stages (Water-Cats):** Derived automatically from your quest ledger: **Stranger** (initial) → **Acquaintance** (Quest A completed; awards a **[Ripple](../quests/ripples-and-keepsakes.md#all-44-ripples)**) → **Friend** (Quest B completed, unlocking the next game day after Quest A; awards `1.5×` cash, a **[Keepsake](../quests/ripples-and-keepsakes.md#all-44-keepsakes)**, warmer greetings, and a letter delivered by Postmaster Pounce).",
        "",
        "## Quick Jump",
        "",
        "- [Landing Hosts (5)](#landing-hosts-5)",
        "- [Travelers (2)](#travelers-2)",
        "- [Little Briar Water-Cats (9 cats, 8 boats)](#little-briar-water-cats)",
        "- [Cedar Creek Water-Cats (9 cats)](#cedar-creek-lake-water-cats)",
        "- [Flathead Alpine Water-Cats (9 cats)](#flathead-alpine-lake-water-cats)",
        "- [Crater Caldera Water-Cats (9 cats)](#crater-caldera-water-cats)",
        "- [Starlight Nebula Water-Cats (9 cats)](#starlight-nebula-lagoon-water-cats)",
        "",
        "---",
        "",
        "## Landing Hosts (5)",
        "",
    ]

    hosts = [r for r in ctx.gameplay.roster.values() if r["role"] == "host"]
    for cat in hosts:
        lines.extend(_render_cat_card(ctx, cat, boat_names, quest_cats_raw))

    lines.extend(["---", "", "## Travelers (2)", ""])
    travelers = [r for r in ctx.gameplay.roster.values() if r["role"] == "traveler"]
    for cat in travelers:
        lines.extend(_render_cat_card(ctx, cat, boat_names, quest_cats_raw))

    for lk in LAKE_ORDER:
        lines.extend(["---", "", f"## {LAKE_FULL_NAMES[lk]} Water-Cats", ""])
        wcats = [r for r in ctx.gameplay.roster.values() if r["role"] == "water" and r["lake"] == lk]
        for cat in wcats:
            lines.extend(_render_cat_card(ctx, cat, boat_names, quest_cats_raw))

    return "\n".join(lines)


def _render_cat_card(ctx: WikiContext, cat: dict, boat_names: dict, quest_cats_raw: dict) -> list[str]:
    cid = cat["id"]
    app = cat["appearance"]
    bio = ctx.bios.get(cid, {})
    colors = app["colors"]
    coat_chips = (
        f"Base `{rgb_to_hex(colors['base'])}` · "
        f"Markings `{rgb_to_hex(colors['secondary'])}` · "
        f"Accent `{rgb_to_hex(colors['accent'])}` · "
        f"Eyes `{rgb_to_hex(app['eyes'])}`"
    )
    attire = app.get("attire", [])
    attire_str = (
        ", ".join(f"`{a['kind'].replace('_', ' ')}` (`{rgb_to_hex(a['color'])}`)" for a in attire)
        if attire
        else "Unadorned coat"
    )
    if app.get("prop"):
        attire_str += f" · Deck prop: `{app['prop']}`"
    if app.get("one_ear"):
        attire_str += " · notched/single ear"
    if app.get("twin"):
        attire_str += " · twin sibling aboard"
    if app.get("glow"):
        attire_str += f" · bioluminescent markings (`{app['glow']:g}`)"

    lk = cat["lake"]
    if cat["role"] == "host":
        sched = f"Permanent Host at **{LAKES[lk]['landing']}** ([{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md))"
    elif cid == "pounce":
        sched = "Traveler — Visits `1` unlocked water per day, `08:00–16:00` (`mail_mooring`)"
    elif cid == "thistle":
        sched = "Traveler — Moors at your active water every **Saturday**, `10:00–18:00` (`tinker_mooring`)"
    else:
        band = "Day (`06:00–20:00`)" if cat["slot"] == "day" else "Night (`20:00–04:00`)"
        sched = f"{band} on **[{LAKE_FULL_NAMES[lk]}](../lakes/{lk}.md)** · Anchor: **{ctx.zone_label(lk, cat['anchor'])}**"

    b_str = boat_names.get(cat["boat"], cat["boat"].replace("_", " ").title()) if cat.get("boat") else "Landing Pier"

    out = [
        f"### {cat['name']}",
        "",
        f"- **ID & Breed:** `{cid}` · **{app['breed']}** (`{app['pattern']}` pattern, `{app['coat']}` fur, `{app['ears']}` ears, `{app['tail']}` tail)",
        f"- **Colors & Attire:** {coat_chips} · {attire_str}",
        f"- **Schedule & Mooring:** {sched} · Watercraft: **{b_str}**",
    ]
    if bio.get("want"):
        out.append(f"- **Character Want:** Wants {bio['want']}.")
    if bio.get("contradiction"):
        out.append(f"- **Endearing Contradiction:** {bio['contradiction'][0].upper() + bio['contradiction'][1:]}")

    # Quests, Keepsakes, Dishes, Clues
    if cat["quests"]:
        q_links = []
        for qid in cat["quests"]:
            if qid in ctx.narrative.quests:
                qt = ctx.narrative.quests[qid]["title"]
                q_links.append(f"**[{qt}](../quests/side-quests.md#{_slug_anchor(qt)})** (`{qid}`)")
        out.append(f"- **Quests Given:** {' → '.join(q_links)}")
    ks = ctx.gameplay.keepsakes.get(f"ks_{cid}")
    if ks:
        out.append(f"- **Friend Keepsake:** **{ks['name']}** (`ks_{cid}`)")

    taught = []
    for d in DISHES.values():
        if d.host == cid:
            taught.append(f"Dish: **[{d.name}](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (Ch. {d.chapter})")
    for bid, rec in BAIT_RECIPES.items():
        if rec.teller == cid:
            taught.append(f"Recipe Bait: **[{BAIT_BY_ID[bid].name}](../equipment/baits-and-kitchen.md#recipe-baits)**")
    for lid, lg in LEGENDARY_DATA.items():
        if lg["teller"] == cat["name"]:
            taught.append(f"Legendary Lead: **[{lg['name']}](../legendaries/{lid}.md)**")
    if taught:
        out.append(f"- **Recipes & Legendary Leads:** {' · '.join(taught)}")

    qcat = quest_cats_raw.get(cid, {})
    greetings = qcat.get("greetings", {})
    letters = qcat.get("letters", [])
    cookout_line = CALENDAR_DATA.get("cookout_lines", {}).get(cid)
    if greetings or letters or cookout_line:
        out.extend(["", "<details>", f"<summary>Greetings & Friend Letter — {cat['name']}</summary>", ""])
        for g_key, g_val in greetings.items():
            sample = g_val[0] if isinstance(g_val, list) and g_val else g_val
            out.append(f"- **Greeting (`{g_key}`):** *“{sample}”*")
        if cookout_line:
            out.append(f"- **Sunday Cookout Chat:** *“{cookout_line}”*")
        for let in letters:
            out.append(f"- **Friend Letter (via Pounce):** *“{let}”*")
        out.extend(["", "</details>"])
    out.append("")
    return out


def render_bot_page(ctx: WikiContext) -> str:
    """Generate ``wiki/characters/bot.md`` — Bot (Deckhand Unit 04) Complete Guide."""
    lines = [
        nav_bar(".."),
        "",
        "# Bot (Deckhand Unit 04) — Shells, Tools & Collar Guide",
        "",
        "**Bot** (pronoun *he*) is your earnest, literal, quietly funny tin-and-brass deckhand who rides the bow of every watercraft you pilot. His brass plate reads *Deckhand Unit 04*, stamped underneath with a unique name per save file (`Word-###`, such as *Argon-385* or *Copper-316*).",
        "",
        "## What Bot Does on the Water",
        "",
        "- **Scouting (`B` / Gamepad `Y` tap):** Sends Bot out to your nearest deployed trotline (or a short distance ahead of the bow if no line is set, or directly to the nearest pending quest scout waypoint!). He calls back the **water depth** (a general class—*skinny*, *middling*, or *deep*—until you buy the `$95` Depth Finder for exact feet/metres), **habitat ground**, and **recommended bait**. Pressing `B` (`Y` tap) again recalls him immediately.",
        "- **Enhanced Scout Reports:** Cooking **[Herbal Catfish Stew](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** lets Bot name the **two likeliest species** in every scout report for six game hours. Cooking **[Glacial Smoked Trout](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** extends his scout range by `25%` outside snow mist.",
        "- **Daily Favorable-Water Marks:** Up to once per game day (plus one bonus mark if you eat **Smoky Bass Tacos**), Bot marks nearby water (`≤ 300 m`) currently favored by weather or a Lake Day on your chart for two game hours.",
        "- **Dream Leads During Catnaps (`Z`):** Taking your first catnap (`2` game hours) in a `6`-hour Rested window can inspire a **Bot's Dream** habitat note under *What we heard* for a local species you haven't caught yet on that water.",
        "- **Accessible Captions:** Every shell's brass chime, ribbit-click, squeak, sub tick, and glass bell carries its own text caption.",
        "",
        "---",
        "",
        "## Stamped Name Generator",
        "",
        f"When a new save is created, Bot's name is deterministically drawn from a private SHA-256 fork of the save seed (`{len(BOT_PREFIXES)}` periodic-element prefixes × numbers `{BOT_SUFFIX_MIN}–{BOT_SUFFIX_MAX}` = **`{len(BOT_PREFIXES) * (BOT_SUFFIX_MAX - BOT_SUFFIX_MIN + 1):,}`** possible names):",
        "",
        "> " + ", ".join(f"`{p}`" for p in BOT_PREFIXES),
        "",
        "---",
        "",
        "## Bot Shells",
        "",
        "Swap shells for **free** anytime while docked at a landing (**Landing → Bot Tab**). Changing shells never resets Bot's name, saved notes, scouting progress, wool collar, or owned tools—and **any tool you own works regardless of which shell Bot is wearing!**",
        "",
        "| Shell ID | Shell Name | Unlocked By | Unlocks Tool | Palette (Body · Trim · Secondary) | Chime Caption |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for sh in BOT_SHELLS.values():
        unl = "Starting shell" if sh.chapter == 0 else f"Completing **[Chapter {sh.chapter}](../quests/story-walkthrough.md#chapter-{sh.chapter})**"
        tool = BOT_TOOLS[sh.tool_id]
        pal = f"`{rgb_to_hex(sh.body)}` · `{rgb_to_hex(sh.trim)}` · `{rgb_to_hex(sh.secondary)}`"
        lines.append(
            f"| `{sh.id}` | **{sh.name}** | {unl} | **{tool.name}** | {pal} | *“{sh.caption}”* |"
        )
    lines.extend(
        [
            "",
            "*Visual Note:* **Astral Starlight Bot** softly glows after dark, and enabling **Reduced Motion** in Settings stills decorative joint sway.",
            "",
            "---",
            "",
            "## Bot Tools",
            "",
            "Earning a shell permanently unlocks its matching tool for purchase in the landing's **Bot** tab (and two tools are gifted **for free** during the main story so you never hit a paywall!).",
            "",
            "| Tool ID | Tool Name | Price & Story Grant | Prerequisite | Exact In-Game Effect |",
            "| --- | --- | --- | --- | --- |",
            "| `sonar_grid` | **Sonar Grid** | `$150` | Classic Tin + **Depth Finder ($95)** | Overlays bathymetric depth contours directly onto your chart (`Tab` / `Back`). |",
            "| `reed_anchor` | **Reed Anchor** | `$120` (**Free** in Ch. 1 Step 2) | Frog Bot (or Chapter 1) | Allows setting trotlines inside dense **`reeds`** zones (Little Briar's Reed Passage & Starlight Nebula's Light-Reeds). |",
            f"| `wave_chime` | **Wave Chime** | `$180` | Rubber Duck Bot (Ch. 2) | Press **`G`** (gamepad **`LB`**) while slow (`< 0.5 m/s`) within `{_BOTTOOLS_CONSTS['CHIME_RADIUS_M']:g} m` of a set line: boosts **`surface`**-tagged species bite rates by **`{_BOTTOOLS_CONSTS['CHIME_SURFACE_MULT']:g}×`** for `{_BOTTOOLS_CONSTS['CHIME_LAST_MINUTES']:g}` game minutes (`{_BOTTOOLS_CONSTS['CHIME_COOLDOWN_MINUTES']:g}`-min cooldown). |",
            "| `thermo_scanner` | **Thermocline Scanner** | `$260` (**Free** in Ch. 3 Step 1) | Clockwork Copper Sub (or Ch. 3) | Displays live **`Cold layer X m`** readout on your HUD on Flathead Alpine & Crater Caldera so you can set lines inside the `6.0 m` cold band (`1.0×` vs `0.35×` for `cold` species). |",
            f"| `zero_g_winch` | **Zero-G Winch** | `$400` | Astral Starlight Bot (Ch. 5) | Prevents trotlines from drifting in Starlight Nebula **`current`** lanes, boosts **`current`**-tagged species by **`{_BOTTOOLS_CONSTS['WINCH_CURRENT_MULT']:g}×`**, gates **[The Nebula Weaver](../legendaries/nebula_weaver.md)**, and adds a floating-line flourish to Legendary hauls. |",
            "",
            "---",
            "",
            "## The Wool Collar Arc",
            "",
            "Bot cares more about the red wool collar Grandmother Whiskers knits him than any gadget aboard. Its state advances through five story beats and renders across all five shells (you can toggle **Collar visibility** in Settings anytime without affecting story continuity):",
            "",
            "| Stage ID | Collar State | Story Moment |",
            "| --- | --- | --- |",
        ]
    )
    stage_notes = {
        "none": "Start of a new morning before Chapter 1 is completed.",
        "received": "**Chapter 1 Complete:** Grandmother Whiskers knits Bot a snug wool collar after charting the Reed Passage.",
        "loose": "**Chapter 3 Complete:** High mountain winds on Flathead Alpine stretch the wool into a loose loop.",
        "retied": "**Chapter 4 Survey Marker (`story_c4_knot`):** Bot asks you to help pick an adjustable knot—**Square knot** (`square`), **Bow** (`bow`), or **Sailor's hitch** (`sailors_hitch`). You can also adjust it at a landing while loose.",
        "favorite": "**Chapter 5 Ending (`end_03`):** Back at Briar Landing, Bot touches his retied collar: *“Different knot. Still my favorite.”*",
    }
    for sid, sname in BOT_COLLAR_STAGES.items():
        lines.append(f"| `{sid}` | **{sname}** | {stage_notes.get(sid, '')} |")

    lines.extend(
        [
            "",
            "**Selectable Chapter 4 Knots:** " + " · ".join(f"**{lbl}** (`{kid}`)" for kid, lbl in BOT_KNOTS.items()),
            "",
        ]
    )
    return "\n".join(lines)


def render_boats_and_gear(ctx: WikiContext) -> str:
    """Generate ``wiki/equipment/boats-and-gear.md`` — All 24 Shop Boats + Reward Craft, Upgrades & Paint."""
    # Order boats in shop order: legacy 4 first, then sold boats by tier/price/id, then reward boats
    legacy = [next(b for b in BOAT_DATA if b["id"] == bid) for bid in LEGACY_BOATS]
    newer = sorted(
        (b for b in BOAT_DATA if b["id"] not in LEGACY_BOATS and not b.get("reward")),
        key=lambda b: (b["tier"], b["price"], b["id"]),
    )
    reward_boats = [b for b in BOAT_DATA if b.get("reward")]
    ordered_boats = legacy + newer + reward_boats

    lines = [
        nav_bar(".."),
        "",
        "# Boats, Motors, Gear & Paint — Complete Fleet Guide",
        "",
        f"*Trotline Purridise* features **{len(BOAT_DATA)} playable watercraft across 8 hull families** (`24` purchasable fleet models plus `{len(reward_boats)}` [Beta Tester Reward](../guides/skipper-and-controls.md#beta-tester-rewards) craft). Rather than forcing a rigid vertical power ladder, boats offer distinct **traits**, propulsion styles, drafts, line capacities, and cockpit layouts—and switching back to any boat you already own is always **free** at any landing!",
        "",
        "## Propulsion, Fuel & Battery Rules",
        "",
        "| Propulsion (`power`) | Fuel / Energy | Speed Scaling | Coast Rate | Special Notes |",
        "| --- | --- | --- | ---: | --- |",
        f"| **Paddle (`paddle`)** | None (Unlimited) | Fixed `top_speed` | `{COAST_RATE['paddle']:g}/s` | Stops short for precise positioning in tight coves and reeds. |",
        f"| **Oars (`oars`)** | None (Rowboat takes optional 18 kWh battery) | Fixed `top_speed` (Rowboat: `{ROWBOAT_ROW_SPEED:g} m/s` oars / `{ROWBOAT_ELECTRIC_SPEED:g} m/s` electric) | `{COAST_RATE['oars']:g}/s` | Rowboat can fit the **$350 9.9 hp Electric Trolling Motor** (`$0.35/kWh`, up to `5 kWh` charge per landing visit). |",
        f"| **Tiller (`tiller`)** | Gasoline (`${FUEL_PRICE:.2f}/L`) | **`MOTORS[tier] × speed_factor`** (`3.15` / `4.95` / `7.15 m/s` base) | `{COAST_RATE['tiller']:g}/s` | Benefits directly from **9.9 hp ($175)** and **15 hp ($400)** tiller outboard upgrades! |",
        f"| **Console (`console`)** | Gasoline (`${FUEL_PRICE:.2f}/L`) | Built-in `top_speed` | `{COAST_RATE['console']:g}/s` | Wheel-steered outboards with crisp handling. |",
        f"| **Inboard (`inboard`)** | Gasoline (`${FUEL_PRICE:.2f}/L`) | Built-in `top_speed` | `{COAST_RATE['inboard']:g}/s` | Heavy cruisers and trawlers that carry momentum smoothly. |",
        f"| **Sail (`sail`)** | Wind (`0 L/hr`) + Aux Tank (`${FUEL_PRICE:.2f}/L`) | Wind polar up to `sail_speed` (`1.8 m/s` aux motor) | `{COAST_RATE['sail']:g}/s` | Press **`Q`** to raise/lower sail. Fastest on a beam reach (`90°` to wind = `100%` polar); tack upwind (`0%` thrust within `45°` of headwind). |",
        f"| **Starlight (`starlight`)** | None (Unlimited) | Built-in `top_speed` | `{COAST_RATE['starlight']:g}/s` | Effortless low-drag cosmic glide (`0.22/s` coast). |",
        "",
        "### Fuel Economy & Towing",
        "",
        "- **Mode Economy:** Actual full-throttle fuel burn is **`0.5×` table rate in Cozy** (`2×` economy) and **`2/3×` table rate in Old Salt** (`1.5×` economy). Cooking **[Doc's Pecan Chowder](baits-and-kitchen.md#cooked-picnic-dishes)** multiplies fuel use by another **`0.75×`** (`25%` savings) for six game hours!",
        "- **Idle Ignition (`V`):** While an engine is ignited (`engine_on`) at zero throttle away from the dock, it sips **`4%`** of its mode-adjusted full-throttle rate—even at anchor. Press **`V`** (or Pause → *Turn the engine off*) to shut off idle burn completely.",
        "- **Refueling & Individual Tanks:** Every new powered boat arrives with a **full tank**, and each hull remembers its own fuel level. Refuel at the top row of the **Boats** tab (`$1.40/L`, sold in up-to-`5 L` fills).",
        "- **Calling a Tow (`R`):** Idle your boat (and lower the sail) and press **`R`**. Advances `1` game hour (deployed lines keep soaking!). **Free in Cozy**; in **Old Salt**, costs `min(your cash, $25 + 2% of active boat price)`—never stranding you even at `$0`.",
        "",
        "---",
        "",
        "## Boat Traits Reference",
        "",
        "| Trait | Mechanical / Visual Effect | Boats With This Trait |",
        "| --- | --- | --- |",
    ]
    trait_descs = {
        "shallow": "Ultra-shallow draft (`≤ 0.30 m` / `< 1 ft`) reaches skinny shore margins and flats without grounding.",
        "silent": "Boosts bite rates of **`shy`**-tagged species by **`1.15×`** while lines soak.",
        "hammock": "Allows taking a 2-hour **Catnap (`Z`)** while idling (`< 0.25 m/s`, sail down) without needing to anchor.",
        "galley": "Onboard stove lets you **cook Picnic Dishes and Recipe Baits (`K`)** anywhere on the water while anchored.",
        "trophy_rail": "Cockpit rail mounts up to **`4` carved wooden Trophy Replicas** (`F` / `X` on the Book's Trophy shelf).",
        "ice_hull": "Reinforced hull ignores Flathead Alpine's **`0.8×` `snow_mist` chop speed penalty**.",
        "wind_steady": "Ballasted hull resists **`snow_mist` mountain gust drift** while unanchored.",
        "glow": "Bioluminescent hull/lantern trim softly illuminates surrounding water at night.",
    }
    for tr, desc in trait_descs.items():
        holders = [b["name"] for b in ordered_boats if tr in b["traits"]]
        lines.append(f"| `{tr}` | {desc} | {', '.join(holders)} |")
    lines.append(
        "| *Innate Reed Hull* | **Reed Skiff Dugout** (`reed_dugout`) can set trotlines directly inside **`reeds`** zones even without Frog Bot's Reed Anchor. | Reed Skiff Dugout |"
    )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Complete 24-Boat Fleet Table",
            "",
            "*Livewell Note:* Standard Livewell upgrades (`40 → 80 → 140 lb`) apply to **Tier 2–7** boats (`upgraded_well + well_bonus`). **Tier 1** ultra-light craft and **Tier 8** flagships use `40 lb + well_bonus`.",
            "",
            "| Boat | Family (Tier) | Unlock & Where Sold | Price | Power | Speed | Lines | Tank (Burn) | Well Bonus | Draft | Traits |",
            "| --- | --- | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- |",
        ]
    )
    for b in ordered_boats:
        bid = b["id"]
        if b.get("reward"):
            unl_txt = "**Beta Reward** (Tier 3 code in Settings)"
            price_txt = "Reward (Not sold)"
        else:
            ch = 0 if bid in LEGACY_BOATS else UNLOCK_AFTER_CHAPTER[b["tier"]]
            unl_txt = "Start" if ch == 0 else f"After Ch. {ch}"
            sold = b.get("sold_at", ())
            if sold:
                unl_txt += " · **" + " & ".join(LAKES[lk]["landing"] for lk in sold) + " only**"
            else:
                unl_txt += " · All landings"
            price_txt = "Starting boat" if b["price"] == 0 else f"${b['price']:,}"
        pwr = b["power"]
        if pwr == "tiller":
            s0 = MOTORS[0]["speed"] * b["speed_factor"]
            s2 = MOTORS[2]["speed"] * b["speed_factor"]
            spd_txt = f"`{s0:.2f}–{s2:.2f} m/s` (6–15 hp)"
        elif pwr == "sail":
            spd_txt = f"Sail `{b['sail_speed']:g} m/s` (Aux `1.8`)"
        elif bid == "rowboat":
            spd_txt = f"Oars `{ROWBOAT_ROW_SPEED:g}` / Elec `{ROWBOAT_ELECTRIC_SPEED:g} m/s`"
        else:
            spd_txt = f"`{b.get('top_speed', 0):g} m/s`"

        tank_txt = f"`{b['tank']:g} L` (`{b['fuel_burn']:g} L/h`)" if b["tank"] > 0 else "—"
        wb = f"`+{b['well_bonus']:g} lb`" if b["well_bonus"] else "`+0 lb`"
        draft_txt = f"`{b['draft']:g} m` (`{m_to_ft(b['draft']):.1f} ft`)"
        tr_list = [f"`{t}`" for t in b["traits"]]
        if bid == "reed_dugout":
            tr_list.append("`reeds` set")
        tr_txt = ", ".join(tr_list) if tr_list else "—"
        lines.append(
            f"| **{b['name']}** (`{bid}`) | `{b['family']}` (T{b['tier']}) | {unl_txt} | {price_txt} | `{pwr}` | {spd_txt} | `{b['lines']}` | {tank_txt} | {wb} | {draft_txt} | {tr_txt} |"
        )

    # Boat blurbs by family
    lines.extend(["", "### Hull Families & Descriptions", ""])
    families_seen = []
    for b in ordered_boats:
        if b["family"] not in families_seen:
            families_seen.append(b["family"])
    for fam in families_seen:
        lines.append(f"#### `{fam}` Family")
        lines.append("")
        for b in [x for x in ordered_boats if x["family"] == fam]:
            length_m = b["bow"] - b["stern"]
            beam_m = b["half_beam"] * 2
            lines.append(
                f"- **{b['name']}** (`{length_m:.2f} m × {beam_m:.2f} m` / `{m_to_ft(length_m):.1f} ft × {m_to_ft(beam_m):.1f} ft`, Turn `{b['turn_factor']:g}`, Accel `{b['acceleration']:g}`): {b['blurb']}"
            )
        lines.append("")

    # Trotlines & Gear Upgrades
    lines.extend(
        [
            "---",
            "",
            "## Trotlines & Landing Shop Gear",
            "",
            "### Trotline Tiers (`Lines` Tab)",
            "",
            "Every deployed trotline can be divided into **1, 2, or 3 equal bait sections** (`Q` / `G` or gamepad `LB` while setting; `Tab` / `Back` switches section) and must sit at least **`16 m`** clear of other deployed lines.",
            "",
            "| Tier ID | Item Name | Hooks | Price | Span Length | Surface Buoys | Description |",
            "| --- | --- | ---: | ---: | --- | ---: | --- |",
        ]
    )
    for tid, row in LINE_TIERS.items():
        span_m = line_length(row["hooks"])
        buoys = 3 if row["hooks"] >= 18 else 2
        lines.append(
            f"| `{tid}` | **{row['name']}** | `{row['hooks']}` | {fmt_dollars(row['price'])} | `{span_m:.2f} m` (`{m_to_ft(span_m):.1f} ft`) | `{buoys}` | {row['blurb']} |"
        )

    lines.extend(
        [
            "",
            "### Motors, Livewells, Bait Boxes & Instruments (`Gear` Tab)",
            "",
            "| Category | Upgrade Tier | Price | Stat / Effect |",
            "| --- | --- | ---: | --- |",
        ]
    )
    for idx, m in enumerate(MOTORS):
        p_str = "Included" if m["price"] == 0 else fmt_dollars(m["price"])
        lines.append(
            f"| **Tiller Motor {idx + 1}** | **{m['name']}** | {p_str} | `{m['speed']:g} m/s` base speed on all `tiller` boats (`× speed_factor`) |"
        )
    lines.append(
        f"| **Rowboat Electric** | **9.9 hp Electric Trolling Motor** | {fmt_dollars(ROWBOAT_MOTOR_PRICE)} | `{ROWBOAT_ELECTRIC_SPEED:g} m/s` on Reinforced Rowboat (`{ROWBOAT_MOTOR_POWER_KW:g} kW`, `{ROWBOAT_BATTERY_KWH:g} kWh` battery; charges up to `{BATTERY_CHARGE_KWH:g} kWh`/visit at `${ELECTRICITY_PRICE:.2f}/kWh`) |"
    )
    for idx, (cap, pr) in enumerate(zip(WELLS, WELL_PRICE)):
        p_str = "Included" if pr == 0 else fmt_dollars(pr)
        lines.append(
            f"| **Livewell {idx + 1}** | **{cap:g} lb Livewell** | {p_str} | Base capacity `{cap:g} lb` (`+ well_bonus` on Tier 2–7 boats) |"
        )
    for idx, (cap, pr) in enumerate(zip(BOXES, BOX_PRICE)):
        p_str = "Included" if pr == 0 else fmt_dollars(pr)
        lines.append(
            f"| **Bait Box {idx + 1}** | **{cap} Piece Bait Box** | {p_str} | Holds up to `{cap}` total pieces across all 17 baits |"
        )
    lines.append(
        f"| **Instrument** | **Depth Finder** | {fmt_dollars(FINDER_PRICE)} | Exact water depth on HUD & Bot reports, live idle bait hint, and prerequisite for Bot's **Sonar Grid ($150)** |"
    )
    lines.append(
        f"| **Lighting** | **Bow Spotlight** | {fmt_dollars(LIGHT_PRICE)} | Illuminates night water ahead of the bow and unlocks **[Old Lantern](../legendaries/old_lantern.md)** on Little Briar |"
    )

    # Paint swatches
    lines.extend(
        [
            "",
            "---",
            "",
            "## Paint & Trim Swatches (`Paint` Tab & Tinker Thistle)",
            "",
            "Once purchased, any paint color stays owned permanently and can be re-applied for **free**.",
            "",
            "| Slot | Swatch ID | Label | Color Chip | Price |",
            "| --- | --- | --- | --- | ---: |",
        ]
    )
    for slot, items in PAINT.items():
        slot_lbl = PAINT_LABEL[slot]
        for pid, lbl, rgb, pr in items:
            p_str = "Included" if pr == 0 else fmt_dollars(pr)
            lines.append(f"| **{slot_lbl}** | `{pid}` | {lbl} | `{rgb_to_hex(rgb)}` | {p_str} |")
    lines.append("")
    return "\n".join(lines)


def render_baits_and_kitchen(ctx: WikiContext) -> str:
    """Generate ``wiki/equipment/baits-and-kitchen.md`` — All 17 Baits, 6 Pantry Items & 10 Dishes."""
    lines = [
        nav_bar(".."),
        "",
        "# Baits, Pantry & Kitchen Cookbook",
        "",
        "Press **`K`** on the water (or open the **Kitchen** tab at any landing; gamepad `Start` → `Y`) to inspect your pantry, eat a Kibble Tin, ask Bot to mark favorable nearby water, share a fish at a Sunday Cookout, or—while docked at a landing or anchored on a **`galley`** boat—cook **Picnic Dishes** and **Recipe Baits**!",
        "",
        "---",
        "",
        "## Ordinary Baits",
        "",
        "Sold by the dozen (`12` pieces) in the landing's **Bait** tab. Pulling a line refunds unused baited hooks directly back into your bait box (up to your box capacity of `48` / `96` / `180`).",
        "",
        "| Bait ID | Name | Price / Dozen | Per Hook | Stocked At | Field Note & Top `1.0×` Species |",
        "| --- | --- | ---: | ---: | --- | --- |",
    ]
    for b in ctx.ordinary_baits:
        sold = "All 5 landings" if "all" in b.sold_at else ", ".join(LAKE_FULL_NAMES[lk] for lk in b.sold_at)
        top_sp = [sp.name for sp in SPECIES if BAIT_MATCH[b.id].get(sp.id, 0) >= 1.0]
        sample = ", ".join(top_sp[:5]) + (f" (+{len(top_sp) - 5} more)" if len(top_sp) > 5 else "")
        lines.append(
            f"| `{b.id}` | **{b.name}** | ${b.price:g} | ${b.price / DOZEN:.2f} | {sold} | {b.blurb} *(1.0× matches: {sample})* |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Recipe Baits",
            "",
            "Taught for free when you talk to each **Legendary Clue Teller**. Cooking a batch consumes **`1` piece of Parent Bait A + `1` piece of Parent Bait B + `1` Pantry Ingredient** and produces **`12` pieces** (requiring `10` net free slots in your bait box).",
            "",
            "> [!TIP]",
            "> **Dual-Parent Affinity Rule:** Even on ordinary fishing trips, every Recipe Bait inherits **`max(parent_A_match, parent_B_match)`** for every standard species in the game—making them versatile multi-species baits in addition to hooking their signature Legendary!",
            "",
            "| Bait ID | Recipe Bait Name | Recipe (`1 + 1 + 1 → 12`) | Taught By | Legendary Hooked |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    leg_by_bait = {lg["bait"]: (lid, lg["name"]) for lid, lg in LEGENDARY_DATA.items() if lg.get("bait")}
    for b in ctx.recipe_baits:
        rec = BAIT_RECIPES[b.id]
        p1, p2 = (BAIT_BY_ID[p].name for p in rec.parents)
        ing = PANTRY[rec.ingredient].name
        leg_info = leg_by_bait.get(b.id)
        leg_link = f"**[{leg_info[1]}](../legendaries/{leg_info[0]}.md)**" if leg_info else "—"
        lines.append(
            f"| `{b.id}` | **{b.name}** | `{p1}` + `{p2}` + **{ing}** | **{ctx.cat_name(rec.teller)}** | {leg_link} |"
        )

    # Pantry Ingredients
    lines.extend(
        [
            "",
            "---",
            "",
            "## Pantry Ingredients",
            "",
            f"Your pantry holds up to **`{PANTRY_CAPACITY}` of each ingredient** simultaneously (`{PANTRY_CAPACITY * len(PANTRY)}` items total). Every Landing Host sells their regional specialty alongside universal **$3 Kibble Tins**, and sharing a fish at a **[Sunday Landing Cookout](../guides/calendar-and-weather.md#sunday-landing-cookouts)** gifts `1` local pantry item.",
            "",
            "| Item ID | Ingredient | Price | Sold By | Water | Used In |",
            "| --- | --- | ---: | --- | --- | --- |",
        ]
    )
    for item in PANTRY.values():
        host_lbl = "Every Landing Host" if item.host == "all" else f"**{ctx.cat_name(item.host)}**"
        lk_lbl = "All 5 Waters" if item.lake == "all" else f"[{LAKE_FULL_NAMES[item.lake]}](../lakes/{item.lake}.md)"
        uses = [d.name for d in DISHES.values() if d.ingredient == item.id]
        uses += [BAIT_BY_ID[bid].name for bid, r in BAIT_RECIPES.items() if r.ingredient == item.id]
        use_str = ", ".join(uses) if uses else "Quick snack (resets Old Salt hunger for 24h without replacing active picnic buff!)"
        lines.append(
            f"| `{item.id}` | **{item.name}** | ${item.price:g} | {host_lbl} | {lk_lbl} | {use_str} |"
        )

    # Cooked Picnic Dishes
    lines.extend(
        [
            "",
            "---",
            "",
            "## Cooked Picnic Dishes",
            "",
            f"Each Landing Host teaches **two dishes for free** when you speak to them during their story chapter. If you advance past a chapter before learning one, that host sells its **Recipe Card for `${DISH_CARD_PRICE}`** at their landing—nothing is ever permanently missable!",
            "",
            "### Fish-Safety Rules",
            "",
            "- **Protected Valuables Never Cooked:** **✦ Shiny**, **Treasured**, **`protected`**, and **Legendary** fish are completely excluded from cooking and Sunday cookouts.",
            "- **Smallest Eligible Fish First:** The confirmation dialog automatically picks your **lightest** matching livewell fish (`Up/Down` lets you choose a different ordinary fish before confirming).",
            "- **Buff Persistence:** You can have one active picnic buff at a time (eating a `$3` Kibble Tin resets Old Salt hunger without overwriting your picnic buff!). Six-hour (`360`-minute) buffs pause in menus and while offline; haul-charge buffs (`3` checks) persist across saves and lake travel.",
            "",
            "| Dish | Host & Chapter | Recipe (`Fish + Pantry`) | Duration / Charges | Exact Effect |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for d in DISHES.values():
        host_nm = ctx.cat_name(d.host)
        fg_lbl = FOOD_GROUP_LABELS.get(d.food, d.food.title())
        ing_nm = PANTRY[d.ingredient].name
        dur = f"`{d.minutes // 60} game hours` (`{d.minutes}m`)" if d.minutes else f"`{d.charges}` line check{'s' if d.charges != 1 else ''}"
        lines.append(
            f"| <a id=\"{_slug_anchor(d.name)}\"></a>**{d.name}** (`{d.id}`) | **{host_nm}** (Ch. {d.chapter}) | `1× {fg_lbl}` (`{d.food}`) + `1× {ing_nm}` | {dur} | {d.blurb} |"
        )
    lines.append("")
    return "\n".join(lines)


def generate_characters_and_gear_pages(ctx: WikiContext) -> dict[str, str]:
    return {
        "characters/README.md": render_characters_page(ctx),
        "characters/bot.md": render_bot_page(ctx),
        "equipment/boats-and-gear.md": render_boats_and_gear(ctx),
        "equipment/baits-and-kitchen.md": render_baits_and_kitchen(ctx),
    }
