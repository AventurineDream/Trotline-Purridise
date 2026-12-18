"""Quest map source for the Trotline Purridise expansion proposal.

Emits docs/v1/expansion/quest-map.json and A-QUEST-MAP.md.
Each task: obj (journal string), mech (objective + mechanic id), kind (primary type),
mods (modifiers), npc (whose favour it is), legacy (absorbed legacy quest ids).
"""
import json, collections, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent      # docs/v1/expansion/tools
OUT = HERE.parent                                   # docs/v1/expansion
ROOT = HERE.parents[3]                              # repository root

# Primary task types (tally rows). Order = display order.
KINDS = {
    "SCOUT": "Scout (Bot looks and reports)",
    "LINE": "Trotline craft (set / soak / check with conditions)",
    "CATCH-S": "Catch a specific species",
    "CATCH-C": "Catch under a condition (place, time, bait, shade)",
    "RELEASE": "Release on purpose",
    "DELIVER": "Fetch, carry or show (item, dish or live fish)",
    "TRADE": "Trade",
    "RETRIEVE": "Retrieve (Bot fishes a lost thing out)",
    "BUILD": "Build, repair or place",
    "FOLLOW": "Follow a moving neighbour",
    "ESCORT": "Lead / escort a neighbour",
    "RACE": "Race or pace (race, slow sail, throttle cap)",
    "TRAVEL": "Travel / explore (distance, places, routes)",
    "OBSERVE": "Observe / wait (anchored watch, weather wait, witness)",
    "SKETCH": "Record (Field Sketch of a sight or sound)",
    "PUZZLE": "Puzzle (riddle spot, deduction)",
    "COOK": "Cook (dish or recipe bait)",
    "TOOL": "Use a Bot tool",
    "NAP": "Nap / settle",
    "TALK": "Talk (someone other than the giver; story days; ask around)",
    "EVENT": "Gathering (cookout, concert, the reading)",
}
MODS = {
    "N": "night-only", "D": "dawn/dusk window", "W": "weather-gated",
    "B": "Bot-ability-gated", "X": "cross-lake", "L": "Lake Day bonus line",
}

def T(obj, mech, kind, mods="", npc=None, legacy=()):
    assert kind in KINDS, kind
    for m in mods:
        assert m in MODS, m
    return dict(obj=obj, mech=mech, kind=kind, mods=mods, npc=npc, legacy=list(legacy))

def Q(qid, cls, lake, giver, title, tasks, requires="", reward="", unlocks="", legacy=(), turn_in=None, note=""):
    return dict(id=qid, cls=cls, lake=lake, giver=giver, title=title, tasks=tasks,
                requires=requires, reward=reward, unlocks=unlocks, legacy=list(legacy),
                turn_in=turn_in or giver, note=note)

MAIN = [
# ---------------------------------------------------------------- prologue
Q("mq_prologue", "main", "briar", "grandmother_whiskers", "The Old Fish Book", [
    T("Set a trotline (F) anywhere near the landing.", "a line_set (area briar:landing_edge)", "LINE", legacy=["story_c0_s1"]),
    T("Send Bot to scout (B).", "a scout_report (lake briar)", "SCOUT", legacy=["story_c0_s2"]),
    T("Check your line and bring up your first fish.", "a catch_species (any, briar)", "CATCH-C", legacy=["story_c0_s2"]),
    T("Show your first fish to Grandmother Whiskers at the landing.", "B1 show_fish", "DELIVER", npc="grandmother_whiskers", legacy=["story_c0_s3"]),
    T("Find Pip & Pebble on North flats.", "a talk_to pip_pebble", "TALK", npc="pip_pebble", legacy=["story_c1_s1"]),
], reward="The Fishypedia and its short pencil (existing)", unlocks="mq_briar_1"),
# ---------------------------------------------------------------- briar
Q("mq_briar_1", "main", "briar", "pip_pebble", "A Map With a Hole", [
    T("Help Bot fish Pebble's crayon tin out of North flats.", "B3 retrieve (waypoint briar:crayon_tin)", "RETRIEVE", npc="pip_pebble"),
    T("Set a trotline on North flats so its floats mark the reed edge on Pip's map.", "a line_set (zone briar:flats)", "LINE", npc="pip_pebble"),
    T("Sketch the reed wall from North flats for the map.", "C1 sketch (landmark reed_wall)", "SKETCH", npc="pip_pebble"),
    T("Ask 3 Little Briar neighbors what they know about the reeds.", "B10 ask_around (any 3 of moss, willow, silas, gus, marigold, biscuit)", "TALK"),
], requires="mq_prologue", reward="cash · Pip's map chart layer (neighbors' spots)", unlocks="mq_briar_2, mq_briar_3, mq_briar_4"),
Q("mq_briar_2", "main", "briar", "old_gus", "The Heron Road", [
    T("Have Bot scout South rocks.", "a scout_report (zone briar:rocks)", "SCOUT", npc="old_gus", legacy=["wc_old_gus_a"]),
    T("Watch the herons at dawn: stay anchored at South rocks for 20 game minutes (05:00–07:00).", "B5 observe (anchor_idle + windows)", "OBSERVE", "D", npc="old_gus"),
    T("Pick up Silas's 3 birdhouses at Creek inlet.", "B2 fetch (talk_to silas grants 3 birdhouse)", "DELIVER", npc="silas"),
    T("Put a birdhouse on each of the 3 marked snags along the heron road.", "B4 place (waypoints briar:snag_1..3)", "BUILD", npc="silas", legacy=["wc_silas_b"]),
    T("Sketch a heron for Willow.", "C1 sketch (wildlife heron, briar)", "SKETCH", npc="willow"),
], requires="mq_briar_1", reward="cash · Heron road chart layer · birdhouses stay on the snags"),
Q("mq_briar_3", "main", "briar", "elder_moss", "The Still Listener", [
    T("Take a catnap in Cypress shore while Elder Moss keeps watch.", "a catnap (zone briar:cypress)", "NAP", npc="elder_moss", legacy=["wc_elder_moss_b"]),
    T("Follow Marigold as she swims the reed edge.", "C2 follow (path briar:marigold_swim)", "FOLLOW", npc="marigold", legacy=["wc_marigold_a"]),
    T("Collect Biscuit's sack of crumbs from her barge on North flats.", "B2 fetch (talk_to biscuit grants crumb_sack)", "DELIVER", npc="biscuit"),
    T("Scatter the crumbs at the cool spot Marigold found, then stay anchored there 20 game minutes and watch.", "B4 place (crumb_sack at briar:reed_seep) then B5 observe", "OBSERVE", npc="elder_moss"),
], requires="mq_briar_1", reward="cash"),
Q("mq_briar_4", "main", "briar", "master_cinder", "Lantern Light", [
    T("After 20:00, lead Master Cinder's skiff from Deep hole to the landing edge.", "C2 lead (path briar:cinder_home, windows 20:00–04:00)", "ESCORT", "N", npc="master_cinder"),
    T("Ask Grandmother Whiskers what Master Cinder saw as a kitten.", "a talk_to grandmother_whiskers", "TALK", npc="grandmother_whiskers"),
    T("Watch the fireflies over the reed edge: stay anchored on North flats for 20 game minutes (20:00–02:00).", "B5 observe (windows; Firefly Night line)", "OBSERVE", "NL", npc="master_cinder"),
    T("Sketch the firefly lane.", "C1 sketch (wildlife firefly, briar, night)", "SKETCH", "N", npc="master_cinder"),
], requires="mq_briar_1", reward="cash"),
Q("mq_briar_5", "main", "briar", "pip_pebble", "The Reed Passage", [
    T("Send Bot to scout 3 marked points along the reed edge (any order).", "a scout_report (waypoints briar:reed_edge_1..3)", "SCOUT", legacy=["story_c1_s2"]),
    T("Set the Reed Anchor in the Reed Passage.", "a tool_use reed_anchor (zone briar:reeds)", "TOOL", "B", legacy=["story_c1_s2"]),
    T("Catch any fish in the Reed Passage.", "a catch_species (any, zone briar:reeds)", "CATCH-C", legacy=["story_c1_s3"]),
    T("Row the whole Reed Passage, end to end.", "a visit_sequence (waypoints briar:reed_passage_south, briar:reed_passage_north)", "TRAVEL"),
], requires="mq_briar_2, mq_briar_3 and mq_briar_4", turn_in="grandmother_whiskers",
   reward="Frog Bot shell · wool collar · Reed Passage chart layer · Book page Little Briar", unlocks="chapter 1 complete → mq_cedar_1"),
# ---------------------------------------------------------------- cedar
Q("mq_cedar_1", "main", "cedar", "doc_barnaby", "Wrong Directions", [
    T("Follow Doc's old directions: pass his 3 landmarks in order.", "a visit_sequence (waypoints cedar:doc_route_1..3)", "TRAVEL", legacy=["story_c2_s1"]),
    T("Have Bot scout the spot where the blue jug used to sit.", "a scout_report (waypoint cedar:doc_route_3)", "SCOUT"),
    T("Ask Patch to look in his box of lost things on Clear Creek coves.", "B2 fetch (talk_to patch grants blue_cork)", "DELIVER", npc="patch"),
    T("Set a line where the jug used to sit and check it after 30 active minutes.", "a line_check (area cedar:old_jug_spot)", "LINE"),
], requires="chapter 1", reward="cash", unlocks="mq_cedar_2, mq_cedar_3, mq_cedar_4"),
Q("mq_cedar_2", "main", "cedar", "captain_maeve", "Slow Turns", [
    T("Pass Captain Maeve's 4 practice buoys in order at half throttle or slower.", "a visit_sequence + B9 max_speed (practice_buoy_1..4)", "RACE", npc="captain_maeve", legacy=["wc_captain_maeve_b"]),
    T("Help Bot unhook the practice buoy that drifted off its mark.", "B3 retrieve (waypoint cedar:practice_buoy_stray)", "RETRIEVE", npc="captain_maeve"),
    T("Take the buoy to Sparky at Creek channels for a new shackle.", "B2 deliver → sparky (returns mended_buoy)", "BUILD", npc="sparky"),
    T("Set the mended buoy back on its mark in Clear Creek coves.", "B4 place (waypoint cedar:practice_buoy_4)", "BUILD", npc="captain_maeve"),
    T("Follow Kit on her ranger loop: flats, coves and landing.", "C2 follow (path cedar:kit_loop)", "FOLLOW", npc="kit", legacy=["wc_kit_a"]),
], requires="mq_cedar_1 and q08_channel_run", reward="cash"),
Q("mq_cedar_3", "main", "cedar", "belle_pecan", "Under the Pecans", [
    T("Catch a fish in Flooded shoreline in the afternoon shade (13:00–17:00).", "a catch_species (any, zone cedar:cypress, window)", "CATCH-C", npc="belle_pecan", legacy=["wc_belle_pecan_a"]),
    T("Keep it in the livewell and show it to Dr. Alder in Southern basin.", "B1 show_fish → dr_alder", "DELIVER", npc="dr_alder"),
    T("Let it go again under the pecans in Flooded shoreline.", "B1 release_fish (zone cedar:cypress)", "RELEASE", npc="belle_pecan"),
    T("At dusk (17:00–20:00), listen for the drum in Southern basin and sketch the sound.", "C1 sketch (sound drum_grunt, cedar:deep, window) — new sound asset", "SKETCH", "D", npc="dr_alder"),
    T("Solve Quill's verse to find where something blue was seen.", "C3 riddle spot (hidden waypoint cedar:quill_glint)", "PUZZLE", npc="quill"),
], requires="mq_cedar_1", reward="cash"),
Q("mq_cedar_4", "main", "cedar", "senora_luz", "Lamps on the Pool", [
    T("After 19:00, pass the 3 lamp buoys around the Marked Pool in order.", "a visit_sequence (lamp_buoy_1..3, windows 19:00–04:00)", "TRAVEL", "N", npc="senora_luz", legacy=["wc_senora_luz_a"]),
    T("Fetch lamp oil from Doc's marina.", "B2 fetch (talk_to doc_barnaby grants lamp_oil)", "DELIVER", npc="doc_barnaby"),
    T("After 19:00, refill the dark lamp buoy.", "B4 place (lamp_oil at cedar:lamp_buoy_2, windows)", "BUILD", "N", npc="senora_luz"),
    T("Hank's test: premium or heavy line · chicken liver · Creek channels · 60 active minutes, then check it.", "a line_check (min_tier prem, bait liver, zone cedar:inlet, 60)", "LINE", npc="hank_mudpaw", legacy=["wc_hank_mudpaw_a"]),
], requires="mq_cedar_1", reward="cash"),
Q("mq_cedar_5", "main", "cedar", "doc_barnaby", "The Drifted Marker", [
    T("Follow the 3 drift buoys in order to find the blue jug.", "a visit_sequence (cedar:drift_buoy_1..3)", "TRAVEL", legacy=["story_c2_s2"]),
    T("From the last drift buoy, help Bot bring the blue jug back off Dam riprap.", "B3 retrieve (waypoint cedar:blue_jug, from drift_buoy_3)", "RETRIEVE"),
    T("Set the blue jug at the new edge of the Marked Pool.", "B4 place (waypoint cedar:jug_mark)", "BUILD"),
    T("Set a premium or heavy line in the Marked Pool and let it soak 60 active minutes, then check it.", "a line_check (min_tier prem, area cedar:marked_pool, 60)", "LINE", legacy=["story_c2_s3"]),
], requires="mq_cedar_2, mq_cedar_3 and mq_cedar_4",
   reward="Rubber Duck shell · Wave Chime · Marked Pool sign · Flathead travel · Book page Cedar Creek", unlocks="chapter 2 complete → mq_flathead_1"),
# ---------------------------------------------------------------- flathead
Q("mq_flathead_1", "main", "flathead", "captain_huckleberry", "Warm Your Paws", [
    T("Try Huckleberry's old note: set a line at 35–45 ft in Glacial trench between 16:00 and 20:00, and check it after 30 active minutes.", "a line_check + B12 depth_ft band + set_window", "LINE", legacy=["story_c3_s1"]),
    T("Warm up: cook any dish at the outpost stove.", "a cook_dish (any)", "COOK"),
    T("Carry a warm huckleberry pie to Bramble on Gravel flats.", "B2 deliver (huckle_pie_slice → bramble)", "DELIVER", npc="bramble"),
    T("Sketch the wind in the larches for the outpost guestbook.", "C1 sketch (sound larch_wind)", "SKETCH"),
], requires="chapter 2", reward="cash", unlocks="mq_flathead_2, mq_flathead_3, mq_flathead_4"),
Q("mq_flathead_2", "main", "flathead", "dakota", "One Wind", [
    T("Follow Dakota's canoe across Big open water.", "C2 follow (path flathead:dakota_crossing)", "FOLLOW", npc="dakota", legacy=["wc_dakota_a"]),
    T("Ask Mitzi about wind and cold water.", "a talk_to mitzi (task reward: thermo_scanner)", "TALK", npc="mitzi"),
    T("Use the Thermocline Scanner on Flathead.", "a tool_use thermo_scanner (lake flathead)", "TOOL", "B", npc="mitzi", legacy=["wc_mitzi_a"]),
    T("After 20:00, set a line inside the cold layer in Glacial trench and check it.", "a line_check (zone flathead:deep, in_cold_band, set_window 20:00–04:00)", "LINE", "NB", npc="torvald", legacy=["wc_torvald_a"]),
], requires="mq_flathead_1", reward="cash · Thermocline Scanner (loan)"),
Q("mq_flathead_3", "main", "flathead", "freya", "Snow Light", [
    T("Wait anchored in Snowmelt inlet for 30 game minutes during snow mist.", "a wait_weather (snow_mist, zone flathead:inlet, 30)", "OBSERVE", "W", npc="freya", legacy=["wc_freya_a"]),
    T("Help Bot find Freya's lens cap in Snowmelt inlet.", "B3 retrieve (waypoint flathead:lens_cap)", "RETRIEVE", npc="freya"),
    T("Test Bramble's sleeping sack: take a catnap on Gravel flats.", "a catnap (zone flathead:flats)", "NAP", npc="bramble", legacy=["wc_bramble_a"]),
    T("Bring Ingrid a live trout from Flathead to carve from life.", "B1 show_fish (group trout, lake flathead) → ingrid", "DELIVER", npc="ingrid"),
], requires="mq_flathead_1", reward="cash"),
Q("mq_flathead_4", "main", "flathead", "bjorn", "Uncle's Stories", [
    T("Hear Captain Huckleberry's Whopper story on 3 different days.", "a talk_to captain_huckleberry (distinct_days 3)", "TALK", npc="bjorn", legacy=["wc_bjorn_a", "host_flathead"]),
    T("Ask Willa Larch for the old basket with a note woven in its lid.", "B2 fetch (talk_to willa_larch grants old_basket)", "DELIVER", npc="willa_larch"),
    T("Catch a bull trout and watch it go back. Bot notes how deep it was.", "a catch_species bull_trout (auto-release) + B7 depth report", "CATCH-S", npc="elk_ears_eli", legacy=["wc_elk_ears_eli_a"]),
    T("Count owls with Elk-Ears Eli: stay anchored on Gravel reefs 30 game minutes after 20:00.", "B5 observe (anchor_idle, windows 20:00–04:00)", "OBSERVE", "N", npc="elk_ears_eli", legacy=["wc_elk_ears_eli_b"]),
], requires="mq_flathead_1", reward="cash"),
Q("mq_flathead_5", "main", "flathead", "captain_huckleberry", "Two Readings", [
    T("Have Bot report in Glacial trench in the morning (06:00–10:00).", "a scout_report (zone flathead:deep, window 1)", "SCOUT", "DB", legacy=["story_c3_s2"]),
    T("Have Bot report in Glacial trench again in the afternoon (14:00–18:00).", "a scout_report (zone flathead:deep, window 2)", "SCOUT", "B", legacy=["story_c3_s2"]),
    T("Catch any cold-water fish from a line set inside the cold layer.", "a catch_species (tag cold, in_cold_band)", "CATCH-C", "B", legacy=["story_c3_s3"]),
    T("Cook Glacial Smoked Trout at the outpost stove.", "a cook_dish smoked_trout", "COOK"),
], requires="mq_flathead_2, mq_flathead_3 and mq_flathead_4 (on accept: a Thermocline Scanner if the Skipper has none)",
   reward="Clockwork Copper Sub shell · Thermocline Scanner (yours) · Crater travel · Book page Flathead Alpine", unlocks="chapter 3 complete → mq_crater_1"),
# ---------------------------------------------------------------- crater
Q("mq_crater_1", "main", "crater", "sora", "A Gap in the Chart", [
    T("Visit the 3 marked safe coves.", "a visit_zones (waypoints crater:safe_cove_1..3)", "TRAVEL", legacy=["story_c4_s1"]),
    T("Sketch the survey marker from Caldera Rim Dock.", "C1 sketch (landmark survey_marker, any weather)", "SKETCH"),
    T("Ask Ember what her lookout log says about the fog.", "a talk_to ember", "TALK", npc="ember"),
    T("Have Bot scout Cobalt deep so Sora can check her depths.", "a scout_report (zone crater:deep)", "SCOUT"),
], requires="chapter 3", reward="cash", unlocks="mq_crater_2, mq_crater_3, mq_crater_4"),
Q("mq_crater_2", "main", "crater", "nyx", "The Bathhouse", [
    T("Set a line with ember grubs in Thermal springs, let it soak 60 active minutes, then check it.", "a line_check (bait grub, zone crater:springs, 60)", "LINE", npc="nyx", legacy=["wc_nyx_a"]),
    T("Cook Cobalt Mineral Broth and bring a cup to Ashby on Pumice shelf.", "a cook_dish mineral_broth + B2 deliver (dish) → ashby", "COOK", npc="ashby", legacy=["wc_ashby_b"]),
    T("After 20:00, hang Fumi's 3 paper lanterns along the bathhouse walk.", "B4 place (waypoints crater:bath_lantern_1..3, windows)", "BUILD", "N", npc="fumi"),
    T("At dawn, stay anchored in Thermal springs for 20 game minutes and watch the water (05:00–07:00).", "B5 observe (windows)", "OBSERVE", "D", npc="nyx"),
], requires="mq_crater_1", reward="cash · the bathhouse lanterns stay lit"),
Q("mq_crater_3", "main", "crater", "ignis", "Glass Shore", [
    T("Have Bot scout Obsidian cliffs.", "a scout_report (zone crater:rocks)", "SCOUT", npc="ignis", legacy=["wc_ignis_a"]),
    T("Be Ignis's dive buddy: follow along the cinder isle shallows.", "C2 follow (path crater:ignis_shallows)", "FOLLOW", npc="ignis"),
    T("Help Bot catch the pumice stone floating off Pumice shelf, and trade it to Basalt Bea.", "B3 retrieve + B2 trade (pumice → glass_pebble)", "TRADE", npc="basalt_bea", legacy=["wc_basalt_bea_a"]),
    T("Catch a Lahontan cutthroat while Tamsin watches, and see it go back.", "a catch_species lahontan_cutthroat (auto-release)", "CATCH-S", npc="tamsin", legacy=["wc_tamsin_a"]),
], requires="mq_crater_1", reward="cash"),
Q("mq_crater_4", "main", "crater", "ember", "The Lookout", [
    T("Do Ember's lookout loop: travel 500 m in Caldera open.", "a travel_distance (zone crater:open, 500)", "TRAVEL", npc="ember", legacy=["wc_ember_a"]),
    T("Wait anchored in Caldera open for 30 game minutes while it's clear.", "a wait_weather (clear, zone crater:open, 30)", "OBSERVE", "W", npc="juno", legacy=["wc_juno_a"]),
    T("On a clear night (20:00–24:00), sketch the stars on the water in Caldera open for Juno.", "C1 sketch (sky_reflection, clear, windows 20:00–24:00)", "SKETCH", "NW", npc="juno"),
    T("Wait anchored in Drowned pines 30 game minutes in the after-midnight fog (00:00–04:00), then hear Mist's poem.", "a wait_weather (fog, zone crater:cypress, 30) then talk_to mist", "OBSERVE", "W", npc="mist", legacy=["wc_mist_a"]),
], requires="mq_crater_1", reward="cash · Mist's poem (Fire-Lizard gate)"),
Q("mq_crater_5", "main", "crater", "sora", "The Fog Marker", [
    T("Wait in one of the 3 marked coves until the fog clears. Anchored time adds up; drifting does not reset it.", "a wait_weather (fog→clear, areas crater:safe_cove_1..3, 20)", "OBSERVE", "W", legacy=["story_c4_s2"]),
    T("Have Bot scout the survey marker.", "a scout_report (waypoint crater:survey_marker)", "SCOUT", legacy=["story_c4_s3"]),
    T("On a clear night (20:00–24:00), stay anchored by the survey marker for 20 game minutes and watch it.", "B5 observe (windows 20:00–24:00 + weather clear; beat marker_glint)", "OBSERVE", "NW"),
    T("Sketch the survey marker again, now that you can see it.", "C1 sketch (landmark survey_marker, clear)", "SKETCH", "W"),
], requires="mq_crater_2, mq_crater_3 and mq_crater_4",
   reward="Star reading · Nebula travel · Book page Crater Caldera", unlocks="chapter 4 complete → mq_nebula_1"),
# ---------------------------------------------------------------- nebula
Q("mq_nebula_1", "main", "nebula", "astra_9", "Salutations!", [
    T("Lead Professor Astra-9 home from Stardust shoals to Cosmic Drift Station.", "C2 lead (path nebula:astra_home)", "ESCORT", legacy=["story_c5_s1"]),
    T("Show Professor Astra-9 a fish from the Lagoon, and tell her its size in feet.", "B1 show_fish (lake nebula) → astra_9", "DELIVER", legacy=["host_nebula"]),
    T("Stay anchored near the calm reflection in Nebula open for 20 game minutes.", "B5 observe (area nebula:calm_reflection)", "OBSERVE"),
    T("Have Bot count the survey buoys around the calm reflection.", "a scout_report (area nebula:calm_reflection)", "SCOUT"),
], requires="chapter 4", reward="cash", unlocks="mq_nebula_2, mq_nebula_3, mq_nebula_4"),
Q("mq_nebula_2", "main", "nebula", "rigel", "Slow Is a Speed", [
    T("Race Comet up the comet stream.", "C2 race (path nebula:comet_stream; no fail)", "RACE", npc="comet", legacy=["wc_comet_a"]),
    T("Take a catnap by the comet stream.", "a catnap (zone nebula:inlet)", "NAP", npc="comet", legacy=["wc_comet_b"]),
    T("Sail 300 m in Astral current with Rigel, at half throttle or slower.", "a travel_distance + B9 max_speed", "RACE", npc="rigel", legacy=["wc_rigel_a"]),
    T("Solve Vega's riddle: find where three bright stars touch the water.", "C3 riddle spot (hidden waypoint nebula:three_stars)", "PUZZLE", npc="vega"),
], requires="mq_nebula_1", reward="cash"),
Q("mq_nebula_3", "main", "nebula", "lyra", "The Light-Reed String", [
    T("Catch any fish in Light-reeds.", "a catch_species (any, zone nebula:reeds)", "CATCH-C", npc="lyra", legacy=["wc_lyra_a"]),
    T("Help Bot cut one humming light-reed for Lyra's harp.", "B3 retrieve (waypoint nebula:hum_reed)", "RETRIEVE", npc="lyra"),
    T("Wearing the Frog shell, set the Reed Anchor in Light-reeds for Andi.", "a tool_use reed_anchor (+ shell frog)", "TOOL", "B", npc="andi", legacy=["wc_andi_b"]),
    T("Stay anchored in Astral current for 30 game minutes while Nebula-Paws practices.", "a anchor_idle (zone nebula:current, 30)", "OBSERVE", npc="nebula_paws", legacy=["wc_nebula_paws_a"]),
    T("Come to Lyra's concert at Cosmic Drift Station (19:00–21:00).", "B13 gathering (nebula:landing, window, hail lyra)", "EVENT", "D", npc="lyra"),
], requires="mq_nebula_1", reward="cash"),
Q("mq_nebula_4", "main", "nebula", "orion_cat", "Hold Fast", [
    T("Set a line in Astral current, let it soak 60 active minutes, then check how far it drifted.", "a line_check (zone nebula:current, 60)", "LINE", npc="orion_cat", legacy=["wc_orion_cat_a"]),
    T("Cook Moon-Milk Pudding and bring Selene the spoon.", "a cook_dish moon_pudding (grants spoon) + B2 deliver", "COOK", npc="selene", legacy=["wc_selene_a"]),
    T("Tie Selene's moon-garden raft fast with Orion-Cat's old knot.", "B4 place (mooring at nebula:garden_mooring)", "BUILD", npc="selene"),
    T("After 20:00, lead Twinkle's skiff and her lanternfish home to Void well.", "C2 lead (path nebula:twinkle_home, windows)", "ESCORT", "N", npc="twinkle"),
], requires="mq_nebula_1", reward="cash"),
Q("mq_nebula_5", "main", "nebula", "astra_9", "Settle In", [
    T("Take up your trotlines on the Lagoon, so nothing tugs at the water.", "B12 lines_out = 0 (lake nebula)", "LINE"),
    T("Help Bot collect the 3 rings of survey buoys from the calm reflection.", "B3 retrieve (waypoints nebula:survey_ring_1..3)", "RETRIEVE"),
    T("Anchor near the calm reflection in Nebula open and choose \"Settle in\".", "a settle (zone nebula:open, cues 3)", "NAP", legacy=["story_c5_s2"]),
    T("Draw the Star-Whale in the book.", "C1 sketch (star_whale; the existing Draw it prompt)", "SKETCH"),
], requires="mq_nebula_2, mq_nebula_3 and mq_nebula_4", turn_in="(completes in the Star-Whale scene)",
   reward="Astral Starlight shell · Zero-G Winch · Book page Starlight Nebula", unlocks="chapter 5 complete → mq_homecoming"),
# ---------------------------------------------------------------- homecoming
Q("mq_homecoming", "main", "briar", "grandmother_whiskers", "The First New Page", [
    T("Sail home to Briar Landing.", "a visit_zones (briar:landing)", "TRAVEL", "X"),
    T("Fetch Grandmother's good thread from Biscuit's barge.", "B2 fetch (talk_to biscuit grants good_thread)", "DELIVER", npc="biscuit"),
    T("Ask Postmaster Pounce to bring the radio. Pounce waits at Briar Landing today.", "a talk_to pounce (pinned at briar:landing)", "TALK", npc="pounce"),
    T("Hang 3 lanterns along the Briar Landing dock.", "B4 place (waypoints briar:dock_lantern_1..3)", "BUILD"),
    T("Cook a dish to share at the reading.", "a cook_dish (any)", "COOK"),
    T("Come to Briar Landing at dusk (18:00–22:00) to read the five notes.", "B13 gathering (briar:landing, window) → end_01..03", "EVENT", "D", legacy=["story_c5_s3"]),
], requires="chapter 5", reward="The Book of Five Waters (retitled) · credits", unlocks="post-game"),
]

SIDE = [
# ---------------------------------------------------------------- V3, unchanged
Q("q01_tea_leaves_deep_holes", "v3", "briar", "grandmother_whiskers", "Tea Leaves & Deep Holes", [
    T("Existing: set a standard 12-hook worm line in Lily cove and send Bot to scout it.", "a line_scout (V3 contract)", "LINE")], note="unchanged"),
Q("q02_lonely_star_current", "v3", "cedar", "doc_barnaby", "The Lonely Star Current", [
    T("Existing: standard 12-hook minnow line on Dam riprap, 60 active minutes, then check it.", "a line_check (V3 contract)", "LINE")], note="unchanged"),
Q("q03_unstrung_line", "v3", "briar", "elder_moss", "The Unstrung Line", [
    T("Existing: stay anchored in Cypress shore for 2 game hours.", "a anchor_idle (V3 contract)", "OBSERVE", npc="elder_moss")], note="unchanged · ripple_01"),
Q("q04_great_contour_chart", "v3", "briar", "pip_pebble", "The Great Contour Chart", [
    T("Existing: Bot scouts North flats.", "a scout_report (V3 contract)", "SCOUT", npc="pip_pebble")], note="unchanged · ripple_02"),
Q("q05_moonlight_trotlines", "v3", "briar", "master_cinder", "Moonlight Trotlines", [
    T("Existing: standard 12-hook shad line in Deep hole, set 20:00–04:00, 60 active minutes, then check it.", "a line_check (V3 contract)", "LINE", "N", npc="master_cinder")], note="unchanged · ripple_03"),
Q("q06_unrepeatable_sunrise", "v3", "briar", "willow", "The Unrepeatable Sunrise", [
    T("Existing: a golden shiner from Lily cove on worms, 05:00–08:00, into the livewell.", "a fish_livewell (V3 contract)", "CATCH-S", "D", npc="willow")], note="unchanged · ripple_04"),
Q("q07_art_of_the_nap", "v3", "briar", "silas", "The Art of the Nap", [
    T("Existing: stay anchored in Creek inlet for 2 game hours.", "a anchor_idle (V3 contract)", "OBSERVE", npc="silas")], note="unchanged · ripple_05"),
Q("q08_channel_run", "v3", "cedar", "captain_maeve", "The Channel Run", [
    T("Existing: travel 300 m in Cedar open water.", "a travel_distance (V3 contract)", "TRAVEL", npc="captain_maeve")], note="unchanged · ripple_06"),
Q("q09_quiet_channel", "v3", "cedar", "sparky", "The Quiet Channel", [
    T("Existing: standard 12-hook liver line in Creek channels, 60 active minutes, then check it.", "a line_check (V3 contract)", "LINE", npc="sparky")], note="unchanged · ripple_07"),
Q("q10_ballad_lonely_star", "v3", "cedar", "quill", "Ballad of the Lonely Star", [
    T("Existing: visit Dam riprap, Clear Creek coves and Cedar open water.", "a visit_zones (V3 contract)", "TRAVEL", npc="quill")], note="unchanged · ripple_08"),
Q("q11_deep_water_drift", "v3", "cedar", "dr_alder", "The Deep-Water Drift", [
    T("Existing: premium 18-hook shad line in Southern basin; Bot scouts it, then check it.", "a line_scout_check (V3 contract)", "LINE", npc="dr_alder")], note="unchanged · ripple_09"),
Q("q12_first_voyage", "v3", "cedar", "patch", "The First Voyage", [
    T("Existing: landing → Clear Creek coves → landing, in order.", "a visit_sequence (V3 contract)", "TRAVEL", npc="patch")], note="unchanged · ripple_10"),
# ---------------------------------------------------------------- legends
Q("sq_old_lantern", "legend", "briar", "master_cinder", "Old Lantern", [
    T("Ask Grandmother Whiskers about the gold fish under the landing.", "a talk_to grandmother_whiskers (task reward: recipe lantern_liver)", "TALK", npc="grandmother_whiskers"),
    T("Cook Lantern Liver (chicken liver + dough balls + Briar herbs).", "B8 cook_bait lantern_liver", "COOK"),
    T("Record Old Lantern: 20:00–24:00, a line 50–150 m from the slip, Lantern Liver, Spotlight owned.", "a catch_species old_lantern", "CATCH-S", "N", npc="master_cinder", legacy=["wc_master_cinder_b"]),
], requires="mq_briar_4 and q05_moonlight_trotlines", reward="cash · ks_master_cinder (Moon lantern)"),
Q("sq_lily_queen", "legend", "briar", "willow", "The Lily Queen", [
    T("Wait with Willow in Lily cove for 30 game minutes while it's misty.", "a wait_weather (mist, zone briar:lilies, 30) (task reward: recipe queens_breakfast)", "OBSERVE", "W", npc="willow", legacy=["wc_willow_b"]),
    T("Cook Queen's Breakfast (live minnows + crawfish + Briar herbs).", "B8 cook_bait queens_breakfast", "COOK"),
    T("Record the Lily Queen: Lily cove or Reed Passage, 05:00–08:00, mist or drizzle, Queen's Breakfast.", "a catch_species lily_queen", "CATCH-S", "DW", npc="willow"),
], requires="chapter 1 and q06_unrepeatable_sunrise", reward="cash · ks_willow (Misty watercolor)"),
Q("sq_spillway_monster", "legend", "cedar", "senora_luz", "Lullaby", [
    T("Record the Spillway Monster: heavy line, cut shad, the Marked Pool, 20:00–04:00.", "a catch_species spillway_monster", "CATCH-S", "N", npc="senora_luz", legacy=["wc_senora_luz_b"]),
    T("Stay anchored by the Marked Pool for 10 game minutes while Señora Luz sings.", "B5 observe (area cedar:marked_pool, windows)", "OBSERVE", "N", npc="senora_luz"),
], requires="mq_cedar_4", reward="cash · ks_senora_luz (Lamp glass)", note="the legendary itself can be met from day one; the quest opens after Luz's arc (D13)"),
Q("sq_leviathan", "legend", "cedar", "hank_mudpaw", "Believe Me", [
    T("Cook Pecan-Smoked Shad (cut shad + chicken liver + pecan smoke chips).", "B8 cook_bait pecan_smoked_shad", "COOK"),
    T("Record the Channel Leviathan: Creek channels, 22:00–02:00, within 6 game hours after rain, Pecan-Smoked Shad.", "a catch_species channel_leviathan", "CATCH-S", "NW", npc="hank_mudpaw", legacy=["wc_hank_mudpaw_b"]),
], requires="mq_cedar_4 · chapter 2", reward="cash · ks_hank_mudpaw (Lineman's lantern)"),
Q("sq_guardian", "legend", "cedar", "quill", "The Last Verse", [
    T("Witness the Whiskered Guardian in Southern basin at dusk (18:00–20:00).", "a catch_species whiskered_guardian (witnessed)", "OBSERVE", "D", npc="quill", legacy=["wc_quill_b"]),
    T("Sketch the Guardian's whiskers on the water for Quill.", "C1 sketch (whiskered_guardian; prompt inside the witness scene)", "SKETCH", "D", npc="quill"),
], requires="any 8 of ripple_01..10 (existing), mq_cedar_3 and q10_ballad_lonely_star", reward="cash · ks_quill (Ballad sheet)"),
Q("sq_glacial_phantom", "legend", "flathead", "freya", "One Picture", [
    T("At dawn (05:00–09:00), find the cold band in Snowmelt inlet with the Thermocline Scanner.", "a tool_use thermo_scanner + B5 windows", "TOOL", "DB", npc="freya"),
    T("Cook Phantom Roe (trout roe + live minnows + huckleberries).", "B8 cook_bait phantom_roe", "COOK"),
    T("Record the Glacial Phantom: Snowmelt inlet, 05:00–09:00, snow mist, Phantom Roe, a line in the cold band. It is always released.", "a catch_species glacial_phantom", "CATCH-S", "DWB", npc="freya", legacy=["wc_freya_b"]),
], requires="mq_flathead_3 · chapter 3", reward="cash · ks_freya (Freya's photo of you)"),
Q("sq_old_silverhead", "legend", "flathead", "torvald", "Before I Really Retire", [
    T("Cook Huckleberry Minnow Mash (live minnows + dough balls + huckleberries).", "B8 cook_bait huckleberry_mash", "COOK"),
    T("Record Old Silverhead: Glacial trench, 03:00–07:00, clear sky, Huckleberry Minnow Mash, a line in the cold band.", "a catch_species old_silverhead", "CATCH-S", "NWB", npc="torvald", legacy=["wc_torvald_b"]),
], requires="mq_flathead_2", reward="cash · ks_torvald (Brass depth weight)"),
Q("sq_whopper", "legend", "flathead", "bjorn", "Prove Him Right", [
    T("Record Huckleberry's Whopper: Gravel reefs, 22:00–02:00, snow mist, trout roe.", "a catch_species huckleberrys_whopper", "CATCH-S", "NW", npc="bjorn", legacy=["wc_bjorn_b"]),
    T("Tell Captain Huckleberry, with Bjorn there to hear it.", "a talk_to captain_huckleberry (bjorn pinned at the outpost)", "TALK", npc="bjorn"),
], requires="mq_flathead_4", reward="cash · ks_bjorn (Tall-tale tin cup)"),
Q("sq_obsidian_gar", "legend", "crater", "ignis", "Black Glass", [
    T("Cook Mineral Shad (cut shad + ember grubs + mineral salt).", "B8 cook_bait mineral_shad", "COOK"),
    T("Record the Obsidian Gar: Obsidian cliffs, 16:00–20:00, clear sky, Mineral Shad.", "a catch_species obsidian_gar", "CATCH-S", "W", npc="ignis", legacy=["wc_ignis_b"]),
], requires="mq_crater_3 · chapter 4", reward="cash · ks_ignis (Obsidian bead)"),
Q("sq_fire_lizard", "legend", "crater", "nyx", "The Old Bather", [
    T("Cook Ember Grub Dumplings (ember grubs + dough balls + mineral salt).", "B8 cook_bait ember_dumpling", "COOK"),
    T("Record the Caldera Fire-Lizard: Thermal springs, 00:00–04:00, fog, Ember Grub Dumpling.", "a catch_species caldera_fire_lizard", "CATCH-S", "NW", npc="nyx", legacy=["wc_nyx_b"]),
], requires="mq_crater_2 and mq_crater_4 (Mist's poem)", reward="cash · ks_nyx (Bathhouse token)"),
Q("sq_nebula_weaver", "legend", "nebula", "nebula_paws", "The Dance", [
    T("Hold a line steady in Astral current with the Zero-G Winch.", "a tool_use zero_g_winch", "TOOL", "B", npc="orion_cat", legacy=["wc_orion_cat_b"]),
    T("Cook Moon-Milk Stardust (star-dust + trout roe + moon-milk).", "B8 cook_bait moonmilk_stardust", "COOK"),
    T("Record the Nebula Weaver: Astral current, 20:00–24:00, aurora, Moon-Milk Stardust, Winch on.", "a catch_species nebula_weaver", "CATCH-S", "NWB", npc="nebula_paws", legacy=["wc_nebula_paws_b"]),
], requires="chapter 5", reward="cash · ks_nebula_paws (Glass chime)"),
# ---------------------------------------------------------------- neighbours
Q("sq_biscuit", "side", "briar", "biscuit", "Taste Test", [
    T("Catch any fish on Biscuit's dough balls (a dozen are provided).", "a catch_species (any, bait dough) · on_accept dough ×12", "CATCH-C", npc="biscuit", legacy=["wc_biscuit_a"]),
    T("Bring a cooked dish to the Sunday cookout at Briar Landing (17:00–20:00).", "a attend_event cookout + B13 bring dish", "EVENT", npc="biscuit", legacy=["wc_biscuit_b"]),
], requires="mq_homecoming", reward="cash · ks_biscuit (Bread-loaf buoy)", note="after the ending (D13)"),
Q("sq_marigold", "side", "briar", "marigold", "Rainy-Day Ears", [
    T("Stay anchored anywhere on Little Briar 30 game minutes while it rains, so Marigold can shelter.", "a wait_weather (drizzle, lake briar, 30)", "OBSERVE", "W", npc="marigold", legacy=["wc_marigold_b"]),
    T("Fetch a dry towel from Grandmother Whiskers for Marigold.", "B2 fetch (talk_to grandmother_whiskers grants towel)", "DELIVER", npc="marigold"),
], requires="mq_briar_3", reward="cash · ks_marigold (Swim cap)"),
Q("sq_old_gus", "side", "briar", "old_gus", "A Loon for Gus", [
    T("Record a loon calling on Flathead Alpine at dawn or dusk.", "C1 sketch (sound loon, lake flathead, windows)", "SKETCH", "DX", npc="old_gus", legacy=["wc_old_gus_b"]),
], requires="mq_briar_2 · Flathead travel", reward="cash · ks_old_gus (Ferry bell)"),
Q("sq_kit", "side", "cedar", "kit", "Badge Day", [
    T("Standard or better line · nightcrawlers · Upper lake flats · 60 active minutes, then check it while Kit watches.", "a line_check (min_tier std, bait worm, zone cedar:flats, 60)", "LINE", npc="kit", legacy=["wc_kit_b"]),
    T("Lead Kit's paddleboat back to Caney Creek landing after it tips (again).", "C2 lead (path cedar:kit_home)", "ESCORT", npc="kit"),
], requires="mq_cedar_2", reward="cash · ks_kit (Ranger badge)"),
Q("sq_patch", "side", "cedar", "patch", "Treasure Tour", [
    T("Solve Patch's 3 treasure riddles around Cedar Creek.", "C3 riddle spots (3 hidden waypoints)", "PUZZLE", npc="patch", legacy=["wc_patch_b"]),
    T("Help Bot fish the treasure up from the last riddle spot.", "B3 retrieve (waypoint cedar:patch_treasure)", "RETRIEVE", npc="patch"),
], requires="mq_cedar_1 and q12_first_voyage", reward="cash · ks_patch (Lucky spoon)"),
Q("sq_mitzi", "side", "flathead", "mitzi", "Two Lakes, One Layer", [
    T("Use the Thermocline Scanner on Crater Caldera.", "a tool_use thermo_scanner (lake crater)", "TOOL", "BX", npc="mitzi", legacy=["wc_mitzi_b"]),
    T("Ask Sora whether the caldera's cold layer moves too.", "a talk_to sora", "TALK", "X", npc="mitzi"),
], requires="mq_flathead_2 · Crater travel", reward="cash · ks_mitzi (Rock hammer)"),
Q("sq_bramble", "side", "flathead", "bramble", "Cocoa Science", [
    T("Fetch a thermos of fog cocoa from Ashby on Crater Caldera.", "B2 fetch (talk_to ashby grants cocoa_thermos)", "DELIVER", "X", npc="bramble", legacy=["wc_bramble_b"]),
], requires="mq_flathead_3 · Crater travel", reward="cash · ks_bramble (Wool mitten)"),
Q("sq_fog_names", "side", "crater", "sora", "Fog Names", [
    T("Wait anchored in any Crater fog for 30 game minutes. It comes in after midnight.", "a wait_weather (fog, lake crater, 30)", "OBSERVE", "W", legacy=["host_crater"]),
    T("Sketch the fog for the margin of Sora's chart.", "C1 sketch (weather fog, lake crater)", "SKETCH", "W"),
], requires="mq_crater_1", reward="cash (repeatable: a new fog name each time, no further cash)"),
Q("sq_basalt_bea", "side", "crater", "basalt_bea", "A Stone From Every Lake", [
    T("Help Bot pick up a stone from the rocky shore on Little Briar, Cedar Creek and Flathead Alpine.", "B3 retrieve (waypoints briar:bea_stone, cedar:bea_stone, flathead:bea_stone)", "RETRIEVE", "X", npc="basalt_bea", legacy=["wc_basalt_bea_b"]),
], requires="mq_crater_3", reward="cash · ks_basalt_bea (Pocket stone)"),
Q("sq_fumi", "side", "crater", "fumi", "Your Lantern", [
    T("Show Fumi your favorite fish, so she knows your color.", "B1 show_fish (any; sets lantern colour)", "DELIVER", npc="fumi", legacy=["wc_fumi_b"]),
    T("After 20:00, hang your lantern in Moss gardens.", "B4 place (waypoint crater:your_lantern, windows)", "BUILD", "N", npc="fumi", legacy=["wc_fumi_a"]),
], requires="mq_crater_2", reward="cash · ks_fumi (Paper lantern)"),
Q("sq_andi", "side", "nebula", "andi", "Tell Me About Frogs", [
    T("Record the frogs singing on Little Briar.", "C1 sketch (sound frog, lake briar)", "SKETCH", "X", npc="andi", legacy=["wc_andi_a"]),
], requires="mq_nebula_3 and sq_pounce", reward="cash · ks_andi (Frog drawing)"),
Q("sq_twinkle", "side", "nebula", "twinkle", "The Edge-Sitter", [
    T("After dark, catch an event-horizon goby in Void well on star-dust.", "a catch_species event_horizon_goby (bait stardust)", "CATCH-S", "N", npc="twinkle", legacy=["wc_twinkle_b"]),
    T("Let it go again at the edge of Void well.", "B1 release_fish (zone nebula:deep)", "RELEASE", "N", npc="twinkle"),
], requires="mq_nebula_4", reward="cash · ks_twinkle (Shepherd's crook)"),
Q("sq_rigel", "side", "nebula", "rigel", "Burst", [
    T("Catch a supernova salmon from a line that has soaked at least 2 active hours.", "a catch_species supernova_salmon + B7 min_soak_minutes 120", "CATCH-S", npc="rigel", legacy=["wc_rigel_b"]),
], requires="mq_nebula_2", reward="cash · ks_rigel (Sail patch)"),
# ---------------------------------------------------------------- travelers
Q("sq_thistle", "side", "any", "thistle", "The Worst Joke on the Lake", [
    T("Ask 3 cats, on any lakes, for their worst joke. Then find Tinker Thistle on a Saturday.", "B10 ask_around (any 3 water-cats) · turn-in on Saturday", "TALK"),
], reward="a shell paint of your choice"),
Q("sq_pounce", "side", "any", "pounce", "Return to Sender", [
    T("Work out who the smudged letter is for: a frog stamp, a pecan smell, and very careful handwriting.", "C3 deduction (choose the addressee; Bot hint ladder; no wrong-answer cost)", "PUZZLE"),
    T("Deliver the letter to Andi at Cosmic Drift Station.", "B2 deliver → andi", "DELIVER", "X", npc="andi"),
], requires="Nebula travel", reward="cash · a Pounce stamp for the Book's inside cover"),
]

# ---------------------------------------------------------------- cash
LAKE_A = {"briar": 45, "cedar": 55, "flathead": 80, "crater": 110, "nebula": 140}
TODAY_CASH = {"briar": 679, "cedar": 967, "flathead": 1920, "crater": 2640, "nebula": 3360}  # quests.json, kinds a/b/host

def paying(q):
    return q["cls"] in ("main", "legend", "side") and "cash" in q["reward"] and q["lake"] in LAKE_A

def assign_cash():
    per_lake = collections.defaultdict(list)
    for q in MAIN + SIDE:
        if paying(q):
            per_lake[q["lake"]].append(q)
    out = {}
    for lake, qs in per_lake.items():
        n = sum(len(q["tasks"]) for q in qs)
        rate = TODAY_CASH[lake] / n
        for q in qs:
            q["cash"] = int(round(rate * len(q["tasks"]) / 5.0) * 5)
        out[lake] = (n, rate, sum(q["cash"] for q in qs))
    return out

CASH = assign_cash()

# ---------------------------------------------------------------- legacy ids
def legacy_ids():
    d = json.load(open(ROOT / "fishing/assets/content_v2/quests.json"))
    return [q["id"] for q in d["quests"]]

CUT_REASONS = {
    "wc_pip_pebble_b": "book census (identify 10); Pip & Pebble's friendship now runs through A Map With a Hole and The Reed Passage",
    "wc_dr_alder_b": "book census (identify 20); replaced by listening for the drum in Under the Pecans",
    "wc_ingrid_a": "book census (identify 8); replaced by Bring Ingrid a live trout (Snow Light)",
    "wc_ingrid_b": "catch a burbot; folded into Ingrid's carving task (Snow Light)",
    "wc_tamsin_b": "book census (identify 15); Tamsin's friendship runs through Glass Shore",
    "wc_vega_a": "visit 4 zones; replaced by Vega's star riddle (Slow Is a Speed)",
    "wc_vega_b": "book census (identify 10); cut",
    "wc_willa_larch_a": "catch 3 yellow perch; replaced by the old basket (Uncle's Stories)",
    "wc_willa_larch_b": "cookout; cookouts consolidated into Taste Test",
    "wc_belle_pecan_b": "cookout; cookouts consolidated into Taste Test; Belle's pie lines move to Belle's cookout greeting",
    "wc_lyra_b": "cookout; replaced by Lyra's concert (The Light-Reed String)",
    "wc_twinkle_a": "catch 3 lanternfish; replaced by leading Twinkle's flock home (Hold Fast)",
    "wc_dakota_b": "catch 4 trout species; cut",
    "wc_selene_b": "catch a sun and a moon fish; cut (Selene's friendship runs through Hold Fast)",
    "wc_sparky_b": "ring the chime on Cedar; Sparky's friendship runs through Slow Turns and q09",
    "wc_ashby_a": "wait in fog; fog waits consolidated (Fog Names, The Lookout, The Fog Marker)",
    "wc_ember_b": "talk after ch. 4; becomes Ember's after_ch4 greeting",
    "wc_juno_b": "talk after ch. 5; becomes Juno's befriend line, which waits for chapter 5",
    "wc_mist_b": "catch a fog mudminnow; cut (Mist's friendship runs through The Lookout)",
    "wc_bramble_a": None, "story_c4_s1": None,
}

def legacy_map():
    found = collections.defaultdict(list)
    for q in MAIN + SIDE:
        for i, t in enumerate(q["tasks"], 1):
            for lid in t["legacy"]:
                found[lid].append(f"{q['id']}.t{i}")
    rows = []
    for lid in legacy_ids():
        if lid in found:
            rows.append((lid, "absorbed", ", ".join(found[lid])))
        else:
            reason = CUT_REASONS.get(lid)
            if not reason:
                reason = "UNMAPPED"
            rows.append((lid, "retired", reason))
    for v3 in [q["id"] for q in SIDE if q["cls"] == "v3"]:
        rows.append((v3, "kept", "unchanged side quest (V3 contract)"))
    return rows

# ---------------------------------------------------------------- friendship ledger
WATER_CATS = {
 "briar": ["elder_moss", "pip_pebble", "master_cinder", "willow", "silas", "marigold", "old_gus", "biscuit"],
 "cedar": ["captain_maeve", "sparky", "quill", "dr_alder", "patch", "hank_mudpaw", "belle_pecan", "senora_luz", "kit"],
 "flathead": ["torvald", "freya", "bramble", "ingrid", "elk_ears_eli", "bjorn", "willa_larch", "dakota", "mitzi"],
 "crater": ["nyx", "ignis", "ashby", "basalt_bea", "fumi", "ember", "mist", "juno", "tamsin"],
 "nebula": ["orion_cat", "nebula_paws", "comet", "lyra", "vega", "selene", "andi", "twinkle", "rigel"],
}
V3_RIPPLE = {"elder_moss": "q03", "pip_pebble": "q04", "master_cinder": "q05", "willow": "q06", "silas": "q07",
             "captain_maeve": "q08", "sparky": "q09", "quill": "q10", "dr_alder": "q11", "patch": "q12"}

def ledger():
    favours = collections.defaultdict(list)
    for q in MAIN + SIDE:
        for i, t in enumerate(q["tasks"], 1):
            who = t["npc"] or q["giver"]
            favours[who].append(f"{q['id']}.t{i}")
    rows = []
    for lake, cats in WATER_CATS.items():
        for c in cats:
            rows.append((lake, c, favours.get(c, [])))
    return rows

# ---------------------------------------------------------------- render
def esc(s):
    return s.replace("|", "\\|")

def task_cell(t):
    m = f" [{t['mods']}]" if t["mods"] else ""
    return f"{esc(t['obj'])} — *{esc(t['mech'])}* · **{t['kind']}**{m}"

def render():
    L = []
    w = L.append
    w("# A. Quest map — approved expansion\n")
    w("*Generated from `quest-map.json`. Status: **approved by Aven** (README, \"Aven's decisions\"). Nothing here is implemented "
      "or loaded by the game yet. Ids are final unless implementation finds a clash; the V3 ids `q01`–`q12` are kept exactly.*\n")
    w("**How to read a task cell:** journal `obj:` string — *objective type and mechanic id* · **primary type** "
      "[modifiers]. Mechanic ids: `a` = already in the game; `B1`–`B13` = small extensions; `C1`–`C3` = new "
      "features (all in `B-MECHANICS.md`). Modifiers: " + ", ".join(f"`{k}` {v}" for k, v in MODS.items()) + ".\n")
    w("**Turn-in is not a task.** Every quest ends the existing way: return to the giver (or the named turn-in cat), "
      "who says the `ready` and `completion` lines. Items a task gave you (a tin, a cork, a towel) are handed over "
      "at turn-in.\n")
    w("## 1. Shape at a glance\n")
    n_main = len(MAIN); n_side = len(SIDE)
    mt = [len(q["tasks"]) for q in MAIN]; st = [len(q["tasks"]) for q in SIDE]
    w("| | Count | Tasks | Tasks per quest |\n| --- | --- | --- | --- |")
    w(f"| Main quests | {n_main} | {sum(mt)} | {min(mt)}–{max(mt)} (mean {sum(mt)/len(mt):.1f}) |")
    w(f"| Side quests | {n_side} | {sum(st)} | {min(st)}–{max(st)} (mean {sum(st)/len(st):.1f}) |")
    w(f"| **Total** | **{n_main+n_side}** | **{sum(mt)+sum(st)}** | |\n")
    by = collections.Counter(q["cls"] for q in SIDE)
    w(f"Side quests by family: {by['v3']} V3 quests kept unchanged · {by['legend']} legend hunts · "
      f"{by['side']} neighbour and traveller quests.\n")
    w("**The spine.** Every lake runs the same *shape* but not the same *tasks*: an arrival quest from the host "
      "(or Pip & Pebble on Briar) → three neighbour arcs that can be played in any order → the lake's "
      "*useful note* (the existing chapter), which opens once **all three** arcs are done (Aven's call, D1). Nothing closes, nothing fails. "
      "The ending still needs only the five notes.\n")
    w("```\nmq_prologue → mq_briar_1 → {briar_2, briar_3, briar_4} ─all 3→ mq_briar_5 (ch. 1)\n"
      "            → mq_cedar_1 → {cedar_2..4} ─all 3→ mq_cedar_5 (ch. 2)\n"
      "            → mq_flathead_1 → {flathead_2..4} ─all 3→ mq_flathead_5 (ch. 3)\n"
      "            → mq_crater_1 → {crater_2..4} ─all 3→ mq_crater_5 (ch. 4)\n"
      "            → mq_nebula_1 → {nebula_2..4} ─all 3→ mq_nebula_5 (ch. 5) → mq_homecoming\n```\n")
    w(f"Story path: **all {n_main} main quests, {sum(mt)} tasks** (prologue, then per lake: arrival, three arcs "
      f"and the note, then the homecoming), plus Captain Maeve's V3 quest *The Channel Run*, which her arc "
      f"now needs first (D13). README D1 has the length estimate.\n")

    w("## 2. Main quests\n")
    lake_names = {"briar": "Little Briar", "cedar": "Cedar Creek", "flathead": "Flathead Alpine",
                  "crater": "Crater Caldera", "nebula": "Starlight Nebula", "any": "Any lake"}
    for q in MAIN:
        tin = f" · turn-in **{q['turn_in']}**" if q["turn_in"] != q["giver"] else ""
        w(f"### `{q['id']}` — *{q['title']}* ({lake_names[q['lake']]}; giver **{q['giver']}**{tin})\n")
        meta = []
        if q["requires"]: meta.append(f"**Requires:** {q['requires']}")
        rw = q["reward"].replace("cash", f"${q['cash']}") if "cash" in q else q["reward"]
        meta.append(f"**Reward:** {rw}")
        if q["unlocks"]: meta.append(f"**Unlocks:** {q['unlocks']}")
        w(" · ".join(meta) + "\n")
        w("| # | Task (journal `obj:`) — mechanic · type | For |\n| --- | --- | --- |")
        for i, t in enumerate(q["tasks"], 1):
            leg = f" ← `{'`, `'.join(t['legacy'])}`" if t["legacy"] else ""
            w(f"| t{i} | {task_cell(t)}{leg} | {t['npc'] or q['giver']} |")
        w("")

    w("## 3. Side quests\n")
    fam = [("v3", "3.1 V3 quests, kept exactly (save- and contract-safe)"),
           ("legend", "3.2 Legend hunts (one per told legendary; the Star-Whale stays in the story)"),
           ("side", "3.3 Neighbour and traveller quests")]
    for cls, head in fam:
        w(f"### {head}\n")
        w("| Quest | Lake · giver | Tasks — mechanic · type | Requires | Reward |\n| --- | --- | --- | --- | --- |")
        for q in [q for q in SIDE if q["cls"] == cls]:
            tasks = "<br>".join(f"t{i}. {task_cell(t)}" + (f" ← `{'`, `'.join(t['legacy'])}`" if t["legacy"] else "")
                                for i, t in enumerate(q["tasks"], 1))
            rw = q["reward"].replace("cash", f"${q['cash']}") if "cash" in q else (q["reward"] or q["note"])
            w(f"| `{q['id']}` *{q['title']}* | {lake_names[q['lake']]} · {q['giver']} | {tasks} | {q['requires'] or '—'} | {rw} |")
        w("")

    w("## 4. Task-type tally\n")
    w("One primary type per task. Modifiers are counted separately, because a task can be both, say, an "
      "observe task and night-only and weather-gated.\n")
    ck = {"main": collections.Counter(), "side": collections.Counter()}
    cm = {"main": collections.Counter(), "side": collections.Counter()}
    for grp, qs in (("main", MAIN), ("side", SIDE)):
        for q in qs:
            for t in q["tasks"]:
                ck[grp][t["kind"]] += 1
                for m in t["mods"]:
                    cm[grp][m] += 1
    tot = sum(ck["main"].values()) + sum(ck["side"].values())
    w("| Type | Main | Side | Total | Share |\n| --- | --- | --- | --- | --- |")
    for k, label in KINDS.items():
        a, b = ck["main"][k], ck["side"][k]
        w(f"| {label} | {a} | {b} | {a+b} | {100*(a+b)/tot:.0f}% |")
    w(f"| **All tasks** | **{sum(ck['main'].values())}** | **{sum(ck['side'].values())}** | **{tot}** | |\n")
    w("| Modifier | Main | Side | Total |\n| --- | --- | --- | --- |")
    for m, label in MODS.items():
        w(f"| {label} | {cm['main'][m]} | {cm['side'][m]} | {cm['main'][m]+cm['side'][m]} |")
    w("")
    # catch share
    catch = sum(ck[g][k] for g in ck for k in ("CATCH-S", "CATCH-C"))
    w(f"**Catching** (specific or conditional) is {catch} of {tot} tasks ({100*catch/tot:.0f}%). Most of those "
      f"are the legend hunts, where the catch is the point. Of the main-quest tasks, "
      f"{ck['main']['CATCH-S']+ck['main']['CATCH-C']} of {sum(ck['main'].values())} are catches.\n")
    import re
    uses = collections.Counter(); need = collections.Counter()
    for q in MAIN + SIDE:
        for t in q["tasks"]:
            codes = set(re.findall(r"\b([BC]\d+)\b", t["mech"]))
            for c in codes:
                uses[c] += 1
            need["needs a new feature (C)" if any(c.startswith("C") for c in codes)
                 else "needs a small extension (B)" if codes else "runs on what the game has today (a)"] += 1
    w("**What the tasks need from the engine:**\n")
    w("| Needs | Tasks | Share |\n| --- | --- | --- |")
    for k in ("runs on what the game has today (a)", "needs a small extension (B)", "needs a new feature (C)"):
        w(f"| {k} | {need[k]} | {100*need[k]/tot:.0f}% |")
    w("")
    w("**Tasks using each extension or feature** (a task can use more than one):\n")
    w("| Mechanic | Tasks | | Mechanic | Tasks |\n| --- | --- | --- | --- | --- |")
    ids = sorted(uses, key=lambda c: (c[0], int(c[1:])))
    half = (len(ids) + 1) // 2
    for a, b in zip(ids[:half], ids[half:] + [None]):
        w(f"| {a} | {uses[a]} | | {b or ''} | {uses[b] if b else ''} |")
    w("")

    w("## 5. Per-lake balance\n")
    w("| Lake | Main quests | Main tasks | Side quests | Side tasks | Quest cash today | Quest cash after the expansion |\n| --- | --- | --- | --- | --- | --- | --- |")
    for lake in LAKE_A:
        mq = [q for q in MAIN if q["lake"] == lake]; sq = [q for q in SIDE if q["lake"] == lake]
        n, rate, total = CASH[lake]
        w(f"| {lake_names[lake]} | {len(mq)} | {sum(len(q['tasks']) for q in mq)} | {len(sq)} | "
          f"{sum(len(q['tasks']) for q in sq)} | ${TODAY_CASH[lake]} | ${total} |")
    tq = [q for q in SIDE if q["lake"] == "any"]
    w(f"| Travellers | — | — | {len(tq)} | {sum(len(q['tasks']) for q in tq)} | — | (shell paint, stamp) |\n")
    w("Cash is spread per task so each lake pays what its quests pay today (`quests.json`, kinds a, b and "
      "host). V3 rewards are unchanged. The story notes keep their existing non-cash rewards. Totals are "
      "rounded to $5 per quest. Economy tuning stays with `02 §15`.\n")
    w("Briar and Cedar carry the twelve V3 quests, so they have more side quests. The later lakes get "
      "their extra content in the main arcs instead.\n")

    w("## 6. Friendship ledger (Ripples and Keepsakes)\n")
    w("Rule: a cat becomes an **Acquaintance** at the first task you finish for them (anywhere: arc, side "
      "quest or V3 quest), and a **Friend** when every task listed for them is done. Ripples 11–44 are granted "
      "at Acquaintance, and each Keepsake at Friend. The ten V3 cats keep Ripples 01–10 on their V3 quest "
      "exactly as today, so the Whiskered Guardian gate (8 of 10) is unchanged. 44 Ripples and 44 Keepsakes, "
      "as now. The Keepsake is handed over in a one-bubble `<cat>.befriend` line on the first hail after the "
      "cat's last task; where that task already ends with the cat giving something (every side quest's done "
      "line, and a few main-quest gifts), that line is the befriend. Quest order makes sure such a line is always "
      "the cat's last favor: its quest requires the cat's other quests (Aven's call, D13), and `questmap.py` "
      "checks it. Each befriend line is marked in C1–C5.\n")
    w("| Lake | Cat | Tasks for this cat | Ripple at | Keepsake at |\n| --- | --- | --- | --- | --- |")
    missing = []
    for lake, cat, favs in ledger():
        if not favs:
            missing.append(cat)
        rip = (f"`{V3_RIPPLE[cat]}` (V3)" if cat in V3_RIPPLE else ("first of these" if favs else "—"))
        w(f"| {lake} | {cat} | {', '.join('`'+f+'`' for f in favs) or '**none**'} | {rip} | after the last of these |")
    w("")
    if missing:
        w(f"**Cats with no task:** {', '.join(missing)}\n")
    else:
        w("Every one of the 45 water-cats has at least one task. Hosts and travellers have no Ripple or Keepsake (unchanged).\n")

    w("## 7. Legacy disposition (every current quest id)\n")
    w("`absorbed` = its objective lives on as the named task. `retired` = cut, with the reason. Saves from "
      "before the expansion don't carry over (Aven's call, D4), so nothing here is mapped at load; the table "
      "is a record of where each old quest went. The new task inherits only rewards it doesn't already give.\n")
    w("| Current id | Fate | Where / why |\n| --- | --- | --- |")
    rows = legacy_map()
    unm = [r for r in rows if r[2] == "UNMAPPED"]
    for r in rows:
        w(f"| `{r[0]}` | {r[1]} | {r[2]} |")
    w("")
    w(f"Totals: {sum(1 for r in rows if r[1]=='absorbed')} absorbed · {sum(1 for r in rows if r[1]=='retired')} "
      f"retired · {sum(1 for r in rows if r[1]=='kept')} kept.\n")
    return "\n".join(L), unm, missing

# Keepsake gift lines inside a quest (not a separate befriend node): cat -> (quest, task).
# Side quests give theirs in the done line, read from the reward's ks_<cat>.
MAIN_GIFTS = {"captain_maeve": ("mq_cedar_2", 5), "belle_pecan": ("mq_cedar_3", 5),
              "elk_ears_eli": ("mq_flathead_4", 4), "ashby": ("mq_crater_2", 2),
              "ember": ("mq_crater_4", 4), "comet": ("mq_nebula_2", 2), "lyra": ("mq_nebula_3", 5)}
LAKE_ORDER = ["briar", "cedar", "flathead", "crater", "nebula"]
TRAVEL_FROM = {"Cedar": "mq_briar_5", "Flathead": "mq_cedar_5", "Crater": "mq_flathead_5",
               "Nebula": "mq_crater_5"}


def ancestors():
    """Every quest that must be done before each quest, from its requires text."""
    by_id = {q["id"]: q for q in MAIN + SIDE}
    direct = {}
    for qid, q in by_id.items():
        text = q["requires"] or ""
        need = set(re.findall(r"\b((?:mq|sq)_[a-z0-9_]+|q\d\d_[a-z_]+)\b", text))
        need |= {f"mq_{LAKE_ORDER[int(n) - 1]}_5" for n in re.findall(r"chapter (\d)", text)}
        need |= {quest for lake, quest in TRAVEL_FROM.items() if f"{lake} travel" in text}
        direct[qid] = {n for n in need if n in by_id}
    memo = {}

    def walk(qid):
        if qid not in memo:
            memo[qid] = set()
            for parent in direct[qid]:
                memo[qid] |= {parent} | walk(parent)
        return memo[qid]
    return {qid: walk(qid) for qid in by_id}


def early_gifts():
    """Gift lines that could play before one of the cat's other favors (Aven's call, D13)."""
    anc = ancestors()
    gifts = dict(MAIN_GIFTS)
    for q in SIDE:
        for cat in re.findall(r"ks_([a-z_]+)", q["reward"] or ""):
            gifts[cat] = (q["id"], len(q["tasks"]))
    favors = {cat: favs for _lake, cat, favs in ledger()}
    bad = []
    for cat, (quest, k) in sorted(gifts.items()):
        for fav in favors.get(cat, []):
            fq, fk = fav.rsplit(".t", 1)
            if not (fq in anc[quest] or (fq == quest and int(fk) <= k)):
                bad.append(f"{cat}: {quest}.t{k} before {fav}")
    return gifts, bad


def main():
    md, unmapped, missing = render()
    (OUT / "A-QUEST-MAP.md").write_text(md + "\n")
    data = {"schema": "expansion-proposal-1", "main": MAIN, "side": SIDE, "kinds": KINDS, "mods": MODS}
    (OUT / "quest-map.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("unmapped legacy:", [u[0] for u in unmapped])
    print("cats with no task:", missing)
    for lake, v in CASH.items():
        print(lake, v)
    long = [(q["id"], i) for q in MAIN + SIDE for i, t in enumerate(q["tasks"], 1) if len(t["obj"]) > 140]
    print("obj >140:", long)
    gifts, early = early_gifts()
    print(f"gift lines checked: {len(gifts)}; early: {early}")
    if unmapped or missing or long or early:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
