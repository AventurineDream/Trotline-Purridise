# B. Mechanics the expanded quests need

*Status: **every (b) and (c) item is approved by Aven** (README, "Aven's decisions").
Nothing here is implemented yet. Each item names the quest tasks that use it (ids from
`A-QUEST-MAP.md`).*

**Flags.** ⚓ touches the **trotline core loop** · 🤖 touches **Bot scouting** · 📖 touches
the **Fishypedia** · 💾 changes the **save** · 🐾 changes **NPC schedules / visibility**.

## 0. Summary

| Id | Mechanic | Class | Tasks | Flags |
| --- | --- | --- | --- | --- |
| a | Every objective type in `02 §12.3` / `quests.py` | already in the game | 86 tasks need nothing else | — |
| B1 | Livewell hand-offs: `show_fish`, `release_fish` | small extension | 7 | 💾 |
| B2 | Quest items (the satchel): `fetch`, `deliver`, `trade` | small extension | 14 | 💾 |
| B3 | Retrieve: Bot fishes a lost thing out | small extension | 9 | 🤖 💾 |
| B4 | Place: set an item at a mark, and it stays | small extension | 9 | 💾 |
| B5 | Observe: windows, weather and short waits on anchored-time tasks | small extension | 9 | — |
| B6 | Multi-task quests: task steps, all-of `requires`, turn-in cat | small extension (structural) | every main quest | 💾 🐾 |
| B7 | Catch filters: `min_soak_minutes`, depth note | small extension | 2 | ⚓ |
| B8 | `cook_bait`: cooking a recipe bait counts | small extension | 8 | — |
| B9 | `max_speed`: sail it slowly | small extension | 2 | — |
| B10 | Ask around: `talk_to` any N of a list; weekday turn-in | small extension | 2 | 🐾 |
| B11 | Task-level rewards and the friendship ledger | small extension (structural) | every quest | 💾 |
| B12 | Line depth band and "lines out" check | small extension | 2 | ⚓ |
| B13 | Gatherings: bring a dish; quest gatherings at a place and time | small extension | 3 | 🐾 |
| C1 | Field Sketches (sights, sounds, landmarks) and the Book's *Field Notes* | **new feature** | 13 | 📖 💾 |
| C2 | Moving neighbors: follow, lead, race | **new feature** | 9 | 🐾 |
| C3 | Riddle spots and Bot's hint ladder | **new feature** | 4 | 🤖 💾 |

What the 177 tasks need: 86 (49%) run on mechanics the game has today; 65 (37%) need
a (b) extension; 26 (15%) need a (c) feature. Every main quest needs B6 and B11, which
are the plumbing that turns one-objective quests into quests with several tasks.

---

## 1. (a) Already in the game

All of these exist in `fishing/quests.py` (`_STEP_EVENTS`) and are validated by
`fishing/content.py`. The expansion uses them without changing their contract:

`line_set` · `line_scout` · `line_check` (tier, hooks, bait, zone, area, set window, cold
band, active soak) · `line_scout_check` · `scout_report` (zone, lake, waypoints, windows) ·
`visit_zones` · `visit_sequence` (waypoints or zones, windows) · `travel_distance` ·
`anchor_idle` · `wait_weather` (`then_weather`, drifting pauses) · `fish_livewell` (V3) ·
`catch_species` (species, group, tag, any, bait, zone, area, lake, time band, cold band,
min lb; witnessed legendaries count) · `book_stage` · `cook_dish` · `catnap` · `tool_use`
(tool, zone, lake, shell) · `settle` · `talk_to` (`distinct_days`) · `attend_event`
(cookout).

Two existing behaviors the new tasks lean on:
- **Protected fish release themselves.** Bull trout, white sturgeon and Lahontan
  cutthroat go back automatically. The book still counts them and `catch.resolved` still
  fires (`sim.py` `_forced_release_reason`).
- **The haul view already lets a fish be marked Keep or Release** (`sessionhaul.py`), and
  each catch carries a `disposition`.

---

## 2. (b) Small extensions

### B1. Livewell hand-offs: `show_fish` and `release_fish` 💾
- **Player:** keeps a fish in the livewell, sails to a cat and hails them ("Show your
  fish"). The cat looks, says something, and gives it back. A few tasks then ask the
  player to let that fish go somewhere (`release_fish`): "under the pecans", "at the edge
  of Void well".
- **Tracks:** `show_fish` is a `talk_to` that also needs a livewell fish matching the
  usual `catch_species` filters (`species_id`, `group`, `lake_id`, `in_cold_band`, `any`).
  Optional `give: true` removes the fish (no task uses it yet). `release_fish {zone_id}`
  fires when a livewell fish is released while the boat is in that zone. Fumi's task
  stores which species you showed (`lantern_species`) so her lantern takes its color.
- **Failure / soft-lock:** none. With no matching fish, the cat says a §6.0-style line
  ("Bring one by when you have it") and the task stays open. If the livewell is full or
  the fish spoils, catching another works. No fish is ever taken without the player
  choosing it.
- **Save:** one string per open `show_fish` task (the species shown, for Fumi). Nothing
  else.
- **UI:** a "Show fish" choice in the hail menu when a matching fish is aboard, then a
  small picker (the haul list, filtered). A "Release here" button on livewell rows when
  a `release_fish` task is open in this zone.

### B2. Quest items: the satchel, `fetch`, `deliver`, `trade` 💾
- **Player:** carries story things: a crayon tin, a blue cork, birdhouses, a towel, lamp
  oil, a thermos, a letter. They are given by a cat (`fetch`), found by Bot (B3), or made
  at the stove (a cooked dish used as a gift). They are handed over at turn-in or to the
  named cat (`deliver`). `trade` is a `deliver` that gives something back (a pumice
  stone for a glass pebble).
- **Tracks:** a new save list `v2.satchel` of `{item_id, quest_id, count}`. Items are
  defined in `content_v2/quest_items.json` (id, name key, icon, description key). They
  have no weight, can't be sold or dropped, and don't count toward the livewell.
  `talk_to` gains `grants: {item_id: n}` (fetch) and `consumes: {item_id: n}` (deliver).
  `REWARD_FIELDS` gains `quest_items`.
- **Failure / soft-lock:** items can't be lost. If a save has the task open but no item
  (a bug), the giver gives it again on the next hail. Abandoning a quest
  is impossible today and stays so. Finishing a quest clears its items.
- **Save:** `v2.satchel`, defaulting to `[]` in `merge_v2_defaults`.
- **UI:** a *Satchel* strip at the bottom of the Journal page for the active quest
  (icon, name, one-line description). A toast on gaining or handing over an item. No new
  screen.

### B3. Retrieve: Bot fishes a lost thing out 🤖 💾
- **Player:** sails near a mark and sends Bot to scout as usual. At a retrieve mark,
  Bot's scout ends with him bringing the thing up ("Crayon tin recovered. It is full of
  water and crayons."). The item goes into the satchel (B2).
- **Tracks:** `scout_report` gains `grants: {item_id: n}`. It counts only at the listed
  waypoint(s), within the existing scout radius. Multi-mark tasks (Bea's stones, Astra's
  survey rings) count each mark once.
- **Failure / soft-lock:** if Bot is already busy, the scout queues as it does today. A
  retrieve mark is always a visible prop (B4 renders it) unless it is a riddle spot
  (C3). Bot never drops what he finds.
- **Save:** the item (B2) plus the per-mark progress already kept in `progress.data`.
- **UI:** nothing new beyond the scout report bark and the satchel toast. 🤖 **Flag:**
  this adds a result to Bot's scout. Scouting itself (timing, report format, depth
  truth) is unchanged.

### B4. Place: set an item at a mark, and it stays 💾
- **Player:** carries a satchel item to a mark (a snag, a buoy, a dock post), stops
  within 8 m, and presses the interact key: "Hang the birdhouse". The thing appears and
  stays for the rest of the game: birdhouses on Briar's snags, the blue jug on the new
  Marked Pool edge, lanterns on the bathhouse walk and on Briar's dock, Selene's
  mooring.
- **Tracks:** `place {item_id, waypoint_ids, windows?}`. A completed placement writes a
  flag `v2.placed[<waypoint_id>] = <item_id>`. `questprops.py` (which already builds
  quest marks from `lakes.json`) also builds any prop whose flag is set.
- **Failure / soft-lock:** the prompt only shows with the right item in the satchel. If
  a window is set (lamp buoys after 19:00), the prompt says "after dark" outside it, and
  the item waits. A placed prop is scenery only (no collision, no rule change), the same
  contract as today's quest props.
- **Save:** the `v2.placed` dict, empty in a new game.
- **UI:** one interact prompt; the prop. Lamps and lanterns light at dusk using the
  existing night-lighting.

### B5. Observe: windows, weather and short waits on anchored time
- **Player:** anchors at a place and watches for a while: herons at dawn, fireflies at
  night, steam on the springs, the survey marker on a clear night. Bot or the cat
  narrates at the end.
- **Tracks:** `anchor_idle` gains `windows` (like `scout_report`), `weather` (a state or
  list), `area_id` / `waypoint_id` with a radius, and accepts `minutes` from 10. It keeps
  its "continuous" rule: lifting the anchor resets that task's timer to zero. **Approved
  change:** observe tasks use the gentler `wait_weather` rule instead, where drifting
  pauses and doesn't reset. `tool_use` gains `windows` for Freya's dawn scan.
- **Failure / soft-lock:** if the window or weather ends mid-wait, progress pauses and
  picks up next time. The weather planner already guarantees a legendary's weather within
  3 game days. The same guarantee is extended to any open observe task with a `weather`
  (`02 §3` rule 6).
- **Scripted beats:** a few observe tasks play a short ambient moment of their own
  while the player waits, so the closing line has something true to point at:
  `heron_flight_north` (Briar, dawn: one heron lifts off a snag and flies north),
  `crumb_drift` (Briar reed seep: the crumbs drift into the reeds), `firefly_lane`
  (Briar, night: fireflies line up along the passage), `spring_steam` (Crater springs,
  dawn: steam drifts out over the caldera), `marker_glint` (Crater, clear night: the
  ring catches a star) and `reflection_wobble` (Nebula: the calm reflection shivers as
  the survey buoys bob). Each is ambient art reusing existing systems (`ambient.py`
  birds and fireflies, the weather mist layer, a prop light). Each beat plays once in
  the last third of the wait. Lines that mention a beat carry `fallback: silent`, so a
  beat that fails to play costs nothing.
- **Save:** none beyond `progress.data` (minutes so far).
- **UI:** the existing anchored-time ring in the HUD, with the window shown in the
  journal `obj:` line.

### B6. Multi-task quests: steps, all-of `requires`, turn-in cat 💾 🐾
- **Player:** sees one quest in the journal with a short checklist of tasks. The current
  task is the one with the `obj:` line; done tasks are ticked; later tasks are hidden
  until reached (so the story isn't spoiled).
- **Tracks:** the engine already supports multi-step objectives
  (`progress = {"step": i, "data": {}}`). A quest gains `tasks: [{id, objective, npc_id,
  reward?, journal}]`, `requires.quest` accepting a list (every listed quest done: a
  lake's note needs all three arcs, Aven's call D1), and `turn_in_npc` when the cat you
  return to isn't the giver (The Reed Passage turns in to Grandmother). Story chapters
  become one main quest each: `chapter_complete: N` is set when `mq_<lake>_5` completes,
  so every existing `requires {chapter_complete}` keeps working.
- **Failure / soft-lock:** tasks run in order inside a quest, but the three arcs of a
  lake run in parallel. Pins (`npcs.pinned`) follow the **current task's** cat, so the
  cat you need is on the water. 🐾 **Flag:** a lake can now pin up to three arc cats at
  once, plus side quests. The current rule ("a pinned cat takes an extra slot only when
  the day hasn't already brought them") stays. To keep the water uncrowded, pins are
  capped at 3 per lake per time band. Beyond the cap, a pinned cat rotates in on the next
  game day, and the journal says "out on the water tomorrow" (the existing
  `next_appearance` text).
- **Save:** `progress.step` already exists, and the tasks before it are the done ones.
  Nothing new is stored. (Saves don't carry over, D4, so no task is ever ticked out of
  order.)
- **UI:** the Journal's active-quest card gains the checklist. The map shows the current
  task's mark, as now.

### B7. Catch filters: `min_soak_minutes` and the depth note ⚓
- **Player:** Rigel's salmon "only bites for the patient": it has to come from a line
  that soaked two active hours. Eli's bull-trout task has Bot say how deep the fish was.
- **Tracks:** `catch_species` gains `min_soak_minutes` (the line's active soak at haul,
  already tracked for `line_check`). The bull-trout task is an ordinary
  `catch_species`. Its depth bark is a §5 Bot line marked `fallback: report` (the
  depth comes from the hook's position). Nothing new is stored.
- **Failure / soft-lock:** none; soak only ever grows.
- **Save:** none.
- **UI:** the journal `obj:` line. ⚓ **Flag:** reads an existing line value; doesn't
  change how lines soak, bite or haul.

### B8. `cook_bait`: cooking a recipe bait counts
- **Player:** cooks a recipe bait at a stove, as today (2 baits + 1 pantry item → a
  dozen).
- **Tracks:** a `cook_bait` event `{bait_id}` from the existing recipe-bait cook path,
  and an objective `cook_bait {bait_id}`. Recipe cards are still given by the clue teller
  (some now as a task reward, via B11).
- **Failure / soft-lock:** if the player lacks inputs, every input is sold or caught at
  that lake or an earlier one (`03 §2`). The task says where each input comes from.
- **Save:** none.
- **UI:** none beyond the existing cook screen.

### B9. `max_speed`: sail it slowly
- **Player:** Captain Maeve's practice buoys and Rigel's slow sail count only at half
  throttle or less. A small tortoise icon appears on the throttle gauge while it counts.
- **Tracks:** `visit_sequence` and `travel_distance` gain `max_speed` (fraction of the
  current boat's top speed). Distance or a buoy pass counts only while under it.
- **Failure / soft-lock:** going fast doesn't reset anything; it just doesn't count. In
  Assist mode the throttle can be capped automatically while the task is active
  (accessibility).
- **Save:** none.
- **UI:** the tortoise icon on the gauge.

### B10. Ask around; weekday turn-in 🐾
- **Player:** asks a few neighbors the same question (about the reeds; for their worst
  joke). Each answers differently, and the answer sets up their own arc or side quest.
- **Tracks:** `talk_to` gains `npc_ids` + `count` + `distinct: true`. Thistle's turn-in
  uses the existing traveler schedule (Saturdays), so the quest just waits for Saturday.
- **Failure / soft-lock:** listed cats are pinned in rotation, at most 2 extra per band,
  so the count is always reachable within a game day. Thistle's quest says plainly in
  `obj:` that she comes on Saturdays.
- **Save:** the set of cats asked, in `progress.data`.
- **UI:** none; each answer is an ordinary hail line.

### B11. Task-level rewards and the friendship ledger 💾
- **Player:** gets small things during a quest: a recipe card, a borrowed scanner, the
  Reed Anchor. Ripples arrive when you first help a cat and Keepsakes when you've done
  everything for them, wherever that happens. The Keepsake comes with a one-bubble
  `<cat>.befriend` line on the first hail after the cat's last task. Where that last
  task already ends with the cat giving something (every side quest's done line, and
  a few main-quest gifts such as Maeve's whistle or Ember's binoculars), that line is
  the befriend and there is no extra hail. **Quest order guarantees it (Aven's call,
  D13):** a quest with a gift line requires the cat's other quests, so the gift is
  always the last favor. Nine quests are gated for this, and three side quests move:
  Biscuit's *Taste Test* comes after the ending, Andi's comes after Pounce's letter,
  and the Spillway Monster hunt after Luz's arc. Captain Maeve's arc now needs her V3
  quest *The Channel Run* first.
- **Tracks:** each task may carry a `reward` (same `REWARD_FIELDS`). Friendship is
  computed from a table: each task names its cat (`npc_id`). A cat is an Acquaintance
  after their first task and a Friend after all of theirs. The ten V3 cats keep Ripples
  01–10 on their V3 quests. Pounce's friend letter (`02 §11.5`) is sent at Friend, as
  now.
- **Failure / soft-lock:** none. Claims go through the existing per-item ledger
  (`narrative_v1.reward_claims`, `v2.ripples_v2`, `v2.keepsakes`), so a reward can never
  pay twice. That includes a reward that moves from an old quest to a new task.
- **Save:** no new keys; claim ids per task (`<quest>.t<k>:reward`).
- **UI:** the existing reward toast; the friend's card in the Journal shows "2 of 3
  favors".

### B12. Line depth band; "lines out" ⚓
- **Player:** tries Huckleberry's old note, a line at 35–45 ft. At the Star-Whale, the
  player takes their lines up first, "so nothing tugs at the water".
- **Tracks:** `line_set` / `line_check` gain `depth_ft: [min, max]`, checked against the
  line's mean section depth at set time (the depth the finder already reports). A new
  objective `lines_out {lake_id, max: 0}` completes when the player has no lines set on
  that lake.
- **Failure / soft-lock:** if the trench is too shallow where the player tries, Bot says
  so ([F] with `fallback: report`). `lines_out` never removes a line by itself; the
  player hauls them as usual, and the haul keeps its fish.
- **Save:** none.
- **UI:** the existing depth readout. ⚓ **Flag:** adds a condition on where a line is
  set; doesn't change soak, bite or haul rules.

### B13. Gatherings 🐾
- **Player:** brings a cooked dish to the Sunday cookout (Biscuit), comes to Lyra's
  concert at the station at dusk, and comes to the ending's reading at Briar Landing.
- **Tracks:** `attend_event` gains `bring: dish_any | <dish_id>` (one dish leaves the
  pantry when the player hails the host) and `event: gathering` with `{lake_id, place,
  window, host}`. A gathering uses the cookout's existing anchor layout around the
  landing (`npcs._cookout_anchor`) for the cats who belong to that quest.
- **Failure / soft-lock:** if the player has no dish, the host offers the stove ("Cook
  something here first"). Gatherings repeat daily in their window until done; the
  Sunday cookout is weekly, and its `obj:` says so.
- **Save:** none.
- **UI:** the existing cookout scene reused. Lyra's concert adds one staged moment: in
  the quiet part a soft light turns over under the water and fades (no fish, no
  creature model; a moving light under the surface). It sets up the Star-Whale and
  plays every time the concert plays.

---

## 3. (c) New features

### C1. Field Sketches and the Book's *Field Notes* 📖 💾
- **What the player does:** Bot carries a sketchbook. When a sketchable subject is in
  view or in earshot, the HUD shows a small pencil icon and the player presses Sketch
  (`K`, rebindable). Bot draws it in about 3 seconds: a pre-made line illustration
  revealed stroke by stroke, the same technique as the existing Star-Whale drawing in
  `story_c5_whale`. Sounds are "sketched" as a caption plus a little drawing of the
  sound's source (a loon on the water, frogs on a lily pad). Sketches go in a new last
  section of the Fishypedia, **Field Notes**, one page per lake.
- **Subjects (all exist in the game today unless marked):** heron (ambient bird), fireflies
  (ambient, dusk), loon, frog, larch wind (soundscape), Briar's reed wall, the Crater
  survey marker (props), stars on Crater's water (clear night, Caldera open), Crater fog
  (weather), the Whiskered Guardian and the Star-Whale (witness scenes), and
  **one new sound: the freshwater drum's grunt** (Cedar, Southern basin, dusk). That's 12
  subjects. Each subject has a condition (lake, zone or radius, time window, weather,
  `heard_recently` for sounds) and one illustration.
- **What the game tracks:** `v2.sketches: {subject_id: {lake, game_day}}`, a
  `sketch {subject_id, lake_id?}` objective, and a `sketch.complete` event. A sketch
  counts toward no species stage.
- **Failure / soft-lock:** nothing can be missed for good. Wildlife spawns on its
  existing schedule (herons by day, fireflies after dusk). Sounds come from the
  soundscape's schedule, and while a sketch task is open the scheduler plays the subject
  within 2 game hours of the right time. Witness-scene sketches (Guardian, Star-Whale)
  are a prompt inside the scene. If the player skips it, the page shows the drawing
  anyway and Bot asks once, later, "Shall I finish the drawing?"
- **Save:** `v2.sketches` (dict, default empty).
- **UI:** the pencil icon; the Sketch key in Controls; the Field Notes section in the
  Book; a caption for every sound subject (the soundscape captions already exist).
- 📖 **Flag:** adds a section to the Fishypedia. It doesn't touch species pages,
  stages, rumors or the five story notes. The truth rule applies: Bot only sketches what
  is actually present at that moment.
- **Canon note:** the drum's grunt is real (freshwater drum make it with their swim
  bladder); it fits "Grunter", the folk name the drum already has. It needs one new
  sound asset and caption: "A drum grunts under the boat."

### C2. Moving neighbors: follow, lead, race 🐾
- **What the player does:**
  - **Follow:** a cat sets off along a path (Marigold swimming the reed edge, Kit's
    ranger loop, Dakota across the big open, Ignis along the shallows) and the player
    keeps up.
  - **Lead:** the cat follows the player to a destination (Master Cinder home past the
    dark water, Astra-9 back to her own station, Twinkle's flock home, Kit's paddleboat
    after it tips).
  - **Race:** Comet zooms up the comet stream, and the player races alongside.
- **What the game tracks:** a path is a waypoint list in `lakes.json` (`paths`). The
  cat's boat moves along it at a gentle fixed speed, below the slowest boat's cruise. A
  follow/lead task completes when the cat reaches the end. The cat **waits** whenever the
  player is more than 60 m away and says a short line ("I'll wait here!"); it never
  leaves or fails. On *lead*, the cat follows 15 m behind the player's boat and catches
  up if it gets left. A race records a "you finished" moment only; Comet's line changes
  with who arrived first, and both are cheerful.
- **Failure / soft-lock:** none. If the player sails away, quits or travels, the cat
  goes back to its anchor and the task restarts from the start of the path next time,
  with the cat pinned. Paths stay in open water, away from the dam and spillway (canon
  safety staging); the validator checks each path segment against the lake's
  water mask, like quest areas today.
- **Save:** none beyond `progress.data` (the waypoint index reached), which is
  discarded on reload, so the path restarts.
- **UI:** a soft ribbon on the water behind (follow) or ahead of (lead) the cat, and a
  small "keep up" arrow at the screen edge when the cat is off-screen. No timers, no
  distance meters.
- 🐾 **Flag:** today NPCs are static at anchors (`npcs.py`). This is the first time a
  cat's boat moves. The cast and encounter rules don't change: only the pinned cat of
  the active task moves, and only while that task runs.

### C3. Riddle spots and Bot's hint ladder 🤖 💾
- **What the player does:** a cat gives a riddle (Quill's verse, Vega's three stars,
  Patch's treasure clues). The spot is real but unmarked on the chart. The player sails
  where they think it is; when they're within 30 m, Bot notices ("There is something
  blue under the stones.").
- **What the game tracks:** a riddle spot is a waypoint with `hidden: true`. The game
  counts real minutes since the riddle was given. Bot offers hints in three steps,
  each only when the player asks (Journal → "Ask Bot") or after 6 real minutes without
  progress:
  1. a restatement in plain words ("Quill means the place where the water is loud");
  2. the zone ("I think it is near Dam riprap");
  3. the mark on the chart.

  Pounce's letter is a deduction, not a place: pick the addressee from three cats. A
  wrong pick gets a short Bot line that is itself a clue ("It smells of her pecans, but
  it isn't her writing") and nothing else happens.
- **Failure / soft-lock:** none. Hint 3 always marks the spot, so every riddle is
  solvable by asking three times.
- **Save:** `v2.hints_used: {task_id: n}`, which is kept so the Book can note "solved
  without help" (no reward depends on it).
- **UI:** the Journal's "Ask Bot" button for riddle tasks; three hint lines per riddle
  in the script.
- 🤖 **Flag:** adds a Bot hint behavior that uses the existing proximity check; it
  doesn't change the scout.

---

## 4. Cross-cutting rules

**No soft-locks (audit rule for every task):** every task is completable from any save
state, at any boat, at any time, within 3 game days, without spending money the player
can't earn on that lake. The validator gets four checks:
1. every waypoint, path and area referenced exists and is in water;
2. every `weather` named has a planner guarantee;
3. every item a task consumes is granted earlier in the same quest, or by a shop at
   that lake or an earlier one;
4. every pinned cat is in that lake's cast;
5. every Keepsake gift line is the cat's last favor by quest order (D13).

**Saves (Aven's call, D4): saves from before the expansion don't carry over.**
- The save version goes up. A save with an older version is not migrated. The load
  screen says so (`ui.save.older_story`) and offers a new game.
- The old file is never overwritten or deleted. Starting a new game writes a new save.
- There is no `quest_migration.json` and no legacy mapping at load. `A-QUEST-MAP.md` §7
  stays as the record of where each old quest went.
- V3 quest content is untouched; it simply starts fresh with everything else.

**Pins and crowding:** at most 3 pinned cats per lake per time band; others rotate to the
next game day (B6).

**Accessibility:** no task depends on reaction speed. Race and follow tasks are paced
by the cat, not a clock. Sketch and interact keys are rebindable, with hold-to-toggle.
Every sound subject has a caption.

**Performance (dooracle):** moving neighbors are at most 1 per lake at a time (the active
task's cat). Placed props reuse questprops' box geometry, built once per lake load.
Sketch subject checks run at 2 Hz, not per frame.

## 5. Content additions (map data, not canon)

**Ambience (Aven's call, D7):** `loon` comes out of Briar's ambience (`soundscape.py`),
so Old Gus is right that Briar has no loons. No quest brings them back yet. If a later
quest does, Briar's loon calls return when that quest completes.

New waypoints, areas and paths for `lakes.json`. All are on water, and none is near the
dam or spillway.
- **Briar:** `crayon_tin`, `snag_1..3`, `reed_seep`, `reed_passage_south`,
  `reed_passage_north`, `dock_lantern_1..3`, `bea_stone`; paths `marigold_swim`,
  `cinder_home`.
- **Cedar:** `doc_route_1..3`, `old_jug_spot` (area), `practice_buoy_stray`,
  `quill_glint` (hidden), `blue_jug` (on the riprap's outer edge, inside Bot's scout
  range of `drift_buoy_3`, so the boat never goes past the drift line), `jug_mark`, `patch_riddle_1..3`
  (hidden), `patch_treasure`, `bea_stone` (at the end of Dam riprap farthest from the
  spillway; today's V3 quests already visit that zone); paths `kit_loop`, `kit_home`.
- **Flathead:** `lens_cap`, `bea_stone`; path `dakota_crossing`.
- **Crater:** `safe_cove_1..3` (waypoints at the existing areas), `bath_lantern_1..3`,
  `your_lantern`, `pumice_float`; path `ignis_shallows`.
- **Nebula:** `three_stars` (hidden, at Meteor reefs), `hum_reed`, `garden_mooring`,
  `survey_ring_1..3`; paths `astra_home`, `comet_stream`, `twinkle_home`. The survey
  buoy rings are visible props around the calm reflection from the first Nebula visit
  until Bot collects them in *Settle In*; collecting a ring removes it (the reverse of a
  B4 placement, stored the same way).

Sketch illustrations: Crater's `sky_reflection` drawing has one extra star in the
water that is not in the sky. Juno notices it (`mq_crater_4.t3.after`); it hints that
the reflection is a real place. The Star-Whale drawing is the existing one.

New quest items (B2): crayon tin, birdhouse ×3, crumb sack, blue cork, practice buoy,
mended buoy, lamp oil, blue jug, huckleberry pie slice, old basket, lens cap, pumice
stone, glass pebble, moon-milk spoon, survey buoys, good thread, towel, cocoa thermos,
lake stones ×3, Fumi's lantern, light-reed, smudged letter, paper lanterns ×3, dock
lanterns ×3, mooring line: **25 items** (name + one-line description each, so 50
strings).

**New canon:** none. No new characters, lakes or fish. Every cat, place, dish, bait and
legendary used already exists in `01`–`04`. The additions are one sound asset (drum
grunt), the 12 sketch illustrations, the Field Notes section of the Book, and the props
listed above. Aven approved all of them at the gate (README D5).
