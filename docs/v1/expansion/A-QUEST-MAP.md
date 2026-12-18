# A. Quest map — approved expansion

*Generated from `quest-map.json`. Status: **approved by Aven** (README, "Aven's decisions"). Nothing here is implemented or loaded by the game yet. Ids are final unless implementation finds a clash; the V3 ids `q01`–`q12` are kept exactly.*

**How to read a task cell:** journal `obj:` string — *objective type and mechanic id* · **primary type** [modifiers]. Mechanic ids: `a` = already in the game; `B1`–`B13` = small extensions; `C1`–`C3` = new features (all in `B-MECHANICS.md`). Modifiers: `N` night-only, `D` dawn/dusk window, `W` weather-gated, `B` Bot-ability-gated, `X` cross-lake, `L` Lake Day bonus line.

**Turn-in is not a task.** Every quest ends the existing way: return to the giver (or the named turn-in cat), who says the `ready` and `completion` lines. Items a task gave you (a tin, a cork, a towel) are handed over at turn-in.

## 1. Shape at a glance

| | Count | Tasks | Tasks per quest |
| --- | --- | --- | --- |
| Main quests | 27 | 115 | 4–6 (mean 4.3) |
| Side quests | 38 | 62 | 1–3 (mean 1.6) |
| **Total** | **65** | **177** | |

Side quests by family: 12 V3 quests kept unchanged · 11 legend hunts · 15 neighbour and traveller quests.

**The spine.** Every lake runs the same *shape* but not the same *tasks*: an arrival quest from the host (or Pip & Pebble on Briar) → three neighbour arcs that can be played in any order → the lake's *useful note* (the existing chapter), which opens once **all three** arcs are done (Aven's call, D1). Nothing closes, nothing fails. The ending still needs only the five notes.

```
mq_prologue → mq_briar_1 → {briar_2, briar_3, briar_4} ─all 3→ mq_briar_5 (ch. 1)
            → mq_cedar_1 → {cedar_2..4} ─all 3→ mq_cedar_5 (ch. 2)
            → mq_flathead_1 → {flathead_2..4} ─all 3→ mq_flathead_5 (ch. 3)
            → mq_crater_1 → {crater_2..4} ─all 3→ mq_crater_5 (ch. 4)
            → mq_nebula_1 → {nebula_2..4} ─all 3→ mq_nebula_5 (ch. 5) → mq_homecoming
```

Story path: **all 27 main quests, 115 tasks** (prologue, then per lake: arrival, three arcs and the note, then the homecoming), plus Captain Maeve's V3 quest *The Channel Run*, which her arc now needs first (D13). README D1 has the length estimate.

## 2. Main quests

### `mq_prologue` — *The Old Fish Book* (Little Briar; giver **grandmother_whiskers**)

**Reward:** The Fishypedia and its short pencil (existing) · **Unlocks:** mq_briar_1

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Set a trotline (F) anywhere near the landing. — *a line_set (area briar:landing_edge)* · **LINE** ← `story_c0_s1` | grandmother_whiskers |
| t2 | Send Bot to scout (B). — *a scout_report (lake briar)* · **SCOUT** ← `story_c0_s2` | grandmother_whiskers |
| t3 | Check your line and bring up your first fish. — *a catch_species (any, briar)* · **CATCH-C** ← `story_c0_s2` | grandmother_whiskers |
| t4 | Show your first fish to Grandmother Whiskers at the landing. — *B1 show_fish* · **DELIVER** ← `story_c0_s3` | grandmother_whiskers |
| t5 | Find Pip & Pebble on North flats. — *a talk_to pip_pebble* · **TALK** ← `story_c1_s1` | pip_pebble |

### `mq_briar_1` — *A Map With a Hole* (Little Briar; giver **pip_pebble**)

**Requires:** mq_prologue · **Reward:** $95 · Pip's map chart layer (neighbors' spots) · **Unlocks:** mq_briar_2, mq_briar_3, mq_briar_4

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Help Bot fish Pebble's crayon tin out of North flats. — *B3 retrieve (waypoint briar:crayon_tin)* · **RETRIEVE** | pip_pebble |
| t2 | Set a trotline on North flats so its floats mark the reed edge on Pip's map. — *a line_set (zone briar:flats)* · **LINE** | pip_pebble |
| t3 | Sketch the reed wall from North flats for the map. — *C1 sketch (landmark reed_wall)* · **SKETCH** | pip_pebble |
| t4 | Ask 3 Little Briar neighbors what they know about the reeds. — *B10 ask_around (any 3 of moss, willow, silas, gus, marigold, biscuit)* · **TALK** | pip_pebble |

### `mq_briar_2` — *The Heron Road* (Little Briar; giver **old_gus**)

**Requires:** mq_briar_1 · **Reward:** $120 · Heron road chart layer · birdhouses stay on the snags

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Have Bot scout South rocks. — *a scout_report (zone briar:rocks)* · **SCOUT** ← `wc_old_gus_a` | old_gus |
| t2 | Watch the herons at dawn: stay anchored at South rocks for 20 game minutes (05:00–07:00). — *B5 observe (anchor_idle + windows)* · **OBSERVE** [D] | old_gus |
| t3 | Pick up Silas's 3 birdhouses at Creek inlet. — *B2 fetch (talk_to silas grants 3 birdhouse)* · **DELIVER** | silas |
| t4 | Put a birdhouse on each of the 3 marked snags along the heron road. — *B4 place (waypoints briar:snag_1..3)* · **BUILD** ← `wc_silas_b` | silas |
| t5 | Sketch a heron for Willow. — *C1 sketch (wildlife heron, briar)* · **SKETCH** | willow |

### `mq_briar_3` — *The Still Listener* (Little Briar; giver **elder_moss**)

**Requires:** mq_briar_1 · **Reward:** $95

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Take a catnap in Cypress shore while Elder Moss keeps watch. — *a catnap (zone briar:cypress)* · **NAP** ← `wc_elder_moss_b` | elder_moss |
| t2 | Follow Marigold as she swims the reed edge. — *C2 follow (path briar:marigold_swim)* · **FOLLOW** ← `wc_marigold_a` | marigold |
| t3 | Collect Biscuit's sack of crumbs from her barge on North flats. — *B2 fetch (talk_to biscuit grants crumb_sack)* · **DELIVER** | biscuit |
| t4 | Scatter the crumbs at the cool spot Marigold found, then stay anchored there 20 game minutes and watch. — *B4 place (crumb_sack at briar:reed_seep) then B5 observe* · **OBSERVE** | elder_moss |

### `mq_briar_4` — *Lantern Light* (Little Briar; giver **master_cinder**)

**Requires:** mq_briar_1 · **Reward:** $95

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | After 20:00, lead Master Cinder's skiff from Deep hole to the landing edge. — *C2 lead (path briar:cinder_home, windows 20:00–04:00)* · **ESCORT** [N] | master_cinder |
| t2 | Ask Grandmother Whiskers what Master Cinder saw as a kitten. — *a talk_to grandmother_whiskers* · **TALK** | grandmother_whiskers |
| t3 | Watch the fireflies over the reed edge: stay anchored on North flats for 20 game minutes (20:00–02:00). — *B5 observe (windows; Firefly Night line)* · **OBSERVE** [NL] | master_cinder |
| t4 | Sketch the firefly lane. — *C1 sketch (wildlife firefly, briar, night)* · **SKETCH** [N] | master_cinder |

### `mq_briar_5` — *The Reed Passage* (Little Briar; giver **pip_pebble** · turn-in **grandmother_whiskers**)

**Requires:** mq_briar_2, mq_briar_3 and mq_briar_4 · **Reward:** Frog Bot shell · wool collar · Reed Passage chart layer · Book page Little Briar · **Unlocks:** chapter 1 complete → mq_cedar_1

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Send Bot to scout 3 marked points along the reed edge (any order). — *a scout_report (waypoints briar:reed_edge_1..3)* · **SCOUT** ← `story_c1_s2` | pip_pebble |
| t2 | Set the Reed Anchor in the Reed Passage. — *a tool_use reed_anchor (zone briar:reeds)* · **TOOL** [B] ← `story_c1_s2` | pip_pebble |
| t3 | Catch any fish in the Reed Passage. — *a catch_species (any, zone briar:reeds)* · **CATCH-C** ← `story_c1_s3` | pip_pebble |
| t4 | Row the whole Reed Passage, end to end. — *a visit_sequence (waypoints briar:reed_passage_south, briar:reed_passage_north)* · **TRAVEL** | pip_pebble |

### `mq_cedar_1` — *Wrong Directions* (Cedar Creek; giver **doc_barnaby**)

**Requires:** chapter 1 · **Reward:** $140 · **Unlocks:** mq_cedar_2, mq_cedar_3, mq_cedar_4

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Follow Doc's old directions: pass his 3 landmarks in order. — *a visit_sequence (waypoints cedar:doc_route_1..3)* · **TRAVEL** ← `story_c2_s1` | doc_barnaby |
| t2 | Have Bot scout the spot where the blue jug used to sit. — *a scout_report (waypoint cedar:doc_route_3)* · **SCOUT** | doc_barnaby |
| t3 | Ask Patch to look in his box of lost things on Clear Creek coves. — *B2 fetch (talk_to patch grants blue_cork)* · **DELIVER** | patch |
| t4 | Set a line where the jug used to sit and check it after 30 active minutes. — *a line_check (area cedar:old_jug_spot)* · **LINE** | doc_barnaby |

### `mq_cedar_2` — *Slow Turns* (Cedar Creek; giver **captain_maeve**)

**Requires:** mq_cedar_1 and q08_channel_run · **Reward:** $175

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Pass Captain Maeve's 4 practice buoys in order at half throttle or slower. — *a visit_sequence + B9 max_speed (practice_buoy_1..4)* · **RACE** ← `wc_captain_maeve_b` | captain_maeve |
| t2 | Help Bot unhook the practice buoy that drifted off its mark. — *B3 retrieve (waypoint cedar:practice_buoy_stray)* · **RETRIEVE** | captain_maeve |
| t3 | Take the buoy to Sparky at Creek channels for a new shackle. — *B2 deliver → sparky (returns mended_buoy)* · **BUILD** | sparky |
| t4 | Set the mended buoy back on its mark in Clear Creek coves. — *B4 place (waypoint cedar:practice_buoy_4)* · **BUILD** | captain_maeve |
| t5 | Follow Kit on her ranger loop: flats, coves and landing. — *C2 follow (path cedar:kit_loop)* · **FOLLOW** ← `wc_kit_a` | kit |

### `mq_cedar_3` — *Under the Pecans* (Cedar Creek; giver **belle_pecan**)

**Requires:** mq_cedar_1 · **Reward:** $175

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Catch a fish in Flooded shoreline in the afternoon shade (13:00–17:00). — *a catch_species (any, zone cedar:cypress, window)* · **CATCH-C** ← `wc_belle_pecan_a` | belle_pecan |
| t2 | Keep it in the livewell and show it to Dr. Alder in Southern basin. — *B1 show_fish → dr_alder* · **DELIVER** | dr_alder |
| t3 | Let it go again under the pecans in Flooded shoreline. — *B1 release_fish (zone cedar:cypress)* · **RELEASE** | belle_pecan |
| t4 | At dusk (17:00–20:00), listen for the drum in Southern basin and sketch the sound. — *C1 sketch (sound drum_grunt, cedar:deep, window) — new sound asset* · **SKETCH** [D] | dr_alder |
| t5 | Solve Quill's verse to find where something blue was seen. — *C3 riddle spot (hidden waypoint cedar:quill_glint)* · **PUZZLE** | quill |

### `mq_cedar_4` — *Lamps on the Pool* (Cedar Creek; giver **senora_luz**)

**Requires:** mq_cedar_1 · **Reward:** $140

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | After 19:00, pass the 3 lamp buoys around the Marked Pool in order. — *a visit_sequence (lamp_buoy_1..3, windows 19:00–04:00)* · **TRAVEL** [N] ← `wc_senora_luz_a` | senora_luz |
| t2 | Fetch lamp oil from Doc's marina. — *B2 fetch (talk_to doc_barnaby grants lamp_oil)* · **DELIVER** | doc_barnaby |
| t3 | After 19:00, refill the dark lamp buoy. — *B4 place (lamp_oil at cedar:lamp_buoy_2, windows)* · **BUILD** [N] | senora_luz |
| t4 | Hank's test: premium or heavy line · chicken liver · Creek channels · 60 active minutes, then check it. — *a line_check (min_tier prem, bait liver, zone cedar:inlet, 60)* · **LINE** ← `wc_hank_mudpaw_a` | hank_mudpaw |

### `mq_cedar_5` — *The Drifted Marker* (Cedar Creek; giver **doc_barnaby**)

**Requires:** mq_cedar_2, mq_cedar_3 and mq_cedar_4 · **Reward:** Rubber Duck shell · Wave Chime · Marked Pool sign · Flathead travel · Book page Cedar Creek · **Unlocks:** chapter 2 complete → mq_flathead_1

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Follow the 3 drift buoys in order to find the blue jug. — *a visit_sequence (cedar:drift_buoy_1..3)* · **TRAVEL** ← `story_c2_s2` | doc_barnaby |
| t2 | From the last drift buoy, help Bot bring the blue jug back off Dam riprap. — *B3 retrieve (waypoint cedar:blue_jug, from drift_buoy_3)* · **RETRIEVE** | doc_barnaby |
| t3 | Set the blue jug at the new edge of the Marked Pool. — *B4 place (waypoint cedar:jug_mark)* · **BUILD** | doc_barnaby |
| t4 | Set a premium or heavy line in the Marked Pool and let it soak 60 active minutes, then check it. — *a line_check (min_tier prem, area cedar:marked_pool, 60)* · **LINE** ← `story_c2_s3` | doc_barnaby |

### `mq_flathead_1` — *Warm Your Paws* (Flathead Alpine; giver **captain_huckleberry**)

**Requires:** chapter 2 · **Reward:** $295 · **Unlocks:** mq_flathead_2, mq_flathead_3, mq_flathead_4

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Try Huckleberry's old note: set a line at 35–45 ft in Glacial trench between 16:00 and 20:00, and check it after 30 active minutes. — *a line_check + B12 depth_ft band + set_window* · **LINE** ← `story_c3_s1` | captain_huckleberry |
| t2 | Warm up: cook any dish at the outpost stove. — *a cook_dish (any)* · **COOK** | captain_huckleberry |
| t3 | Carry a warm huckleberry pie to Bramble on Gravel flats. — *B2 deliver (huckle_pie_slice → bramble)* · **DELIVER** | bramble |
| t4 | Sketch the wind in the larches for the outpost guestbook. — *C1 sketch (sound larch_wind)* · **SKETCH** | captain_huckleberry |

### `mq_flathead_2` — *One Wind* (Flathead Alpine; giver **dakota**)

**Requires:** mq_flathead_1 · **Reward:** $295 · Thermocline Scanner (loan)

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Follow Dakota's canoe across Big open water. — *C2 follow (path flathead:dakota_crossing)* · **FOLLOW** ← `wc_dakota_a` | dakota |
| t2 | Ask Mitzi about wind and cold water. — *a talk_to mitzi (task reward: thermo_scanner)* · **TALK** | mitzi |
| t3 | Use the Thermocline Scanner on Flathead. — *a tool_use thermo_scanner (lake flathead)* · **TOOL** [B] ← `wc_mitzi_a` | mitzi |
| t4 | After 20:00, set a line inside the cold layer in Glacial trench and check it. — *a line_check (zone flathead:deep, in_cold_band, set_window 20:00–04:00)* · **LINE** [NB] ← `wc_torvald_a` | torvald |

### `mq_flathead_3` — *Snow Light* (Flathead Alpine; giver **freya**)

**Requires:** mq_flathead_1 · **Reward:** $295

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Wait anchored in Snowmelt inlet for 30 game minutes during snow mist. — *a wait_weather (snow_mist, zone flathead:inlet, 30)* · **OBSERVE** [W] ← `wc_freya_a` | freya |
| t2 | Help Bot find Freya's lens cap in Snowmelt inlet. — *B3 retrieve (waypoint flathead:lens_cap)* · **RETRIEVE** | freya |
| t3 | Test Bramble's sleeping sack: take a catnap on Gravel flats. — *a catnap (zone flathead:flats)* · **NAP** ← `wc_bramble_a` | bramble |
| t4 | Bring Ingrid a live trout from Flathead to carve from life. — *B1 show_fish (group trout, lake flathead) → ingrid* · **DELIVER** | ingrid |

### `mq_flathead_4` — *Uncle's Stories* (Flathead Alpine; giver **bjorn**)

**Requires:** mq_flathead_1 · **Reward:** $295

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Hear Captain Huckleberry's Whopper story on 3 different days. — *a talk_to captain_huckleberry (distinct_days 3)* · **TALK** ← `wc_bjorn_a`, `host_flathead` | bjorn |
| t2 | Ask Willa Larch for the old basket with a note woven in its lid. — *B2 fetch (talk_to willa_larch grants old_basket)* · **DELIVER** | willa_larch |
| t3 | Catch a bull trout and watch it go back. Bot notes how deep it was. — *a catch_species bull_trout (auto-release) + B7 depth report* · **CATCH-S** ← `wc_elk_ears_eli_a` | elk_ears_eli |
| t4 | Count owls with Elk-Ears Eli: stay anchored on Gravel reefs 30 game minutes after 20:00. — *B5 observe (anchor_idle, windows 20:00–04:00)* · **OBSERVE** [N] ← `wc_elk_ears_eli_b` | elk_ears_eli |

### `mq_flathead_5` — *Two Readings* (Flathead Alpine; giver **captain_huckleberry**)

**Requires:** mq_flathead_2, mq_flathead_3 and mq_flathead_4 (on accept: a Thermocline Scanner if the Skipper has none) · **Reward:** Clockwork Copper Sub shell · Thermocline Scanner (yours) · Crater travel · Book page Flathead Alpine · **Unlocks:** chapter 3 complete → mq_crater_1

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Have Bot report in Glacial trench in the morning (06:00–10:00). — *a scout_report (zone flathead:deep, window 1)* · **SCOUT** [DB] ← `story_c3_s2` | captain_huckleberry |
| t2 | Have Bot report in Glacial trench again in the afternoon (14:00–18:00). — *a scout_report (zone flathead:deep, window 2)* · **SCOUT** [B] ← `story_c3_s2` | captain_huckleberry |
| t3 | Catch any cold-water fish from a line set inside the cold layer. — *a catch_species (tag cold, in_cold_band)* · **CATCH-C** [B] ← `story_c3_s3` | captain_huckleberry |
| t4 | Cook Glacial Smoked Trout at the outpost stove. — *a cook_dish smoked_trout* · **COOK** | captain_huckleberry |

### `mq_crater_1` — *A Gap in the Chart* (Crater Caldera; giver **sora**)

**Requires:** chapter 3 · **Reward:** $420 · **Unlocks:** mq_crater_2, mq_crater_3, mq_crater_4

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Visit the 3 marked safe coves. — *a visit_zones (waypoints crater:safe_cove_1..3)* · **TRAVEL** ← `story_c4_s1` | sora |
| t2 | Sketch the survey marker from Caldera Rim Dock. — *C1 sketch (landmark survey_marker, any weather)* · **SKETCH** | sora |
| t3 | Ask Ember what her lookout log says about the fog. — *a talk_to ember* · **TALK** | ember |
| t4 | Have Bot scout Cobalt deep so Sora can check her depths. — *a scout_report (zone crater:deep)* · **SCOUT** | sora |

### `mq_crater_2` — *The Bathhouse* (Crater Caldera; giver **nyx**)

**Requires:** mq_crater_1 · **Reward:** $420 · the bathhouse lanterns stay lit

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Set a line with ember grubs in Thermal springs, let it soak 60 active minutes, then check it. — *a line_check (bait grub, zone crater:springs, 60)* · **LINE** ← `wc_nyx_a` | nyx |
| t2 | Cook Cobalt Mineral Broth and bring a cup to Ashby on Pumice shelf. — *a cook_dish mineral_broth + B2 deliver (dish) → ashby* · **COOK** ← `wc_ashby_b` | ashby |
| t3 | After 20:00, hang Fumi's 3 paper lanterns along the bathhouse walk. — *B4 place (waypoints crater:bath_lantern_1..3, windows)* · **BUILD** [N] | fumi |
| t4 | At dawn, stay anchored in Thermal springs for 20 game minutes and watch the water (05:00–07:00). — *B5 observe (windows)* · **OBSERVE** [D] | nyx |

### `mq_crater_3` — *Glass Shore* (Crater Caldera; giver **ignis**)

**Requires:** mq_crater_1 · **Reward:** $420

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Have Bot scout Obsidian cliffs. — *a scout_report (zone crater:rocks)* · **SCOUT** ← `wc_ignis_a` | ignis |
| t2 | Be Ignis's dive buddy: follow along the cinder isle shallows. — *C2 follow (path crater:ignis_shallows)* · **FOLLOW** | ignis |
| t3 | Help Bot catch the pumice stone floating off Pumice shelf, and trade it to Basalt Bea. — *B3 retrieve + B2 trade (pumice → glass_pebble)* · **TRADE** ← `wc_basalt_bea_a` | basalt_bea |
| t4 | Catch a Lahontan cutthroat while Tamsin watches, and see it go back. — *a catch_species lahontan_cutthroat (auto-release)* · **CATCH-S** ← `wc_tamsin_a` | tamsin |

### `mq_crater_4` — *The Lookout* (Crater Caldera; giver **ember**)

**Requires:** mq_crater_1 · **Reward:** $420 · Mist's poem (Fire-Lizard gate)

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Do Ember's lookout loop: travel 500 m in Caldera open. — *a travel_distance (zone crater:open, 500)* · **TRAVEL** ← `wc_ember_a` | ember |
| t2 | Wait anchored in Caldera open for 30 game minutes while it's clear. — *a wait_weather (clear, zone crater:open, 30)* · **OBSERVE** [W] ← `wc_juno_a` | juno |
| t3 | On a clear night (20:00–24:00), sketch the stars on the water in Caldera open for Juno. — *C1 sketch (sky_reflection, clear, windows 20:00–24:00)* · **SKETCH** [NW] | juno |
| t4 | Wait anchored in Drowned pines 30 game minutes in the after-midnight fog (00:00–04:00), then hear Mist's poem. — *a wait_weather (fog, zone crater:cypress, 30) then talk_to mist* · **OBSERVE** [W] ← `wc_mist_a` | mist |

### `mq_crater_5` — *The Fog Marker* (Crater Caldera; giver **sora**)

**Requires:** mq_crater_2, mq_crater_3 and mq_crater_4 · **Reward:** Star reading · Nebula travel · Book page Crater Caldera · **Unlocks:** chapter 4 complete → mq_nebula_1

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Wait in one of the 3 marked coves until the fog clears. Anchored time adds up; drifting does not reset it. — *a wait_weather (fog→clear, areas crater:safe_cove_1..3, 20)* · **OBSERVE** [W] ← `story_c4_s2` | sora |
| t2 | Have Bot scout the survey marker. — *a scout_report (waypoint crater:survey_marker)* · **SCOUT** ← `story_c4_s3` | sora |
| t3 | On a clear night (20:00–24:00), stay anchored by the survey marker for 20 game minutes and watch it. — *B5 observe (windows 20:00–24:00 + weather clear; beat marker_glint)* · **OBSERVE** [NW] | sora |
| t4 | Sketch the survey marker again, now that you can see it. — *C1 sketch (landmark survey_marker, clear)* · **SKETCH** [W] | sora |

### `mq_nebula_1` — *Salutations!* (Starlight Nebula; giver **astra_9**)

**Requires:** chapter 4 · **Reward:** $560 · **Unlocks:** mq_nebula_2, mq_nebula_3, mq_nebula_4

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Lead Professor Astra-9 home from Stardust shoals to Cosmic Drift Station. — *C2 lead (path nebula:astra_home)* · **ESCORT** ← `story_c5_s1` | astra_9 |
| t2 | Show Professor Astra-9 a fish from the Lagoon, and tell her its size in feet. — *B1 show_fish (lake nebula) → astra_9* · **DELIVER** ← `host_nebula` | astra_9 |
| t3 | Stay anchored near the calm reflection in Nebula open for 20 game minutes. — *B5 observe (area nebula:calm_reflection)* · **OBSERVE** | astra_9 |
| t4 | Have Bot count the survey buoys around the calm reflection. — *a scout_report (area nebula:calm_reflection)* · **SCOUT** | astra_9 |

### `mq_nebula_2` — *Slow Is a Speed* (Starlight Nebula; giver **rigel**)

**Requires:** mq_nebula_1 · **Reward:** $560

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Race Comet up the comet stream. — *C2 race (path nebula:comet_stream; no fail)* · **RACE** ← `wc_comet_a` | comet |
| t2 | Take a catnap by the comet stream. — *a catnap (zone nebula:inlet)* · **NAP** ← `wc_comet_b` | comet |
| t3 | Sail 300 m in Astral current with Rigel, at half throttle or slower. — *a travel_distance + B9 max_speed* · **RACE** ← `wc_rigel_a` | rigel |
| t4 | Solve Vega's riddle: find where three bright stars touch the water. — *C3 riddle spot (hidden waypoint nebula:three_stars)* · **PUZZLE** | vega |

### `mq_nebula_3` — *The Light-Reed String* (Starlight Nebula; giver **lyra**)

**Requires:** mq_nebula_1 · **Reward:** $700

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Catch any fish in Light-reeds. — *a catch_species (any, zone nebula:reeds)* · **CATCH-C** ← `wc_lyra_a` | lyra |
| t2 | Help Bot cut one humming light-reed for Lyra's harp. — *B3 retrieve (waypoint nebula:hum_reed)* · **RETRIEVE** | lyra |
| t3 | Wearing the Frog shell, set the Reed Anchor in Light-reeds for Andi. — *a tool_use reed_anchor (+ shell frog)* · **TOOL** [B] ← `wc_andi_b` | andi |
| t4 | Stay anchored in Astral current for 30 game minutes while Nebula-Paws practices. — *a anchor_idle (zone nebula:current, 30)* · **OBSERVE** ← `wc_nebula_paws_a` | nebula_paws |
| t5 | Come to Lyra's concert at Cosmic Drift Station (19:00–21:00). — *B13 gathering (nebula:landing, window, hail lyra)* · **EVENT** [D] | lyra |

### `mq_nebula_4` — *Hold Fast* (Starlight Nebula; giver **orion_cat**)

**Requires:** mq_nebula_1 · **Reward:** $560

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Set a line in Astral current, let it soak 60 active minutes, then check how far it drifted. — *a line_check (zone nebula:current, 60)* · **LINE** ← `wc_orion_cat_a` | orion_cat |
| t2 | Cook Moon-Milk Pudding and bring Selene the spoon. — *a cook_dish moon_pudding (grants spoon) + B2 deliver* · **COOK** ← `wc_selene_a` | selene |
| t3 | Tie Selene's moon-garden raft fast with Orion-Cat's old knot. — *B4 place (mooring at nebula:garden_mooring)* · **BUILD** | selene |
| t4 | After 20:00, lead Twinkle's skiff and her lanternfish home to Void well. — *C2 lead (path nebula:twinkle_home, windows)* · **ESCORT** [N] | twinkle |

### `mq_nebula_5` — *Settle In* (Starlight Nebula; giver **astra_9** · turn-in **(completes in the Star-Whale scene)**)

**Requires:** mq_nebula_2, mq_nebula_3 and mq_nebula_4 · **Reward:** Astral Starlight shell · Zero-G Winch · Book page Starlight Nebula · **Unlocks:** chapter 5 complete → mq_homecoming

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Take up your trotlines on the Lagoon, so nothing tugs at the water. — *B12 lines_out = 0 (lake nebula)* · **LINE** | astra_9 |
| t2 | Help Bot collect the 3 rings of survey buoys from the calm reflection. — *B3 retrieve (waypoints nebula:survey_ring_1..3)* · **RETRIEVE** | astra_9 |
| t3 | Anchor near the calm reflection in Nebula open and choose "Settle in". — *a settle (zone nebula:open, cues 3)* · **NAP** ← `story_c5_s2` | astra_9 |
| t4 | Draw the Star-Whale in the book. — *C1 sketch (star_whale; the existing Draw it prompt)* · **SKETCH** | astra_9 |

### `mq_homecoming` — *The First New Page* (Little Briar; giver **grandmother_whiskers**)

**Requires:** chapter 5 · **Reward:** The Book of Five Waters (retitled) · credits · **Unlocks:** post-game

| # | Task (journal `obj:`) — mechanic · type | For |
| --- | --- | --- |
| t1 | Sail home to Briar Landing. — *a visit_zones (briar:landing)* · **TRAVEL** [X] | grandmother_whiskers |
| t2 | Fetch Grandmother's good thread from Biscuit's barge. — *B2 fetch (talk_to biscuit grants good_thread)* · **DELIVER** | biscuit |
| t3 | Ask Postmaster Pounce to bring the radio. Pounce waits at Briar Landing today. — *a talk_to pounce (pinned at briar:landing)* · **TALK** | pounce |
| t4 | Hang 3 lanterns along the Briar Landing dock. — *B4 place (waypoints briar:dock_lantern_1..3)* · **BUILD** | grandmother_whiskers |
| t5 | Cook a dish to share at the reading. — *a cook_dish (any)* · **COOK** | grandmother_whiskers |
| t6 | Come to Briar Landing at dusk (18:00–22:00) to read the five notes. — *B13 gathering (briar:landing, window) → end_01..03* · **EVENT** [D] ← `story_c5_s3` | grandmother_whiskers |

## 3. Side quests

### 3.1 V3 quests, kept exactly (save- and contract-safe)

| Quest | Lake · giver | Tasks — mechanic · type | Requires | Reward |
| --- | --- | --- | --- | --- |
| `q01_tea_leaves_deep_holes` *Tea Leaves & Deep Holes* | Little Briar · grandmother_whiskers | t1. Existing: set a standard 12-hook worm line in Lily cove and send Bot to scout it. — *a line_scout (V3 contract)* · **LINE** | — | unchanged |
| `q02_lonely_star_current` *The Lonely Star Current* | Cedar Creek · doc_barnaby | t1. Existing: standard 12-hook minnow line on Dam riprap, 60 active minutes, then check it. — *a line_check (V3 contract)* · **LINE** | — | unchanged |
| `q03_unstrung_line` *The Unstrung Line* | Little Briar · elder_moss | t1. Existing: stay anchored in Cypress shore for 2 game hours. — *a anchor_idle (V3 contract)* · **OBSERVE** | — | unchanged · ripple_01 |
| `q04_great_contour_chart` *The Great Contour Chart* | Little Briar · pip_pebble | t1. Existing: Bot scouts North flats. — *a scout_report (V3 contract)* · **SCOUT** | — | unchanged · ripple_02 |
| `q05_moonlight_trotlines` *Moonlight Trotlines* | Little Briar · master_cinder | t1. Existing: standard 12-hook shad line in Deep hole, set 20:00–04:00, 60 active minutes, then check it. — *a line_check (V3 contract)* · **LINE** [N] | — | unchanged · ripple_03 |
| `q06_unrepeatable_sunrise` *The Unrepeatable Sunrise* | Little Briar · willow | t1. Existing: a golden shiner from Lily cove on worms, 05:00–08:00, into the livewell. — *a fish_livewell (V3 contract)* · **CATCH-S** [D] | — | unchanged · ripple_04 |
| `q07_art_of_the_nap` *The Art of the Nap* | Little Briar · silas | t1. Existing: stay anchored in Creek inlet for 2 game hours. — *a anchor_idle (V3 contract)* · **OBSERVE** | — | unchanged · ripple_05 |
| `q08_channel_run` *The Channel Run* | Cedar Creek · captain_maeve | t1. Existing: travel 300 m in Cedar open water. — *a travel_distance (V3 contract)* · **TRAVEL** | — | unchanged · ripple_06 |
| `q09_quiet_channel` *The Quiet Channel* | Cedar Creek · sparky | t1. Existing: standard 12-hook liver line in Creek channels, 60 active minutes, then check it. — *a line_check (V3 contract)* · **LINE** | — | unchanged · ripple_07 |
| `q10_ballad_lonely_star` *Ballad of the Lonely Star* | Cedar Creek · quill | t1. Existing: visit Dam riprap, Clear Creek coves and Cedar open water. — *a visit_zones (V3 contract)* · **TRAVEL** | — | unchanged · ripple_08 |
| `q11_deep_water_drift` *The Deep-Water Drift* | Cedar Creek · dr_alder | t1. Existing: premium 18-hook shad line in Southern basin; Bot scouts it, then check it. — *a line_scout_check (V3 contract)* · **LINE** | — | unchanged · ripple_09 |
| `q12_first_voyage` *The First Voyage* | Cedar Creek · patch | t1. Existing: landing → Clear Creek coves → landing, in order. — *a visit_sequence (V3 contract)* · **TRAVEL** | — | unchanged · ripple_10 |

### 3.2 Legend hunts (one per told legendary; the Star-Whale stays in the story)

| Quest | Lake · giver | Tasks — mechanic · type | Requires | Reward |
| --- | --- | --- | --- | --- |
| `sq_old_lantern` *Old Lantern* | Little Briar · master_cinder | t1. Ask Grandmother Whiskers about the gold fish under the landing. — *a talk_to grandmother_whiskers (task reward: recipe lantern_liver)* · **TALK**<br>t2. Cook Lantern Liver (chicken liver + dough balls + Briar herbs). — *B8 cook_bait lantern_liver* · **COOK**<br>t3. Record Old Lantern: 20:00–24:00, a line 50–150 m from the slip, Lantern Liver, Spotlight owned. — *a catch_species old_lantern* · **CATCH-S** [N] ← `wc_master_cinder_b` | mq_briar_4 and q05_moonlight_trotlines | $75 · ks_master_cinder (Moon lantern) |
| `sq_lily_queen` *The Lily Queen* | Little Briar · willow | t1. Wait with Willow in Lily cove for 30 game minutes while it's misty. — *a wait_weather (mist, zone briar:lilies, 30) (task reward: recipe queens_breakfast)* · **OBSERVE** [W] ← `wc_willow_b`<br>t2. Cook Queen's Breakfast (live minnows + crawfish + Briar herbs). — *B8 cook_bait queens_breakfast* · **COOK**<br>t3. Record the Lily Queen: Lily cove or Reed Passage, 05:00–08:00, mist or drizzle, Queen's Breakfast. — *a catch_species lily_queen* · **CATCH-S** [DW] | chapter 1 and q06_unrepeatable_sunrise | $75 · ks_willow (Misty watercolor) |
| `sq_spillway_monster` *Lullaby* | Cedar Creek · senora_luz | t1. Record the Spillway Monster: heavy line, cut shad, the Marked Pool, 20:00–04:00. — *a catch_species spillway_monster* · **CATCH-S** [N] ← `wc_senora_luz_b`<br>t2. Stay anchored by the Marked Pool for 10 game minutes while Señora Luz sings. — *B5 observe (area cedar:marked_pool, windows)* · **OBSERVE** [N] | mq_cedar_4 | $70 · ks_senora_luz (Lamp glass) |
| `sq_leviathan` *Believe Me* | Cedar Creek · hank_mudpaw | t1. Cook Pecan-Smoked Shad (cut shad + chicken liver + pecan smoke chips). — *B8 cook_bait pecan_smoked_shad* · **COOK**<br>t2. Record the Channel Leviathan: Creek channels, 22:00–02:00, within 6 game hours after rain, Pecan-Smoked Shad. — *a catch_species channel_leviathan* · **CATCH-S** [NW] ← `wc_hank_mudpaw_b` | mq_cedar_4 · chapter 2 | $70 · ks_hank_mudpaw (Lineman's lantern) |
| `sq_guardian` *The Last Verse* | Cedar Creek · quill | t1. Witness the Whiskered Guardian in Southern basin at dusk (18:00–20:00). — *a catch_species whiskered_guardian (witnessed)* · **OBSERVE** [D] ← `wc_quill_b`<br>t2. Sketch the Guardian's whiskers on the water for Quill. — *C1 sketch (whiskered_guardian; prompt inside the witness scene)* · **SKETCH** [D] | any 8 of ripple_01..10 (existing), mq_cedar_3 and q10_ballad_lonely_star | $70 · ks_quill (Ballad sheet) |
| `sq_glacial_phantom` *One Picture* | Flathead Alpine · freya | t1. At dawn (05:00–09:00), find the cold band in Snowmelt inlet with the Thermocline Scanner. — *a tool_use thermo_scanner + B5 windows* · **TOOL** [DB]<br>t2. Cook Phantom Roe (trout roe + live minnows + huckleberries). — *B8 cook_bait phantom_roe* · **COOK**<br>t3. Record the Glacial Phantom: Snowmelt inlet, 05:00–09:00, snow mist, Phantom Roe, a line in the cold band. It is always released. — *a catch_species glacial_phantom* · **CATCH-S** [DWB] ← `wc_freya_b` | mq_flathead_3 · chapter 3 | $220 · ks_freya (Freya's photo of you) |
| `sq_old_silverhead` *Before I Really Retire* | Flathead Alpine · torvald | t1. Cook Huckleberry Minnow Mash (live minnows + dough balls + huckleberries). — *B8 cook_bait huckleberry_mash* · **COOK**<br>t2. Record Old Silverhead: Glacial trench, 03:00–07:00, clear sky, Huckleberry Minnow Mash, a line in the cold band. — *a catch_species old_silverhead* · **CATCH-S** [NWB] ← `wc_torvald_b` | mq_flathead_2 | $150 · ks_torvald (Brass depth weight) |
| `sq_whopper` *Prove Him Right* | Flathead Alpine · bjorn | t1. Record Huckleberry's Whopper: Gravel reefs, 22:00–02:00, snow mist, trout roe. — *a catch_species huckleberrys_whopper* · **CATCH-S** [NW] ← `wc_bjorn_b`<br>t2. Tell Captain Huckleberry, with Bjorn there to hear it. — *a talk_to captain_huckleberry (bjorn pinned at the outpost)* · **TALK** | mq_flathead_4 | $150 · ks_bjorn (Tall-tale tin cup) |
| `sq_obsidian_gar` *Black Glass* | Crater Caldera · ignis | t1. Cook Mineral Shad (cut shad + ember grubs + mineral salt). — *B8 cook_bait mineral_shad* · **COOK**<br>t2. Record the Obsidian Gar: Obsidian cliffs, 16:00–20:00, clear sky, Mineral Shad. — *a catch_species obsidian_gar* · **CATCH-S** [W] ← `wc_ignis_b` | mq_crater_3 · chapter 4 | $210 · ks_ignis (Obsidian bead) |
| `sq_fire_lizard` *The Old Bather* | Crater Caldera · nyx | t1. Cook Ember Grub Dumplings (ember grubs + dough balls + mineral salt). — *B8 cook_bait ember_dumpling* · **COOK**<br>t2. Record the Caldera Fire-Lizard: Thermal springs, 00:00–04:00, fog, Ember Grub Dumpling. — *a catch_species caldera_fire_lizard* · **CATCH-S** [NW] ← `wc_nyx_b` | mq_crater_2 and mq_crater_4 (Mist's poem) | $210 · ks_nyx (Bathhouse token) |
| `sq_nebula_weaver` *The Dance* | Starlight Nebula · nebula_paws | t1. Hold a line steady in Astral current with the Zero-G Winch. — *a tool_use zero_g_winch* · **TOOL** [B] ← `wc_orion_cat_b`<br>t2. Cook Moon-Milk Stardust (star-dust + trout roe + moon-milk). — *B8 cook_bait moonmilk_stardust* · **COOK**<br>t3. Record the Nebula Weaver: Astral current, 20:00–24:00, aurora, Moon-Milk Stardust, Winch on. — *a catch_species nebula_weaver* · **CATCH-S** [NWB] ← `wc_nebula_paws_b` | chapter 5 | $420 · ks_nebula_paws (Glass chime) |

### 3.3 Neighbour and traveller quests

| Quest | Lake · giver | Tasks — mechanic · type | Requires | Reward |
| --- | --- | --- | --- | --- |
| `sq_biscuit` *Taste Test* | Little Briar · biscuit | t1. Catch any fish on Biscuit's dough balls (a dozen are provided). — *a catch_species (any, bait dough) · on_accept dough ×12* · **CATCH-C** ← `wc_biscuit_a`<br>t2. Bring a cooked dish to the Sunday cookout at Briar Landing (17:00–20:00). — *a attend_event cookout + B13 bring dish* · **EVENT** ← `wc_biscuit_b` | mq_homecoming | $50 · ks_biscuit (Bread-loaf buoy) |
| `sq_marigold` *Rainy-Day Ears* | Little Briar · marigold | t1. Stay anchored anywhere on Little Briar 30 game minutes while it rains, so Marigold can shelter. — *a wait_weather (drizzle, lake briar, 30)* · **OBSERVE** [W] ← `wc_marigold_b`<br>t2. Fetch a dry towel from Grandmother Whiskers for Marigold. — *B2 fetch (talk_to grandmother_whiskers grants towel)* · **DELIVER** | mq_briar_3 | $50 · ks_marigold (Swim cap) |
| `sq_old_gus` *A Loon for Gus* | Little Briar · old_gus | t1. Record a loon calling on Flathead Alpine at dawn or dusk. — *C1 sketch (sound loon, lake flathead, windows)* · **SKETCH** [DX] ← `wc_old_gus_b` | mq_briar_2 · Flathead travel | $25 · ks_old_gus (Ferry bell) |
| `sq_kit` *Badge Day* | Cedar Creek · kit | t1. Standard or better line · nightcrawlers · Upper lake flats · 60 active minutes, then check it while Kit watches. — *a line_check (min_tier std, bait worm, zone cedar:flats, 60)* · **LINE** ← `wc_kit_b`<br>t2. Lead Kit's paddleboat back to Caney Creek landing after it tips (again). — *C2 lead (path cedar:kit_home)* · **ESCORT** | mq_cedar_2 | $70 · ks_kit (Ranger badge) |
| `sq_patch` *Treasure Tour* | Cedar Creek · patch | t1. Solve Patch's 3 treasure riddles around Cedar Creek. — *C3 riddle spots (3 hidden waypoints)* · **PUZZLE** ← `wc_patch_b`<br>t2. Help Bot fish the treasure up from the last riddle spot. — *B3 retrieve (waypoint cedar:patch_treasure)* · **RETRIEVE** | mq_cedar_1 and q12_first_voyage | $70 · ks_patch (Lucky spoon) |
| `sq_mitzi` *Two Lakes, One Layer* | Flathead Alpine · mitzi | t1. Use the Thermocline Scanner on Crater Caldera. — *a tool_use thermo_scanner (lake crater)* · **TOOL** [BX] ← `wc_mitzi_b`<br>t2. Ask Sora whether the caldera's cold layer moves too. — *a talk_to sora* · **TALK** [X] | mq_flathead_2 · Crater travel | $150 · ks_mitzi (Rock hammer) |
| `sq_bramble` *Cocoa Science* | Flathead Alpine · bramble | t1. Fetch a thermos of fog cocoa from Ashby on Crater Caldera. — *B2 fetch (talk_to ashby grants cocoa_thermos)* · **DELIVER** [X] ← `wc_bramble_b` | mq_flathead_3 · Crater travel | $75 · ks_bramble (Wool mitten) |
| `sq_fog_names` *Fog Names* | Crater Caldera · sora | t1. Wait anchored in any Crater fog for 30 game minutes. It comes in after midnight. — *a wait_weather (fog, lake crater, 30)* · **OBSERVE** [W] ← `host_crater`<br>t2. Sketch the fog for the margin of Sora's chart. — *C1 sketch (weather fog, lake crater)* · **SKETCH** [W] | mq_crater_1 | $210 (repeatable: a new fog name each time, no further $210) |
| `sq_basalt_bea` *A Stone From Every Lake* | Crater Caldera · basalt_bea | t1. Help Bot pick up a stone from the rocky shore on Little Briar, Cedar Creek and Flathead Alpine. — *B3 retrieve (waypoints briar:bea_stone, cedar:bea_stone, flathead:bea_stone)* · **RETRIEVE** [X] ← `wc_basalt_bea_b` | mq_crater_3 | $105 · ks_basalt_bea (Pocket stone) |
| `sq_fumi` *Your Lantern* | Crater Caldera · fumi | t1. Show Fumi your favorite fish, so she knows your color. — *B1 show_fish (any; sets lantern colour)* · **DELIVER** ← `wc_fumi_b`<br>t2. After 20:00, hang your lantern in Moss gardens. — *B4 place (waypoint crater:your_lantern, windows)* · **BUILD** [N] ← `wc_fumi_a` | mq_crater_2 | $210 · ks_fumi (Paper lantern) |
| `sq_andi` *Tell Me About Frogs* | Starlight Nebula · andi | t1. Record the frogs singing on Little Briar. — *C1 sketch (sound frog, lake briar)* · **SKETCH** [X] ← `wc_andi_a` | mq_nebula_3 and sq_pounce | $140 · ks_andi (Frog drawing) |
| `sq_twinkle` *The Edge-Sitter* | Starlight Nebula · twinkle | t1. After dark, catch an event-horizon goby in Void well on star-dust. — *a catch_species event_horizon_goby (bait stardust)* · **CATCH-S** [N] ← `wc_twinkle_b`<br>t2. Let it go again at the edge of Void well. — *B1 release_fish (zone nebula:deep)* · **RELEASE** [N] | mq_nebula_4 | $280 · ks_twinkle (Shepherd's crook) |
| `sq_rigel` *Burst* | Starlight Nebula · rigel | t1. Catch a supernova salmon from a line that has soaked at least 2 active hours. — *a catch_species supernova_salmon + B7 min_soak_minutes 120* · **CATCH-S** ← `wc_rigel_b` | mq_nebula_2 | $140 · ks_rigel (Sail patch) |
| `sq_thistle` *The Worst Joke on the Lake* | Any lake · thistle | t1. Ask 3 cats, on any lakes, for their worst joke. Then find Tinker Thistle on a Saturday. — *B10 ask_around (any 3 water-cats) · turn-in on Saturday* · **TALK** | — | a shell paint of your choice |
| `sq_pounce` *Return to Sender* | Any lake · pounce | t1. Work out who the smudged letter is for: a frog stamp, a pecan smell, and very careful handwriting. — *C3 deduction (choose the addressee; Bot hint ladder; no wrong-answer cost)* · **PUZZLE**<br>t2. Deliver the letter to Andi at Cosmic Drift Station. — *B2 deliver → andi* · **DELIVER** [X] | Nebula travel | cash · a Pounce stamp for the Book's inside cover |

## 4. Task-type tally

One primary type per task. Modifiers are counted separately, because a task can be both, say, an observe task and night-only and weather-gated.

| Type | Main | Side | Total | Share |
| --- | --- | --- | --- | --- |
| Scout (Bot looks and reports) | 10 | 1 | 11 | 6% |
| Trotline craft (set / soak / check with conditions) | 10 | 6 | 16 | 9% |
| Catch a specific species | 2 | 13 | 15 | 8% |
| Catch under a condition (place, time, bait, shade) | 5 | 1 | 6 | 3% |
| Release on purpose | 1 | 1 | 2 | 1% |
| Fetch, carry or show (item, dish or live fish) | 11 | 4 | 15 | 8% |
| Trade | 1 | 0 | 1 | 1% |
| Retrieve (Bot fishes a lost thing out) | 6 | 2 | 8 | 5% |
| Build, repair or place | 8 | 1 | 9 | 5% |
| Follow a moving neighbour | 4 | 0 | 4 | 2% |
| Lead / escort a neighbour | 3 | 1 | 4 | 2% |
| Race or pace (race, slow sail, throttle cap) | 3 | 0 | 3 | 2% |
| Travel / explore (distance, places, routes) | 7 | 3 | 10 | 6% |
| Observe / wait (anchored watch, weather wait, witness) | 12 | 7 | 19 | 11% |
| Record (Field Sketch of a sight or sound) | 9 | 4 | 13 | 7% |
| Puzzle (riddle spot, deduction) | 2 | 2 | 4 | 2% |
| Cook (dish or recipe bait) | 5 | 8 | 13 | 7% |
| Use a Bot tool | 3 | 3 | 6 | 3% |
| Nap / settle | 4 | 0 | 4 | 2% |
| Talk (someone other than the giver; story days; ask around) | 7 | 4 | 11 | 6% |
| Gathering (cookout, concert, the reading) | 2 | 1 | 3 | 2% |
| **All tasks** | **115** | **62** | **177** | |

| Modifier | Main | Side | Total |
| --- | --- | --- | --- |
| night-only | 11 | 12 | 23 |
| dawn/dusk window | 6 | 7 | 13 |
| weather-gated | 7 | 12 | 19 |
| Bot-ability-gated | 7 | 6 | 13 |
| cross-lake | 1 | 7 | 8 |
| Lake Day bonus line | 1 | 0 | 1 |

**Catching** (specific or conditional) is 21 of 177 tasks (12%). Most of those are the legend hunts, where the catch is the point. Of the main-quest tasks, 7 of 115 are catches.

**What the tasks need from the engine:**

| Needs | Tasks | Share |
| --- | --- | --- |
| runs on what the game has today (a) | 86 | 49% |
| needs a small extension (B) | 65 | 37% |
| needs a new feature (C) | 26 | 15% |

**Tasks using each extension or feature** (a task can use more than one):

| Mechanic | Tasks | | Mechanic | Tasks |
| --- | --- | --- | --- | --- |
| B1 | 7 | | B9 | 2 |
| B2 | 14 | | B10 | 2 |
| B3 | 9 | | B12 | 2 |
| B4 | 9 | | B13 | 3 |
| B5 | 9 | | C1 | 13 |
| B7 | 2 | | C2 | 9 |
| B8 | 8 | | C3 | 4 |

## 5. Per-lake balance

| Lake | Main quests | Main tasks | Side quests | Side tasks | Quest cash today | Quest cash after the expansion |
| --- | --- | --- | --- | --- | --- | --- |
| Little Briar | 7 | 32 | 11 | 17 | $679 | $680 |
| Cedar Creek | 5 | 22 | 11 | 16 | $967 | $980 |
| Flathead Alpine | 5 | 20 | 5 | 10 | $1920 | $1925 |
| Crater Caldera | 5 | 20 | 5 | 9 | $2640 | $2625 |
| Starlight Nebula | 5 | 21 | 4 | 7 | $3360 | $3360 |
| Travellers | — | — | 2 | 3 | — | (shell paint, stamp) |

Cash is spread per task so each lake pays what its quests pay today (`quests.json`, kinds a, b and host). V3 rewards are unchanged. The story notes keep their existing non-cash rewards. Totals are rounded to $5 per quest. Economy tuning stays with `02 §15`.

Briar and Cedar carry the twelve V3 quests, so they have more side quests. The later lakes get their extra content in the main arcs instead.

## 6. Friendship ledger (Ripples and Keepsakes)

Rule: a cat becomes an **Acquaintance** at the first task you finish for them (anywhere: arc, side quest or V3 quest), and a **Friend** when every task listed for them is done. Ripples 11–44 are granted at Acquaintance, and each Keepsake at Friend. The ten V3 cats keep Ripples 01–10 on their V3 quest exactly as today, so the Whiskered Guardian gate (8 of 10) is unchanged. 44 Ripples and 44 Keepsakes, as now. The Keepsake is handed over in a one-bubble `<cat>.befriend` line on the first hail after the cat's last task; where that task already ends with the cat giving something (every side quest's done line, and a few main-quest gifts), that line is the befriend. Quest order makes sure such a line is always the cat's last favor: its quest requires the cat's other quests (Aven's call, D13), and `questmap.py` checks it. Each befriend line is marked in C1–C5.

| Lake | Cat | Tasks for this cat | Ripple at | Keepsake at |
| --- | --- | --- | --- | --- |
| briar | elder_moss | `mq_briar_3.t1`, `mq_briar_3.t4`, `q03_unstrung_line.t1` | `q03` (V3) | after the last of these |
| briar | pip_pebble | `mq_prologue.t5`, `mq_briar_1.t1`, `mq_briar_1.t2`, `mq_briar_1.t3`, `mq_briar_1.t4`, `mq_briar_5.t1`, `mq_briar_5.t2`, `mq_briar_5.t3`, `mq_briar_5.t4`, `q04_great_contour_chart.t1` | `q04` (V3) | after the last of these |
| briar | master_cinder | `mq_briar_4.t1`, `mq_briar_4.t3`, `mq_briar_4.t4`, `q05_moonlight_trotlines.t1`, `sq_old_lantern.t2`, `sq_old_lantern.t3` | `q05` (V3) | after the last of these |
| briar | willow | `mq_briar_2.t5`, `q06_unrepeatable_sunrise.t1`, `sq_lily_queen.t1`, `sq_lily_queen.t2`, `sq_lily_queen.t3` | `q06` (V3) | after the last of these |
| briar | silas | `mq_briar_2.t3`, `mq_briar_2.t4`, `q07_art_of_the_nap.t1` | `q07` (V3) | after the last of these |
| briar | marigold | `mq_briar_3.t2`, `sq_marigold.t1`, `sq_marigold.t2` | first of these | after the last of these |
| briar | old_gus | `mq_briar_2.t1`, `mq_briar_2.t2`, `sq_old_gus.t1` | first of these | after the last of these |
| briar | biscuit | `mq_briar_3.t3`, `mq_homecoming.t2`, `sq_biscuit.t1`, `sq_biscuit.t2` | first of these | after the last of these |
| cedar | captain_maeve | `mq_cedar_2.t1`, `mq_cedar_2.t2`, `mq_cedar_2.t4`, `q08_channel_run.t1` | `q08` (V3) | after the last of these |
| cedar | sparky | `mq_cedar_2.t3`, `q09_quiet_channel.t1` | `q09` (V3) | after the last of these |
| cedar | quill | `mq_cedar_3.t5`, `q10_ballad_lonely_star.t1`, `sq_guardian.t1`, `sq_guardian.t2` | `q10` (V3) | after the last of these |
| cedar | dr_alder | `mq_cedar_3.t2`, `mq_cedar_3.t4`, `q11_deep_water_drift.t1` | `q11` (V3) | after the last of these |
| cedar | patch | `mq_cedar_1.t3`, `q12_first_voyage.t1`, `sq_patch.t1`, `sq_patch.t2` | `q12` (V3) | after the last of these |
| cedar | hank_mudpaw | `mq_cedar_4.t4`, `sq_leviathan.t1`, `sq_leviathan.t2` | first of these | after the last of these |
| cedar | belle_pecan | `mq_cedar_3.t1`, `mq_cedar_3.t3` | first of these | after the last of these |
| cedar | senora_luz | `mq_cedar_4.t1`, `mq_cedar_4.t3`, `sq_spillway_monster.t1`, `sq_spillway_monster.t2` | first of these | after the last of these |
| cedar | kit | `mq_cedar_2.t5`, `sq_kit.t1`, `sq_kit.t2` | first of these | after the last of these |
| flathead | torvald | `mq_flathead_2.t4`, `sq_old_silverhead.t1`, `sq_old_silverhead.t2` | first of these | after the last of these |
| flathead | freya | `mq_flathead_3.t1`, `mq_flathead_3.t2`, `sq_glacial_phantom.t1`, `sq_glacial_phantom.t2`, `sq_glacial_phantom.t3` | first of these | after the last of these |
| flathead | bramble | `mq_flathead_1.t3`, `mq_flathead_3.t3`, `sq_bramble.t1` | first of these | after the last of these |
| flathead | ingrid | `mq_flathead_3.t4` | first of these | after the last of these |
| flathead | elk_ears_eli | `mq_flathead_4.t3`, `mq_flathead_4.t4` | first of these | after the last of these |
| flathead | bjorn | `mq_flathead_4.t1`, `sq_whopper.t1`, `sq_whopper.t2` | first of these | after the last of these |
| flathead | willa_larch | `mq_flathead_4.t2` | first of these | after the last of these |
| flathead | dakota | `mq_flathead_2.t1` | first of these | after the last of these |
| flathead | mitzi | `mq_flathead_2.t2`, `mq_flathead_2.t3`, `sq_mitzi.t1`, `sq_mitzi.t2` | first of these | after the last of these |
| crater | nyx | `mq_crater_2.t1`, `mq_crater_2.t4`, `sq_fire_lizard.t1`, `sq_fire_lizard.t2` | first of these | after the last of these |
| crater | ignis | `mq_crater_3.t1`, `mq_crater_3.t2`, `sq_obsidian_gar.t1`, `sq_obsidian_gar.t2` | first of these | after the last of these |
| crater | ashby | `mq_crater_2.t2` | first of these | after the last of these |
| crater | basalt_bea | `mq_crater_3.t3`, `sq_basalt_bea.t1` | first of these | after the last of these |
| crater | fumi | `mq_crater_2.t3`, `sq_fumi.t1`, `sq_fumi.t2` | first of these | after the last of these |
| crater | ember | `mq_crater_1.t3`, `mq_crater_4.t1` | first of these | after the last of these |
| crater | mist | `mq_crater_4.t4` | first of these | after the last of these |
| crater | juno | `mq_crater_4.t2`, `mq_crater_4.t3` | first of these | after the last of these |
| crater | tamsin | `mq_crater_3.t4` | first of these | after the last of these |
| nebula | orion_cat | `mq_nebula_4.t1`, `sq_nebula_weaver.t1` | first of these | after the last of these |
| nebula | nebula_paws | `mq_nebula_3.t4`, `sq_nebula_weaver.t2`, `sq_nebula_weaver.t3` | first of these | after the last of these |
| nebula | comet | `mq_nebula_2.t1`, `mq_nebula_2.t2` | first of these | after the last of these |
| nebula | lyra | `mq_nebula_3.t1`, `mq_nebula_3.t2`, `mq_nebula_3.t5` | first of these | after the last of these |
| nebula | vega | `mq_nebula_2.t4` | first of these | after the last of these |
| nebula | selene | `mq_nebula_4.t2`, `mq_nebula_4.t3` | first of these | after the last of these |
| nebula | andi | `mq_nebula_3.t3`, `sq_andi.t1`, `sq_pounce.t2` | first of these | after the last of these |
| nebula | twinkle | `mq_nebula_4.t4`, `sq_twinkle.t1`, `sq_twinkle.t2` | first of these | after the last of these |
| nebula | rigel | `mq_nebula_2.t3`, `sq_rigel.t1` | first of these | after the last of these |

Every one of the 45 water-cats has at least one task. Hosts and travellers have no Ripple or Keepsake (unchanged).

## 7. Legacy disposition (every current quest id)

`absorbed` = its objective lives on as the named task. `retired` = cut, with the reason. Saves from before the expansion don't carry over (Aven's call, D4), so nothing here is mapped at load; the table is a record of where each old quest went. The new task inherits only rewards it doesn't already give.

| Current id | Fate | Where / why |
| --- | --- | --- |
| `wc_elder_moss_b` | absorbed | mq_briar_3.t1 |
| `wc_pip_pebble_b` | retired | book census (identify 10); Pip & Pebble's friendship now runs through A Map With a Hole and The Reed Passage |
| `wc_master_cinder_b` | absorbed | sq_old_lantern.t3 |
| `wc_willow_b` | absorbed | sq_lily_queen.t1 |
| `wc_silas_b` | absorbed | mq_briar_2.t4 |
| `wc_marigold_a` | absorbed | mq_briar_3.t2 |
| `wc_marigold_b` | absorbed | sq_marigold.t1 |
| `wc_old_gus_a` | absorbed | mq_briar_2.t1 |
| `wc_old_gus_b` | absorbed | sq_old_gus.t1 |
| `wc_biscuit_a` | absorbed | sq_biscuit.t1 |
| `wc_biscuit_b` | absorbed | sq_biscuit.t2 |
| `wc_captain_maeve_b` | absorbed | mq_cedar_2.t1 |
| `wc_sparky_b` | retired | ring the chime on Cedar; Sparky's friendship runs through Slow Turns and q09 |
| `wc_quill_b` | absorbed | sq_guardian.t1 |
| `wc_dr_alder_b` | retired | book census (identify 20); replaced by listening for the drum in Under the Pecans |
| `wc_patch_b` | absorbed | sq_patch.t1 |
| `wc_hank_mudpaw_a` | absorbed | mq_cedar_4.t4 |
| `wc_hank_mudpaw_b` | absorbed | sq_leviathan.t2 |
| `wc_belle_pecan_a` | absorbed | mq_cedar_3.t1 |
| `wc_belle_pecan_b` | retired | cookout; cookouts consolidated into Taste Test; Belle's pie lines move to Belle's cookout greeting |
| `wc_senora_luz_a` | absorbed | mq_cedar_4.t1 |
| `wc_senora_luz_b` | absorbed | sq_spillway_monster.t1 |
| `wc_kit_a` | absorbed | mq_cedar_2.t5 |
| `wc_kit_b` | absorbed | sq_kit.t1 |
| `wc_torvald_a` | absorbed | mq_flathead_2.t4 |
| `wc_torvald_b` | absorbed | sq_old_silverhead.t2 |
| `wc_freya_a` | absorbed | mq_flathead_3.t1 |
| `wc_freya_b` | absorbed | sq_glacial_phantom.t3 |
| `wc_bramble_a` | absorbed | mq_flathead_3.t3 |
| `wc_bramble_b` | absorbed | sq_bramble.t1 |
| `wc_ingrid_a` | retired | book census (identify 8); replaced by Bring Ingrid a live trout (Snow Light) |
| `wc_ingrid_b` | retired | catch a burbot; folded into Ingrid's carving task (Snow Light) |
| `wc_elk_ears_eli_a` | absorbed | mq_flathead_4.t3 |
| `wc_elk_ears_eli_b` | absorbed | mq_flathead_4.t4 |
| `wc_bjorn_a` | absorbed | mq_flathead_4.t1 |
| `wc_bjorn_b` | absorbed | sq_whopper.t1 |
| `wc_willa_larch_a` | retired | catch 3 yellow perch; replaced by the old basket (Uncle's Stories) |
| `wc_willa_larch_b` | retired | cookout; cookouts consolidated into Taste Test |
| `wc_dakota_a` | absorbed | mq_flathead_2.t1 |
| `wc_dakota_b` | retired | catch 4 trout species; cut |
| `wc_mitzi_a` | absorbed | mq_flathead_2.t3 |
| `wc_mitzi_b` | absorbed | sq_mitzi.t1 |
| `wc_nyx_a` | absorbed | mq_crater_2.t1 |
| `wc_nyx_b` | absorbed | sq_fire_lizard.t2 |
| `wc_ignis_a` | absorbed | mq_crater_3.t1 |
| `wc_ignis_b` | absorbed | sq_obsidian_gar.t2 |
| `wc_ashby_a` | retired | wait in fog; fog waits consolidated (Fog Names, The Lookout, The Fog Marker) |
| `wc_ashby_b` | absorbed | mq_crater_2.t2 |
| `wc_basalt_bea_a` | absorbed | mq_crater_3.t3 |
| `wc_basalt_bea_b` | absorbed | sq_basalt_bea.t1 |
| `wc_fumi_a` | absorbed | sq_fumi.t2 |
| `wc_fumi_b` | absorbed | sq_fumi.t1 |
| `wc_ember_a` | absorbed | mq_crater_4.t1 |
| `wc_ember_b` | retired | talk after ch. 4; becomes Ember's after_ch4 greeting |
| `wc_mist_a` | absorbed | mq_crater_4.t4 |
| `wc_mist_b` | retired | catch a fog mudminnow; cut (Mist's friendship runs through The Lookout) |
| `wc_juno_a` | absorbed | mq_crater_4.t2 |
| `wc_juno_b` | retired | talk after ch. 5; becomes Juno's befriend line, which waits for chapter 5 |
| `wc_tamsin_a` | absorbed | mq_crater_3.t4 |
| `wc_tamsin_b` | retired | book census (identify 15); Tamsin's friendship runs through Glass Shore |
| `wc_orion_cat_a` | absorbed | mq_nebula_4.t1 |
| `wc_orion_cat_b` | absorbed | sq_nebula_weaver.t1 |
| `wc_nebula_paws_a` | absorbed | mq_nebula_3.t4 |
| `wc_nebula_paws_b` | absorbed | sq_nebula_weaver.t3 |
| `wc_comet_a` | absorbed | mq_nebula_2.t1 |
| `wc_comet_b` | absorbed | mq_nebula_2.t2 |
| `wc_lyra_a` | absorbed | mq_nebula_3.t1 |
| `wc_lyra_b` | retired | cookout; replaced by Lyra's concert (The Light-Reed String) |
| `wc_vega_a` | retired | visit 4 zones; replaced by Vega's star riddle (Slow Is a Speed) |
| `wc_vega_b` | retired | book census (identify 10); cut |
| `wc_selene_a` | absorbed | mq_nebula_4.t2 |
| `wc_selene_b` | retired | catch a sun and a moon fish; cut (Selene's friendship runs through Hold Fast) |
| `wc_andi_a` | absorbed | sq_andi.t1 |
| `wc_andi_b` | absorbed | mq_nebula_3.t3 |
| `wc_twinkle_a` | retired | catch 3 lanternfish; replaced by leading Twinkle's flock home (Hold Fast) |
| `wc_twinkle_b` | absorbed | sq_twinkle.t1 |
| `wc_rigel_a` | absorbed | mq_nebula_2.t3 |
| `wc_rigel_b` | absorbed | sq_rigel.t1 |
| `host_flathead` | absorbed | mq_flathead_4.t1 |
| `host_crater` | absorbed | sq_fog_names.t1 |
| `host_nebula` | absorbed | mq_nebula_1.t2 |
| `story_c0_s1` | absorbed | mq_prologue.t1 |
| `story_c0_s2` | absorbed | mq_prologue.t2, mq_prologue.t3 |
| `story_c0_s3` | absorbed | mq_prologue.t4 |
| `story_c1_s1` | absorbed | mq_prologue.t5 |
| `story_c1_s2` | absorbed | mq_briar_5.t1, mq_briar_5.t2 |
| `story_c1_s3` | absorbed | mq_briar_5.t3 |
| `story_c2_s1` | absorbed | mq_cedar_1.t1 |
| `story_c2_s2` | absorbed | mq_cedar_5.t1 |
| `story_c2_s3` | absorbed | mq_cedar_5.t4 |
| `story_c3_s1` | absorbed | mq_flathead_1.t1 |
| `story_c3_s2` | absorbed | mq_flathead_5.t1, mq_flathead_5.t2 |
| `story_c3_s3` | absorbed | mq_flathead_5.t3 |
| `story_c4_s1` | absorbed | mq_crater_1.t1 |
| `story_c4_s2` | absorbed | mq_crater_5.t1 |
| `story_c4_s3` | absorbed | mq_crater_5.t2 |
| `story_c5_s1` | absorbed | mq_nebula_1.t1 |
| `story_c5_s2` | absorbed | mq_nebula_5.t3 |
| `story_c5_s3` | absorbed | mq_homecoming.t6 |
| `q01_tea_leaves_deep_holes` | kept | unchanged side quest (V3 contract) |
| `q02_lonely_star_current` | kept | unchanged side quest (V3 contract) |
| `q03_unstrung_line` | kept | unchanged side quest (V3 contract) |
| `q04_great_contour_chart` | kept | unchanged side quest (V3 contract) |
| `q05_moonlight_trotlines` | kept | unchanged side quest (V3 contract) |
| `q06_unrepeatable_sunrise` | kept | unchanged side quest (V3 contract) |
| `q07_art_of_the_nap` | kept | unchanged side quest (V3 contract) |
| `q08_channel_run` | kept | unchanged side quest (V3 contract) |
| `q09_quiet_channel` | kept | unchanged side quest (V3 contract) |
| `q10_ballad_lonely_star` | kept | unchanged side quest (V3 contract) |
| `q11_deep_water_drift` | kept | unchanged side quest (V3 contract) |
| `q12_first_voyage` | kept | unchanged side quest (V3 contract) |

Totals: 80 absorbed · 19 retired · 12 kept.

