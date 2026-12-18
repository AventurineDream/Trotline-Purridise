# Deliverable 2 — the implementation prompt

*For Aven. This page is the prompt to hand to the implementing agent. Everything below
the line is written to that agent. It covers what to build and in what order, what must
not break, how to prove it works, and how to bring it to you. The appendices at the end
are generated from the approved plan by `tools/prompt.py`, so they can't drift from it.
One thing is still open, and the agent asks you about it first (§12): whether PR #258
is merged. You run the dooracle benchmark yourself (§8).*

---

## 0. Your job, and who decides

You are implementing the approved script and quest expansion for **Trotline Purridise**,
a cozy trotline-fishing game in Python. The plan is finished and approved. Your job is
to build it faithfully, prove that every quest can be finished, and bring it to Aven in
reviewable pieces.

**Aven decides.** Her calls override this prompt. When the plan, this prompt and the
code disagree, or something isn't covered, stop and ask her. Don't guess, and don't
redesign. Her calls recorded so far are in `docs/v1/expansion/README.md` ("Aven's
decisions", D1–D13). Where any of them differs from an older doc, her call wins.

## 1. Repo, branch, base

- **Repo:** `AventurineDream/Trotline-Purridise`.
- **Base:** `main` at the commit that merges PR #258, which adds `docs/v1/expansion/`.
  When the plan was written, `main` was at `1069c0e`. If #258 isn't merged when you
  start, ask Aven before building on its branch (`claude/focused-pasteur-zdzji8`).
  Record the base SHA in every PR body.
- **Branches:** one branch per PR in §10, named `feat/expansion-<n>-<slug>`, unless your
  session gives you a branch name. If it does, use that one.
- **Read first, in full, before writing any code:**
  1. `docs/v1/00-FINAL-REVIEW.md` to `07-TICKETS.md`. `06-IMPLEMENTATION-GUIDE.md` §0
     ("Ground rules for every ticket") is a contract, not advice.
  2. `docs/v1/expansion/`: `README.md`, `A-QUEST-MAP.md`, `B-MECHANICS.md`,
     `C0-SCRIPT-FRAME.md`, `C1`–`C5` (the script), `D-LOCALIZATION.md`,
     `dialogue-strings.tsv` and `quest-map.json`.
  3. `docs/PR-REVIEW-POLICY.md`, `docs/QA-CHECKLIST.md` and `docs/QA-NOTE-TEMPLATE.md`.
  4. The code the plan names: `fishing/quests.py` (`_STEP_EVENTS`, multi-step
     `progress`), `content.py` (validation, `LINE_PLACEHOLDERS`, `REWARD_FIELDS`,
     `UNLOCK_KINDS`, `quest_requires`), `npcs.py` (pins, `_cookout_anchor`),
     `questprops.py`, `questmarks.py`, `soundscape.py`, `ambient.py`, `bottools.py`,
     `sessionhaul.py`, `book.py` and `bookview.py`, `story.py` and `sessionstory.py`,
     `savepaths.py`, `sim.py` (`SAVE_VERSION`), `pacing.py`, `pacingstory.py`, and the
     story tests (`test_story.py`, `test_playthrough.py`, `test_prologue.py`).

## 2. The spec

The approved plan is the spec. Where its files disagree, the first in this list wins:

1. **Aven's decisions** (README D1–D13).
2. **`B-MECHANICS.md`**: what each mechanic does, what it tracks, how it can't
   soft-lock, what it saves, and its UI.
3. **`quest-map.json`** (shown as `A-QUEST-MAP.md`): every quest, its tasks, the
   mechanic per task, requires, rewards, unlocks, cash and the friendship ledger.
4. **`C0`–`C5`**: every line, every node and every `obj:` journal line, word for word.
5. The older `docs/v1` files.

**Words are final.** Ship the script's text exactly. That covers dialogue, `obj:` lines
and UI copy, including punctuation. Never "improve" a line. If a line can't work as
written (a node the engine can't reach, or a fact you can't check), raise it with Aven
and propose the smallest change. The `tools/src/` script sources and `build.py` are how
text changes are made, and only with her OK. Two lines are hers word for word and must
never change:
- `pro_05b`: "The kind that helps the next cat. Where the fish really are, when the
  weeds move, which way the mist goes. You'll know it when you find it."
- `pro_05` (#157), the Fishypedia lines.

Aven keeps a reading copy of the script in her Obsidian vault. Before the content PR
(§10, PR 5), ask her whether she has made any wording edits there since PR #258. Apply
each one word for word in `tools/src/`, rebuild, and note it in the PR.

**The approved shape (D1).**
- 27 main quests with 115 tasks. Each lake has an arrival quest, then three arcs
  playable in any order, then its note (`mq_<lake>_5`), which opens only when **all
  three** arcs are done.
- 38 side quests with 62 tasks: 12 V3 quests unchanged, 11 legend hunts, and 15
  neighbor and traveller quests.
- 19 old quests are retired (D6, `A-QUEST-MAP.md` §7).
- Nine quests are gated so that every Keepsake gift line is the cat's last favor (D13).
  That moves Biscuit's *Taste Test* after the ending, and puts Captain Maeve's V3 quest
  *The Channel Run* in front of her arc.

**Canon (approved).** The seven new facts in README "Canon additions" go into the canon
docs in the content PR (§10, PR 5). No other new characters, lakes or fish. Cats with
no stated pronouns are referred to by name in all text you write, including code
comments, test names and PR bodies. Bot is "he". The Skipper has no pronoun.

## 3. Content structure and ids

**Files.** Content is validated JSON in `fishing/assets/content_v2/`.
- `quests.json` has `quests[]`, `cats[]`, `extends[]` and `scenes[]`.
- V3 quests q01–q12 live in `fishing/assets/narrative_v1.json` and are linked through
  `extends`.
- `lakes.json` has waypoints, areas, zones and paths.
- New: `content_v2/quest_items.json` (B2), and the sketch subjects (C1), either as a new
  `content_v2/sketches.json` or inside `book.json`. Pick one and say which in the PR.
- Bump each changed file's `schema_version`, and teach `content.py` to validate every
  new field, in its collect-all-errors style.

**Ids (keep exactly these).**
- Quests: `mq_prologue`, `mq_<lake>_1`…`_5`, `mq_homecoming`, `sq_<name>`. V3 ids
  stay as they are.
- Tasks: `<quest>.t<k>`, with k counted from 1.
- Dialogue nodes: the script's node ids (`<quest>.offer`, `<quest>.t<k>.brief`,
  `.done`, `.wait`, `.retrieve`, `.hint1`–`.hint3`, `.found`, `.after`, and
  `<cat>.befriend`). The node kinds are listed in `C0` §0.5.
- Strings: `dlg.<node>.<n>`, with `.f` and `.u` on the two halves of an `[F] · [U]`
  bubble; `obj.<quest>.t<k>`; and `ui.<area>.<name>` (`C0` §0.7). KEPT strings keep
  their existing content keys. Map them to node ids in one table and test that mapping.
- Reward claims: `<quest>.t<k>:reward`, in the existing claim ledgers.
- Waypoints, areas and paths: exactly the names in `B-MECHANICS.md` §5.
- Items: the 25 ids behind `ui.item.<id>.*` in `C0` §4.
- Never reuse a retired quest id for a different quest.

## 4. Build order: mechanics in dependency order

Each step lists what it needs and its acceptance criteria. Every criterion needs a test
unless it says "manual". The full behavior of each B/C item is in `B-MECHANICS.md`, and
this section doesn't repeat it. Appendix A lists the exact tasks that depend on each
mechanic, and each of those tasks must complete in the playthrough test (§8).

### Stage 1: plumbing (PR 1)

**M1. Multi-task quests (B6).** Needs nothing.
- A quest can have `tasks: [{id, objective, npc_id, reward?, journal}]`, plus
  `turn_in_npc`. `requires.quest` accepts one id or a list, and a list means every
  listed quest must be done.
- Tasks run in order inside a quest. Different quests run in parallel. Progress stays
  `{"step", "data"}`, and the tasks before `step` are the done ones.
- Pins follow the current task's cat, capped at 3 per lake per time band. Beyond the
  cap, a cat rotates in the next game day, and the journal shows the existing
  `next_appearance` text.
- `chapter_complete: N` is set when `mq_<lake>_5` completes, so every existing
  `requires {chapter_complete}` keeps working.
- The Journal card shows the checklist: done tasks ticked, the current task with its
  `obj:` line, later tasks hidden.
- **Acceptance:**
  - Every existing quest loads as a one-task quest, and every existing test passes
    unchanged.
  - A list in `requires` blocks until every quest in it is done.
  - Three arcs on one lake can be advanced in any order.
  - The pin cap holds when 3 arcs and 2 side quests are open on one lake.
  - Progress survives save and reload at every task boundary.

**M2. Task rewards and the friendship ledger (B11).** Needs M1.
- Any task can carry a `reward` with the existing `REWARD_FIELDS`, plus `quest_items`
  from M5.
- Friendship comes from a table of each task's `npc_id`. A cat's Ripple arrives when
  their first task completes. Their Keepsake arrives with their `<cat>.befriend` node on
  the first hail after their last task, unless that task's own line is a gift, in which
  case that line is the befriend.
- The ten V3 cats keep Ripples 01–10 on their V3 quests. Pounce's friend letter goes
  out at Friend.
- A gift line is the befriend only because quest order makes it the cat's last favor
  (D13). Don't add runtime logic that moves a Keepsake to another node. If check 5
  (M4) fails, the content is wrong.
- **Acceptance:**
  - A task's reward is claimed exactly once, through the existing ledgers, even across
    save and reload.
  - Over a full playthrough, all 44 Ripples and all 44 Keepsakes are granted, each
    exactly once.
  - The Guardian's gate (8 of 10 V3 Ripples) is unchanged.
  - Each friend's card shows "k of n favors" (`ui.journal.favors`).

**M3. Fact lines (05 §0 rule 4).** Needs nothing.
- The game needs runtime support for `[F]` lines. A line carries a condition key and
  exactly one fallback: a `[U]` twin, `silent` or `report`.
- Keys resolve through one registry of live checks. Appendix C lists all 19 `[F]` lines
  and their conditions. "Beat played" keys are set by M10.
- This isn't a new mechanic. `06` §2 already requires the validator to check it, and
  the new content is the first to need it at runtime.
- **Acceptance:**
  - Every line in Appendix C loads with a registered key.
  - An unknown key, or a fallback count other than one, fails validation.
  - For each fallback kind, the false case shows the twin, nothing, or Bot's standard
    report.

**M4. Validator and string export.** Needs M1–M3.
- Add the five checks in `B-MECHANICS.md` §4: four no-soft-lock checks, and the fifth,
  that every Keepsake gift line is the cat's last favor by quest order (D13). Port the
  plan's version of check 5 from `tools/questmap.py` (`early_gifts`).
- Add the script rules for new and revised strings:
  - ≤140 characters per bubble and ≤3 bubbles per node;
  - only the six placeholders, and never one at the start of a sentence;
  - every task has its `obj:` line;
  - UI limits of 48 characters, 70 for `.desc` and `ui.sound.*`, and 90 for `ui.save.*`.
- Allowlist the seven existing lines Aven kept as they are (D8) **by id**:
  `dlg.pro_01.3`, `story_c1_end`, `story_c2_end`, `story_c3_end`, `story_c4_end`,
  `dlg.story_c4_end.2` and `dlg.nyx.clue.1`. Nothing else is allowlisted.
- Add `python -m fishing.content --strings PATH`, which writes the audit list (same
  columns as `dialogue-strings.tsv`) from the shipped content.
- **Acceptance:**
  - Each check has a failing fixture.
  - Once PR 5 lands, the exported list matches the plan's `dialogue-strings.tsv` on
    id and text for every row, and a test keeps it that way.

### Stage 2: data and small extensions (PR 2)

**M5. Quest items and the satchel (B2).** Needs M1 and M2.
- Add `quest_items.json` with the 25 items.
- Add `v2.satchel`, `talk_to` `grants` and `consumes`, and `trade`.
- Add the Satchel strip in the Journal and its toasts.
- **Acceptance:**
  - Items can't be sold, dropped or lost, and don't count toward the livewell.
  - A save that has the task open but not the item gets it again on the next hail from
    the giver.
  - Finishing a quest clears its items.
  - Validator check 3 (consumed after granted) passes for all 14 tasks in Appendix A.

**M6. Map data.** Needs M4.
- Add every waypoint, area and path in `B-MECHANICS.md` §5 to `lakes.json`. Hidden
  riddle spots get `hidden: true`.
- **Acceptance:**
  - Each one is in water, which validator check 1 confirms.
  - None is near the dam or the spillway.
  - `cedar:blue_jug` is within Bot's scout range of `drift_buoy_3`, and the boat never
    has to pass the drift line.
  - `cedar:bea_stone` is at the end of Dam riprap farthest from the spillway.
  - Every path segment stays in open water.

**M7. Retrieve (B3).** Needs M5 and M6.
- `scout_report` gains `grants`. It counts only at the listed waypoints, and each mark
  counts once.
- **Acceptance:**
  - Bot's scout timing, report format and depth reading are byte-for-byte unchanged
    when no retrieve task is open.
  - A busy Bot queues the scout as today.

**M8. Place, and collect (B4).** Needs M5 and M6.
- Add `place {item_id, waypoint_ids, windows?}`, which writes `v2.placed`.
- `questprops.py` builds placed props once per lake load and lights lamps at dusk.
- The reverse, collect, removes a prop (Astra's survey buoy rings, which are visible
  from the first Nebula visit until *Settle In*).
- **Acceptance:**
  - The prompt shows only when the right item is in the satchel. Outside a window it
    says "after dark" (`ui.place.after_dark`).
  - Props have no collision and change no rules.
  - Placed props are still there after reload and travel.

**M9. Livewell hand-offs (B1).**
- Add `show_fish` (a hail choice, then a picker) and `release_fish {zone_id}` (a
  "Release here" button on a livewell row).
- **Acceptance:**
  - No fish ever leaves the livewell without the player choosing it.
  - With no matching fish, the cat says a §6.0-style line and the task stays open.
  - Fumi's lantern takes the color of the species shown.

**M10. Observe (B5).**
- `anchor_idle` gains `windows`, `weather`, `area_id` or `waypoint_id` with a radius,
  and `minutes` from 10. Observe tasks use the `wait_weather` rule, where drifting
  pauses and doesn't reset (D9). `tool_use` gains `windows`.
- Add the six scripted beats: `heron_flight_north`, `crumb_drift`, `firefly_lane`,
  `spring_steam`, `marker_glint` and `reflection_wobble`. Each plays once in the last
  third of the wait, built from existing systems, and sets its M3 key.
- Extend the weather planner's 3-day guarantee to any open task with a `weather`.
- **Acceptance:**
  - A wait that leaves its window pauses, then resumes.
  - Each beat plays, and its line shows. With effects off, `crumb_drift` doesn't play
    and its line is silent.
  - For every weather-gated task, the planner test finds the weather within 3 game
    days.

**M11. The remaining small extensions.**
- **B7:** `catch_species` gains `min_soak_minutes`. Eli's depth bark is a `report`
  fact line.
- **B8:** a `cook_bait` event and objective.
- **B9:** `max_speed` on `visit_sequence` and `travel_distance`, the tortoise icon, and
  the Assist throttle cap.
- **B10:** `talk_to` gains `npc_ids` + `count` + `distinct`. Thistle's quest waits for
  Saturday.
- **B12:** `depth_ft: [min, max]` on `line_set` and `line_check`, and `lines_out`.
- **B13:** `attend_event` gains `bring` and `event: gathering`. Add Lyra's concert
  light.
- **Acceptance**, for each item, as in `B-MECHANICS.md`, plus:
  - B9 never resets progress.
  - `lines_out` never removes a line by itself.
  - With no dish, the host offers the stove.
  - The concert light plays every time the concert plays.
  - ⚓ The trotline core loop (soak, bite, haul) is byte-for-byte unchanged: same seed,
    same catches, when none of these tasks is open.

### Stage 3: new features (PRs 3 and 4)

**M12. Moving neighbors (C2).** Needs M6. (PR 3)
- Add follow, lead and race along `lakes.json` paths, at a gentle fixed speed below the
  slowest boat's cruise.
- The cat waits whenever the player is more than 60 m away. On lead, it follows 15 m
  behind.
- On travel, quit or reload, the task restarts from the start of the path with the cat
  pinned.
- Add the ribbon and the edge arrow (`ui.follow.keep_up`). No timers, no distance
  meters.
- **Acceptance:**
  - Only the active task's cat moves, and at most one cat per lake.
  - All nine tasks complete with the slowest boat.
  - A race says something cheerful whoever wins.
  - No cat ever leaves or fails.

**M13. Riddle spots and Bot's hint ladder (C3).** Needs M6. (PR 3)
- Hidden waypoints are discovered within 30 m. Bot's three hints come on "Ask Bot"
  (`ui.journal.ask_bot`) or after 6 real minutes without progress, and hint 3 marks the
  chart.
- Pounce's letter is a choice of three cats. A wrong pick gets only the script's clue
  line. Keep `v2.hints_used`.
- **Acceptance:**
  - Asking three times always solves the riddle.
  - A wrong pick changes nothing else.
  - The Book shows "solved without help" (`ui.book.solved_alone`) only when no hint was
    used.

**M14. Field Sketches and Field Notes (C1).** Needs M10. (PR 4)
- Sketch (`K`, rebindable, hold-to-toggle) draws a pre-made line illustration stroke by
  stroke, as the Star-Whale drawing does today.
- There are 12 subjects. Crater's `sky_reflection` has one extra star in the water that
  is not in the sky. Add a new last Book section, *Field Notes*, one page per lake.
- Add one new sound, the freshwater drum's grunt (Cedar, Southern basin, at dusk), with
  the caption `ui.sound.drum`.
- While a sketch task is open, the scheduler plays its sound subject within 2 game
  hours of the right time.
- Witness-scene sketches are a prompt inside the scene. If the player skips one, the
  page shows the drawing anyway, and Bot later asks once to finish it.
- Sketches never count toward species stages.
- **Acceptance:**
  - Bot sketches only what is present at that moment, which is the truth rule.
  - Subject checks run at 2 Hz, not every frame.
  - Every sound subject has a caption.
  - Species pages, stages, rumors and the five notes are unchanged.
  - `--shots` gains the Field Notes pages.

### Stage 4: the content switch-over (PR 5)

**M15. Quests, scenes and docs.** Needs M1–M14.
- Write all 65 quests (Appendix B) and every node of `C0`–`C5` into the content.
- Remove the 19 retired quests (`A-QUEST-MAP.md` §7).
- Keep the V3 quests, the scenes `pro_*`, `story_c*`, `end_*` and the Star-Whale
  exactly as they are, except where the script marks a node REVISED.
- Map the per-lake quest cash to the "after the expansion" column of `A-QUEST-MAP.md`
  §5.

**M16. Saves don't carry over (D4).** This lands in the same PR as M15, because it has
to arrive with the new story.
- `SAVE_VERSION` goes up by one. Any older save gets no migration: the main save, a
  slot, a v1 file or a v2 file. The load screen shows `ui.save.older_story` and offers a
  new game.
- Before anything is written, preserve the old bytes under `backup/`, in the style of
  the v1 rule in `06` §3.1. Never delete them.
- Backups with an older version aren't load candidates, and they don't trigger
  corrupt-save recovery.
- The refusal of newer-version saves stays as it is. `--check-save` reports an older
  story.
- There is no `quest_migration.json` and no legacy mapping.
- **Acceptance:** fixture saves (v1, v2 main, v2 slot, a v2 backup) each show the
  message, their bytes are kept, and the new game is written as a new save.

**M17. Ambience (D7).**
- Remove `loon` from Briar's ambience in `soundscape.py` and update its docstring. No
  quest brings loons back to Briar.
- If a later quest ever does, the calls return when it completes. Leave a comment at
  the ambience table that says so.
- Cedar and Flathead keep their loons. *A Loon for Gus* records one on Flathead.

**M18. Docs travel with code** (`06` §0 rule 6).
- `01-CANON.md`: the seven approved facts.
- `04-CHARACTERS.md`: who now gives what.
- `05-SCRIPT.md`: replace its quest sections with a pointer to the expansion script, or
  fold the script in. Ask Aven which she prefers before choosing.
- `02-GAMEPLAY-SPEC.md` §12.3: every new objective field.
- `03-CONTENT-TABLES.md`: the quest cash.
- `06`: "Implemented …" sections for each stage.
- `02` §1, the story length: only after §8's measurement, and only with Aven's figure.

## 5. Per-quest acceptance

Every quest in Appendix B must meet all of these. The playthrough test in §8 checks
them.
1. It is offered only when its `requires` are met, by the right cat, at the right lake.
2. Its tasks become active in order. Each shows its `obj:` line exactly, and a done task
   is ticked.
3. Each task completes through the real event path (no flag-setting), and the right
   nodes play, with the right fact-line branch.
4. Each task's reward is paid once. The quest's reward and unlocks arrive at turn-in, to
   the right cat (`turn_in_npc`).
5. Save and reload at every task boundary, and mid-task for observe, follow and riddle
   tasks, leaves it completable. Follow tasks restart their path. Observe minutes and
   hints used are kept.
6. Its save impact is exactly what Appendix B lists. No other keys are written.
7. From the moment it becomes active, it completes within 3 game days of ordinary play
   with the slowest boat. That is the no-soft-lock rule in `B-MECHANICS.md` §4.

## 6. What must not break

- **Everything `06` §0 calls a contract:** README features, V3 quests q01–q12 (their
  lines, contracts, Ripples 01–10 and claim ids), determinism (`sim.RNG` with the save
  seed), one lake in memory, cozy by construction (no penalty path removes money, boats,
  lines, gear, book progress or rewards), and data, not code.
- **The story:** the prologue, chapters 1–5, the knot scenes, the Star-Whale, the
  ending and the credits. The Guardian and Star-Whale gates. Pounce's friend letter. The
  five notes, the 44 Ripples and the 44 Keepsakes.
- **The trotline core loop, Bot's scouting and the Fishypedia's species pages:** no rule
  changes. The flags in `B-MECHANICS.md` (⚓ 🤖 📖) mark every place the plan touches
  them, and each one must be covered by a test that shows nothing else moved.
- **Saves:** within the new version, every save and slot behavior in `06` §3 still
  holds (atomic writes, backups, corrupt recovery, refusing newer versions).
- **Localization:** the UI inventory of 1,099 strings × 12 languages is done, and it
  isn't in a repo yet (D12). The game's existing English UI text is its source, so don't
  change, reword or remove any existing UI text. New UI strings get new ids (§7).
- **Every existing test.** A test that pins retired content is rewritten to pin the new
  content, testing the same intent. Never delete one silently. List every changed test
  in the PR body with the reason. Never skip, disable or quarantine a test to get green.

## 7. Localization

- 682 strings are new or revised: 395 new dialogue, 43 revised dialogue, 165 `obj:` and
  79 UI (8,671 words). They are listed in `dialogue-strings.tsv` with ids, character
  counts and placeholders. KEPT lines (226) keep their existing keys.
- **Placeholder-safe:** only `{BotName}`, `{Skipper}`, `{lake}`, `{fish}`, `{depth_ft}`
  and `{zone}`, and never one at the start of a sentence. New dialogue uses `{BotName}`
  three times and `{depth_ft}` once. UI strings have none.
- **Listed:** M4's export must reproduce the TSV from the shipped content. Any new string
  you find you need (a missing error message, say) is a gap in the plan. Propose its
  English in the PR, add it to the TSV and flag it for Aven. Don't ship unflagged text.
- **The indirect-translation audit** (`D-LOCALIZATION.md` §4): build the checker that
  runs on every row once language columns exist (`<lang>`, `<lang>_back`,
  `<lang>_flags`):
  - the placeholder set matches the English, and no placeholder starts a sentence;
  - ≤140 characters, with a per-language width rule for CJK;
  - `obj:` digits and times are identical;
  - place names match the localized zone strings;
  - the 05 §0 banned phrases don't appear in the back-translation;
  - KEPT ids are unchanged.

  It also auto-flags transcreate rows, back-translations that change meaning (truth
  lines first) and length ratios outside 0.6–1.6. When a row's English changes, that row
  is stale in every language and nothing else moves. Aven reads only the flagged rows.
- **The UI inventory (D12)** isn't in a repo yet, so there is nothing to append to.
  Don't create one. Ship English only, with ids, and keep the 79 new UI strings in the
  audit list, ready for when the inventory comes into a repo. If Aven asks you to
  translate, a different model than the translator writes the back-translation.

## 8. Verification

**Every PR:**
- `python -m unittest discover -v`, `python -m unittest fishing.test_narrative -v`,
  `python -m fishing --selftest --software`, `python -m fishing.content` and
  `ruff check .`, all green: the CI job `gameplay-tests`.
- No new warnings in `--selftest`.
- The new tests named in each M step.

**Proof that every quest can be finished, with no soft-locks (PR 5, kept as tests
after):**
1. **Static.** The quest graph is reachable from a new game. Every main quest is on the
   story path, there are no cycles, and validator checks 1–5 pass for all 177 tasks.
2. **Playthrough.** A headless test plays a new game to the ending through real events.
   It completes all 65 quests and every task in Appendix A, with the slowest boat and
   Assist off, for three seeds. It asserts:
   - all 44 Ripples and 44 Keepsakes, each exactly once;
   - the quest cash per lake equals `A-QUEST-MAP.md` §5;
   - the ending is reached.
3. **Reload.** Rerun the playthrough with a save and reload at every task boundary and
   mid-task for follow, observe and riddle tasks.
4. **Time bound.** Each task completes within 3 game days of becoming active (§5.7).
5. **Cozy fuzz.** Extend `test_cozy_fuzz.py` to the new actions: the satchel never
   loses items, no fish is released without the player choosing it, and `lines_out`
   never removes a line.

**Story length (D1).**
- Update `pacingstory.py` to the new quest structure and report the story length. The
  plan estimates 11.5–15 h against `02` §1's 10–12 h.
- Bring Aven the measured figure. Don't change `02` §1 or `test_pacing.py`'s story band
  until she decides.

**Performance on dooracle.** Aven runs the benchmark on dooracle herself, later. You
don't have access to it.
- The commands are `python -m fishing --benchmark 1200` and `python -m fishing
  --benchmark 1200 --software`, run at the base commit and at your head.
- Extend the benchmark scenario to cover one moving cat on its path, every placed prop
  on one lake, the sketch subject checker and an observe beat.
- **Acceptance:**
  - p95 frame time within 5% of base on both paths;
  - peak RSS ≤ 2.6 GB and no more than 50 MB over base;
  - lake load ≤ 6 s on GPU and ≤ 15 s on software;
  - software ≥ 20 fps at 640×360 (`06` §7–8).
- On PRs 3, 4 and 5, and on any other PR that renders or allocates, put a "Benchmark
  on dooracle" section near the top of the PR body. Give the two commits (base and
  head), the exact commands, and the budgets above, so Aven can run it when she's
  ready.
- Run the same commands in your own environment and paste those results as a
  preliminary check, labeled as not dooracle.
- Until Aven pastes her dooracle results, the performance criteria are open. Say so in
  the PR. Don't call the performance criteria met without her numbers.

## 9. QA cadence

- When PR 5 has a build Aven can preview, run **1-hour human passes until a pass finds
  fewer than 5 corrections**.
- Each pass is one real hour of play by Aven, or a tester she names, on a fresh save,
  recorded with `docs/QA-NOTE-TEMPLATE.md`. Each correction is fixed, or kept as it is on
  Aven's call, before the next pass.
- Add a dev-only "Start at quest…" command to Devmode, so each pass can start at a
  different lake. It sets the prerequisites through the real completion paths and never
  writes the save (see the Devmode rules in `docs/QA-CHECKLIST.md`).
- If translation is in scope, the same cadence applies to the translation audit.

## 10. Process

- **Five PRs, in this order.** Each one leaves `main` shippable: CI green, the story
  completable from start to finish, and old content still playing until PR 5.
  1. Plumbing: M1–M4.
  2. Data and small extensions: M5–M11.
  3. Moving neighbors and riddles: M12–M13.
  4. Field Sketches: M14, with its art and sound.
  5. The content switch-over: M15–M18, the proof (§8), then the QA passes (§9).
- **The gate.** Before any push or PR, ask Aven exactly: "Would you like to preview it
  locally, or should I open a PR?" Then do what she says.
  - If she wants a preview, give her the branch and the exact commands to run it on a
    scratch save. For example:

    ```bash
    python -m fishing --dev --save /tmp/expansion-preview.json
    ```

- **Merging.** Merge only on Aven's explicit call for that PR. The review policy
  (`docs/PR-REVIEW-POLICY.md`) also applies: a clear Claude review of the exact head
  SHA, and a green `gameplay-tests` run on that SHA. Her call doesn't skip those, and
  they don't replace her call.
- **PR body:** the base SHA, the M steps covered with each acceptance criterion ticked,
  every changed test with its reason, the dooracle benchmark section where relevant, `--shots`
  for visual work, and any open question for Aven at the top.
- **Nothing public.** No releases, tags, packages or public links, and no posts outside
  this repo's PRs.

## 11. Non-goals (including Aven's cuts at the gate)

- No save migration or carry-over (D4).
- No loon calls on Briar (D7).
- The 19 retired quests stay cut (D6).
- No new characters, lakes or fish beyond the seven approved canon facts.
- No new player-facing text beyond the plan, except a flagged gap (§7).
- No rewording of approved lines, and no changes to Aven's `pro_05` and `pro_05b`.
- No rule changes to the trotline core loop, Bot's scouting, species pages or stages,
  the economy (beyond the quest cash in A §5) or the fish tables.
- No timers, fail states or penalties. Quests can't be abandoned, now as before.
- No change to `02` §1's length target without Aven's figure.
- No translation into the 12 languages unless Aven asks for it (D12).
- Nothing in §10's "Nothing public".

## 12. Ask Aven first

1. **Base:** is PR #258 merged?

While you wait for her answer, read (§1) and plan. Don't push.

---

## Appendix A: which tasks need each mechanic

| Mechanic | Tasks that need it (each must complete in the playthrough test) |
| --- | --- |
| **B1** Livewell hand-offs (`show_fish`, `release_fish`) | 7: `mq_prologue.t4`, `mq_cedar_3.t2`, `mq_cedar_3.t3`, `mq_flathead_3.t4`, `mq_nebula_1.t2`, `sq_fumi.t1`, `sq_twinkle.t2` |
| **B2** Quest items: satchel, `fetch`, `deliver`, `trade` | 14: `mq_briar_2.t3`, `mq_briar_3.t3`, `mq_cedar_1.t3`, `mq_cedar_2.t3`, `mq_cedar_4.t2`, `mq_flathead_1.t3`, `mq_flathead_4.t2`, `mq_crater_2.t2`, `mq_crater_3.t3`, `mq_nebula_4.t2`, `mq_homecoming.t2`, `sq_marigold.t2`, `sq_bramble.t1`, `sq_pounce.t2` |
| **B3** Retrieve (Bot fishes a thing out) | 9: `mq_briar_1.t1`, `mq_cedar_2.t2`, `mq_cedar_5.t2`, `mq_flathead_3.t2`, `mq_crater_3.t3`, `mq_nebula_3.t2`, `mq_nebula_5.t2`, `sq_patch.t2`, `sq_basalt_bea.t1` |
| **B4** Place (and the reverse: collect a prop) | 9: `mq_briar_2.t4`, `mq_briar_3.t4`, `mq_cedar_2.t4`, `mq_cedar_4.t3`, `mq_cedar_5.t3`, `mq_crater_2.t3`, `mq_nebula_4.t3`, `mq_homecoming.t4`, `sq_fumi.t2` |
| **B5** Observe (windows, weather, short waits, scripted beats) | 9: `mq_briar_2.t2`, `mq_briar_3.t4`, `mq_briar_4.t3`, `mq_flathead_4.t4`, `mq_crater_2.t4`, `mq_crater_5.t3`, `mq_nebula_1.t3`, `sq_spillway_monster.t2`, `sq_glacial_phantom.t1` |
| **B6** Multi-task quests (every main quest) | all 27 main quests (and any side quest with more than one task) |
| **B7** Catch filter `min_soak_minutes` | 2: `mq_flathead_4.t3`, `sq_rigel.t1` |
| **B8** `cook_bait` | 8: `sq_old_lantern.t2`, `sq_lily_queen.t2`, `sq_leviathan.t1`, `sq_glacial_phantom.t2`, `sq_old_silverhead.t1`, `sq_obsidian_gar.t1`, `sq_fire_lizard.t1`, `sq_nebula_weaver.t2` |
| **B9** `max_speed` | 2: `mq_cedar_2.t1`, `mq_nebula_2.t3` |
| **B10** Ask around; weekday turn-in | 2: `mq_briar_1.t4`, `sq_thistle.t1` |
| **B11** Task rewards and the friendship ledger (every quest) | every task of all 53 new or reshaped quests |
| **B12** Line depth band; `lines_out` | 2: `mq_flathead_1.t1`, `mq_nebula_5.t1` |
| **B13** Gatherings (bring a dish; place-and-time gatherings) | 3: `mq_nebula_3.t5`, `mq_homecoming.t6`, `sq_biscuit.t2` |
| **C1** Field Sketches and Field Notes | 13: `mq_briar_1.t3`, `mq_briar_2.t5`, `mq_briar_4.t4`, `mq_cedar_3.t4`, `mq_flathead_1.t4`, `mq_crater_1.t2`, `mq_crater_4.t3`, `mq_crater_5.t4`, `mq_nebula_5.t4`, `sq_guardian.t2`, `sq_old_gus.t1`, `sq_fog_names.t2`, `sq_andi.t1` |
| **C2** Moving neighbors (follow, lead, race) | 9: `mq_briar_3.t2`, `mq_briar_4.t1`, `mq_cedar_2.t5`, `mq_flathead_2.t1`, `mq_crater_3.t2`, `mq_nebula_1.t1`, `mq_nebula_2.t1`, `mq_nebula_4.t4`, `sq_kit.t2` |
| **C3** Riddle spots and Bot's hint ladder | 4: `mq_cedar_3.t5`, `mq_nebula_2.t4`, `sq_patch.t1`, `sq_pounce.t1` |

## Appendix B: per-quest acceptance rows

Every quest also meets the seven checks in §5. "save" lists the keys a task writes
beyond the ones every task writes: `progress.step` and its reward claim.

#### Main quests

- **`mq_prologue`** *The Old Fish Book* · briar · giver `grandmother_whiskers`
  - Requires: nothing (offered on arrival). Reward: The Fishypedia and its short pencil (existing). Unlocks: mq_briar_1.
  - t1 · `a line_set (area briar:landing_edge)` · obj: "Set a trotline (F) anywhere near the landing."
  - t2 · `a scout_report (lake briar)` · obj: "Send Bot to scout (B)."
  - t3 · `a catch_species (any, briar)` · obj: "Check your line and bring up your first fish."
  - t4 · `B1 show_fish` · cat `grandmother_whiskers` · save `progress.data` (species shown) · obj: "Show your first fish to Grandmother Whiskers at the landing."
  - t5 · `a talk_to pip_pebble` · cat `pip_pebble` · obj: "Find Pip & Pebble on North flats."
- **`mq_briar_1`** *A Map With a Hole* · briar · giver `pip_pebble`
  - Requires: mq_prologue. Reward: cash · Pip's map chart layer (neighbors' spots). Unlocks: mq_briar_2, mq_briar_3, mq_briar_4.
  - t1 · `B3 retrieve (waypoint briar:crayon_tin)` · cat `pip_pebble` · save `v2.satchel`, `progress.data` (marks) · obj: "Help Bot fish Pebble's crayon tin out of North flats."
  - t2 · `a line_set (zone briar:flats)` · cat `pip_pebble` · obj: "Set a trotline on North flats so its floats mark the reed edge on Pip's map."
  - t3 · `C1 sketch (landmark reed_wall)` · cat `pip_pebble` · save `v2.sketches` · obj: "Sketch the reed wall from North flats for the map."
  - t4 · `B10 ask_around (any 3 of moss, willow, silas, gus, marigold, biscuit)` · save `progress.data` (cats asked) · obj: "Ask 3 Little Briar neighbors what they know about the reeds."
- **`mq_briar_2`** *The Heron Road* · briar · giver `old_gus`
  - Requires: mq_briar_1. Reward: cash · Heron road chart layer · birdhouses stay on the snags. Unlocks: nothing further.
  - t1 · `a scout_report (zone briar:rocks)` · cat `old_gus` · obj: "Have Bot scout South rocks."
  - t2 · `B5 observe (anchor_idle + windows)` · cat `old_gus` · dawn/dusk · save `progress.data` (minutes) · obj: "Watch the herons at dawn: stay anchored at South rocks for 20 game minutes (05:00–07:00)."
  - t3 · `B2 fetch (talk_to silas grants 3 birdhouse)` · cat `silas` · save `v2.satchel` · obj: "Pick up Silas's 3 birdhouses at Creek inlet."
  - t4 · `B4 place (waypoints briar:snag_1..3)` · cat `silas` · save `v2.placed` · obj: "Put a birdhouse on each of the 3 marked snags along the heron road."
  - t5 · `C1 sketch (wildlife heron, briar)` · cat `willow` · save `v2.sketches` · obj: "Sketch a heron for Willow."
- **`mq_briar_3`** *The Still Listener* · briar · giver `elder_moss`
  - Requires: mq_briar_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a catnap (zone briar:cypress)` · cat `elder_moss` · obj: "Take a catnap in Cypress shore while Elder Moss keeps watch."
  - t2 · `C2 follow (path briar:marigold_swim)` · cat `marigold` · save `progress.data` (waypoint, not kept on reload) · obj: "Follow Marigold as she swims the reed edge."
  - t3 · `B2 fetch (talk_to biscuit grants crumb_sack)` · cat `biscuit` · save `v2.satchel` · obj: "Collect Biscuit's sack of crumbs from her barge on North flats."
  - t4 · `B4 place (crumb_sack at briar:reed_seep) then B5 observe` · cat `elder_moss` · save `v2.placed`, `progress.data` (minutes) · obj: "Scatter the crumbs at the cool spot Marigold found, then stay anchored there 20 game minutes and watch."
- **`mq_briar_4`** *Lantern Light* · briar · giver `master_cinder`
  - Requires: mq_briar_1. Reward: cash. Unlocks: nothing further.
  - t1 · `C2 lead (path briar:cinder_home, windows 20:00–04:00)` · cat `master_cinder` · night · save `progress.data` (waypoint, not kept on reload) · obj: "After 20:00, lead Master Cinder's skiff from Deep hole to the landing edge."
  - t2 · `a talk_to grandmother_whiskers` · cat `grandmother_whiskers` · obj: "Ask Grandmother Whiskers what Master Cinder saw as a kitten."
  - t3 · `B5 observe (windows; Firefly Night line)` · cat `master_cinder` · night, Lake Day line · save `progress.data` (minutes) · obj: "Watch the fireflies over the reed edge: stay anchored on North flats for 20 game minutes (20:00–02:00)."
  - t4 · `C1 sketch (wildlife firefly, briar, night)` · cat `master_cinder` · night · save `v2.sketches` · obj: "Sketch the firefly lane."
- **`mq_briar_5`** *The Reed Passage* · briar · giver `pip_pebble` → turn-in `grandmother_whiskers`
  - Requires: mq_briar_2, mq_briar_3 and mq_briar_4. Reward: Frog Bot shell · wool collar · Reed Passage chart layer · Book page Little Briar. Unlocks: chapter 1 complete → mq_cedar_1.
  - t1 · `a scout_report (waypoints briar:reed_edge_1..3)` · obj: "Send Bot to scout 3 marked points along the reed edge (any order)."
  - t2 · `a tool_use reed_anchor (zone briar:reeds)` · Bot ability · obj: "Set the Reed Anchor in the Reed Passage."
  - t3 · `a catch_species (any, zone briar:reeds)` · obj: "Catch any fish in the Reed Passage."
  - t4 · `a visit_sequence (waypoints briar:reed_passage_south, briar:reed_passage_north)` · obj: "Row the whole Reed Passage, end to end."
- **`mq_cedar_1`** *Wrong Directions* · cedar · giver `doc_barnaby`
  - Requires: chapter 1. Reward: cash. Unlocks: mq_cedar_2, mq_cedar_3, mq_cedar_4.
  - t1 · `a visit_sequence (waypoints cedar:doc_route_1..3)` · obj: "Follow Doc's old directions: pass his 3 landmarks in order."
  - t2 · `a scout_report (waypoint cedar:doc_route_3)` · obj: "Have Bot scout the spot where the blue jug used to sit."
  - t3 · `B2 fetch (talk_to patch grants blue_cork)` · cat `patch` · save `v2.satchel` · obj: "Ask Patch to look in his box of lost things on Clear Creek coves."
  - t4 · `a line_check (area cedar:old_jug_spot)` · obj: "Set a line where the jug used to sit and check it after 30 active minutes."
- **`mq_cedar_2`** *Slow Turns* · cedar · giver `captain_maeve`
  - Requires: mq_cedar_1 and q08_channel_run. Reward: cash. Unlocks: nothing further.
  - t1 · `a visit_sequence + B9 max_speed (practice_buoy_1..4)` · cat `captain_maeve` · obj: "Pass Captain Maeve's 4 practice buoys in order at half throttle or slower."
  - t2 · `B3 retrieve (waypoint cedar:practice_buoy_stray)` · cat `captain_maeve` · save `v2.satchel`, `progress.data` (marks) · obj: "Help Bot unhook the practice buoy that drifted off its mark."
  - t3 · `B2 deliver → sparky (returns mended_buoy)` · cat `sparky` · save `v2.satchel` · obj: "Take the buoy to Sparky at Creek channels for a new shackle."
  - t4 · `B4 place (waypoint cedar:practice_buoy_4)` · cat `captain_maeve` · save `v2.placed` · obj: "Set the mended buoy back on its mark in Clear Creek coves."
  - t5 · `C2 follow (path cedar:kit_loop)` · cat `kit` · save `progress.data` (waypoint, not kept on reload) · obj: "Follow Kit on her ranger loop: flats, coves and landing."
- **`mq_cedar_3`** *Under the Pecans* · cedar · giver `belle_pecan`
  - Requires: mq_cedar_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a catch_species (any, zone cedar:cypress, window)` · cat `belle_pecan` · obj: "Catch a fish in Flooded shoreline in the afternoon shade (13:00–17:00)."
  - t2 · `B1 show_fish → dr_alder` · cat `dr_alder` · save `progress.data` (species shown) · obj: "Keep it in the livewell and show it to Dr. Alder in Southern basin."
  - t3 · `B1 release_fish (zone cedar:cypress)` · cat `belle_pecan` · obj: "Let it go again under the pecans in Flooded shoreline."
  - t4 · `C1 sketch (sound drum_grunt, cedar:deep, window) — new sound asset` · cat `dr_alder` · dawn/dusk · save `v2.sketches` · obj: "At dusk (17:00–20:00), listen for the drum in Southern basin and sketch the sound."
  - t5 · `C3 riddle spot (hidden waypoint cedar:quill_glint)` · cat `quill` · save `v2.hints_used` · obj: "Solve Quill's verse to find where something blue was seen."
- **`mq_cedar_4`** *Lamps on the Pool* · cedar · giver `senora_luz`
  - Requires: mq_cedar_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a visit_sequence (lamp_buoy_1..3, windows 19:00–04:00)` · cat `senora_luz` · night · obj: "After 19:00, pass the 3 lamp buoys around the Marked Pool in order."
  - t2 · `B2 fetch (talk_to doc_barnaby grants lamp_oil)` · cat `doc_barnaby` · save `v2.satchel` · obj: "Fetch lamp oil from Doc's marina."
  - t3 · `B4 place (lamp_oil at cedar:lamp_buoy_2, windows)` · cat `senora_luz` · night · save `v2.placed` · obj: "After 19:00, refill the dark lamp buoy."
  - t4 · `a line_check (min_tier prem, bait liver, zone cedar:inlet, 60)` · cat `hank_mudpaw` · obj: "Hank's test: premium or heavy line · chicken liver · Creek channels · 60 active minutes, then check it."
- **`mq_cedar_5`** *The Drifted Marker* · cedar · giver `doc_barnaby`
  - Requires: mq_cedar_2, mq_cedar_3 and mq_cedar_4. Reward: Rubber Duck shell · Wave Chime · Marked Pool sign · Flathead travel · Book page Cedar Creek. Unlocks: chapter 2 complete → mq_flathead_1.
  - t1 · `a visit_sequence (cedar:drift_buoy_1..3)` · obj: "Follow the 3 drift buoys in order to find the blue jug."
  - t2 · `B3 retrieve (waypoint cedar:blue_jug, from drift_buoy_3)` · save `v2.satchel`, `progress.data` (marks) · obj: "From the last drift buoy, help Bot bring the blue jug back off Dam riprap."
  - t3 · `B4 place (waypoint cedar:jug_mark)` · save `v2.placed` · obj: "Set the blue jug at the new edge of the Marked Pool."
  - t4 · `a line_check (min_tier prem, area cedar:marked_pool, 60)` · obj: "Set a premium or heavy line in the Marked Pool and let it soak 60 active minutes, then check it."
- **`mq_flathead_1`** *Warm Your Paws* · flathead · giver `captain_huckleberry`
  - Requires: chapter 2. Reward: cash. Unlocks: mq_flathead_2, mq_flathead_3, mq_flathead_4.
  - t1 · `a line_check + B12 depth_ft band + set_window` · obj: "Try Huckleberry's old note: set a line at 35–45 ft in Glacial trench between 16:00 and 20:00, and check it after 30 active minutes."
  - t2 · `a cook_dish (any)` · obj: "Warm up: cook any dish at the outpost stove."
  - t3 · `B2 deliver (huckle_pie_slice → bramble)` · cat `bramble` · save `v2.satchel` · obj: "Carry a warm huckleberry pie to Bramble on Gravel flats."
  - t4 · `C1 sketch (sound larch_wind)` · save `v2.sketches` · obj: "Sketch the wind in the larches for the outpost guestbook."
- **`mq_flathead_2`** *One Wind* · flathead · giver `dakota`
  - Requires: mq_flathead_1. Reward: cash · Thermocline Scanner (loan). Unlocks: nothing further.
  - t1 · `C2 follow (path flathead:dakota_crossing)` · cat `dakota` · save `progress.data` (waypoint, not kept on reload) · obj: "Follow Dakota's canoe across Big open water."
  - t2 · `a talk_to mitzi (task reward: thermo_scanner)` · cat `mitzi` · obj: "Ask Mitzi about wind and cold water."
  - t3 · `a tool_use thermo_scanner (lake flathead)` · cat `mitzi` · Bot ability · obj: "Use the Thermocline Scanner on Flathead."
  - t4 · `a line_check (zone flathead:deep, in_cold_band, set_window 20:00–04:00)` · cat `torvald` · night, Bot ability · obj: "After 20:00, set a line inside the cold layer in Glacial trench and check it."
- **`mq_flathead_3`** *Snow Light* · flathead · giver `freya`
  - Requires: mq_flathead_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a wait_weather (snow_mist, zone flathead:inlet, 30)` · cat `freya` · weather · obj: "Wait anchored in Snowmelt inlet for 30 game minutes during snow mist."
  - t2 · `B3 retrieve (waypoint flathead:lens_cap)` · cat `freya` · save `v2.satchel`, `progress.data` (marks) · obj: "Help Bot find Freya's lens cap in Snowmelt inlet."
  - t3 · `a catnap (zone flathead:flats)` · cat `bramble` · obj: "Test Bramble's sleeping sack: take a catnap on Gravel flats."
  - t4 · `B1 show_fish (group trout, lake flathead) → ingrid` · cat `ingrid` · save `progress.data` (species shown) · obj: "Bring Ingrid a live trout from Flathead to carve from life."
- **`mq_flathead_4`** *Uncle's Stories* · flathead · giver `bjorn`
  - Requires: mq_flathead_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a talk_to captain_huckleberry (distinct_days 3)` · cat `bjorn` · obj: "Hear Captain Huckleberry's Whopper story on 3 different days."
  - t2 · `B2 fetch (talk_to willa_larch grants old_basket)` · cat `willa_larch` · save `v2.satchel` · obj: "Ask Willa Larch for the old basket with a note woven in its lid."
  - t3 · `a catch_species bull_trout (auto-release) + B7 depth report` · cat `elk_ears_eli` · obj: "Catch a bull trout and watch it go back. Bot notes how deep it was."
  - t4 · `B5 observe (anchor_idle, windows 20:00–04:00)` · cat `elk_ears_eli` · night · save `progress.data` (minutes) · obj: "Count owls with Elk-Ears Eli: stay anchored on Gravel reefs 30 game minutes after 20:00."
- **`mq_flathead_5`** *Two Readings* · flathead · giver `captain_huckleberry`
  - Requires: mq_flathead_2, mq_flathead_3 and mq_flathead_4 (on accept: a Thermocline Scanner if the Skipper has none). Reward: Clockwork Copper Sub shell · Thermocline Scanner (yours) · Crater travel · Book page Flathead Alpine. Unlocks: chapter 3 complete → mq_crater_1.
  - t1 · `a scout_report (zone flathead:deep, window 1)` · dawn/dusk, Bot ability · obj: "Have Bot report in Glacial trench in the morning (06:00–10:00)."
  - t2 · `a scout_report (zone flathead:deep, window 2)` · Bot ability · obj: "Have Bot report in Glacial trench again in the afternoon (14:00–18:00)."
  - t3 · `a catch_species (tag cold, in_cold_band)` · Bot ability · obj: "Catch any cold-water fish from a line set inside the cold layer."
  - t4 · `a cook_dish smoked_trout` · obj: "Cook Glacial Smoked Trout at the outpost stove."
- **`mq_crater_1`** *A Gap in the Chart* · crater · giver `sora`
  - Requires: chapter 3. Reward: cash. Unlocks: mq_crater_2, mq_crater_3, mq_crater_4.
  - t1 · `a visit_zones (waypoints crater:safe_cove_1..3)` · obj: "Visit the 3 marked safe coves."
  - t2 · `C1 sketch (landmark survey_marker, any weather)` · save `v2.sketches` · obj: "Sketch the survey marker from Caldera Rim Dock."
  - t3 · `a talk_to ember` · cat `ember` · obj: "Ask Ember what her lookout log says about the fog."
  - t4 · `a scout_report (zone crater:deep)` · obj: "Have Bot scout Cobalt deep so Sora can check her depths."
- **`mq_crater_2`** *The Bathhouse* · crater · giver `nyx`
  - Requires: mq_crater_1. Reward: cash · the bathhouse lanterns stay lit. Unlocks: nothing further.
  - t1 · `a line_check (bait grub, zone crater:springs, 60)` · cat `nyx` · obj: "Set a line with ember grubs in Thermal springs, let it soak 60 active minutes, then check it."
  - t2 · `a cook_dish mineral_broth + B2 deliver (dish) → ashby` · cat `ashby` · save `v2.satchel` · obj: "Cook Cobalt Mineral Broth and bring a cup to Ashby on Pumice shelf."
  - t3 · `B4 place (waypoints crater:bath_lantern_1..3, windows)` · cat `fumi` · night · save `v2.placed` · obj: "After 20:00, hang Fumi's 3 paper lanterns along the bathhouse walk."
  - t4 · `B5 observe (windows)` · cat `nyx` · dawn/dusk · save `progress.data` (minutes) · obj: "At dawn, stay anchored in Thermal springs for 20 game minutes and watch the water (05:00–07:00)."
- **`mq_crater_3`** *Glass Shore* · crater · giver `ignis`
  - Requires: mq_crater_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a scout_report (zone crater:rocks)` · cat `ignis` · obj: "Have Bot scout Obsidian cliffs."
  - t2 · `C2 follow (path crater:ignis_shallows)` · cat `ignis` · save `progress.data` (waypoint, not kept on reload) · obj: "Be Ignis's dive buddy: follow along the cinder isle shallows."
  - t3 · `B3 retrieve + B2 trade (pumice → glass_pebble)` · cat `basalt_bea` · save `v2.satchel`, `v2.satchel`, `progress.data` (marks) · obj: "Help Bot catch the pumice stone floating off Pumice shelf, and trade it to Basalt Bea."
  - t4 · `a catch_species lahontan_cutthroat (auto-release)` · cat `tamsin` · obj: "Catch a Lahontan cutthroat while Tamsin watches, and see it go back."
- **`mq_crater_4`** *The Lookout* · crater · giver `ember`
  - Requires: mq_crater_1. Reward: cash · Mist's poem (Fire-Lizard gate). Unlocks: nothing further.
  - t1 · `a travel_distance (zone crater:open, 500)` · cat `ember` · obj: "Do Ember's lookout loop: travel 500 m in Caldera open."
  - t2 · `a wait_weather (clear, zone crater:open, 30)` · cat `juno` · weather · obj: "Wait anchored in Caldera open for 30 game minutes while it's clear."
  - t3 · `C1 sketch (sky_reflection, clear, windows 20:00–24:00)` · cat `juno` · night, weather · save `v2.sketches` · obj: "On a clear night (20:00–24:00), sketch the stars on the water in Caldera open for Juno."
  - t4 · `a wait_weather (fog, zone crater:cypress, 30) then talk_to mist` · cat `mist` · weather · obj: "Wait anchored in Drowned pines 30 game minutes in the after-midnight fog (00:00–04:00), then hear Mist's poem."
- **`mq_crater_5`** *The Fog Marker* · crater · giver `sora`
  - Requires: mq_crater_2, mq_crater_3 and mq_crater_4. Reward: Star reading · Nebula travel · Book page Crater Caldera. Unlocks: chapter 4 complete → mq_nebula_1.
  - t1 · `a wait_weather (fog→clear, areas crater:safe_cove_1..3, 20)` · weather · obj: "Wait in one of the 3 marked coves until the fog clears. Anchored time adds up; drifting does not reset it."
  - t2 · `a scout_report (waypoint crater:survey_marker)` · obj: "Have Bot scout the survey marker."
  - t3 · `B5 observe (windows 20:00–24:00 + weather clear; beat marker_glint)` · night, weather · save `progress.data` (minutes) · obj: "On a clear night (20:00–24:00), stay anchored by the survey marker for 20 game minutes and watch it."
  - t4 · `C1 sketch (landmark survey_marker, clear)` · weather · save `v2.sketches` · obj: "Sketch the survey marker again, now that you can see it."
- **`mq_nebula_1`** *Salutations!* · nebula · giver `astra_9`
  - Requires: chapter 4. Reward: cash. Unlocks: mq_nebula_2, mq_nebula_3, mq_nebula_4.
  - t1 · `C2 lead (path nebula:astra_home)` · save `progress.data` (waypoint, not kept on reload) · obj: "Lead Professor Astra-9 home from Stardust shoals to Cosmic Drift Station."
  - t2 · `B1 show_fish (lake nebula) → astra_9` · save `progress.data` (species shown) · obj: "Show Professor Astra-9 a fish from the Lagoon, and tell her its size in feet."
  - t3 · `B5 observe (area nebula:calm_reflection)` · save `progress.data` (minutes) · obj: "Stay anchored near the calm reflection in Nebula open for 20 game minutes."
  - t4 · `a scout_report (area nebula:calm_reflection)` · obj: "Have Bot count the survey buoys around the calm reflection."
- **`mq_nebula_2`** *Slow Is a Speed* · nebula · giver `rigel`
  - Requires: mq_nebula_1. Reward: cash. Unlocks: nothing further.
  - t1 · `C2 race (path nebula:comet_stream; no fail)` · cat `comet` · save `progress.data` (waypoint, not kept on reload) · obj: "Race Comet up the comet stream."
  - t2 · `a catnap (zone nebula:inlet)` · cat `comet` · obj: "Take a catnap by the comet stream."
  - t3 · `a travel_distance + B9 max_speed` · cat `rigel` · obj: "Sail 300 m in Astral current with Rigel, at half throttle or slower."
  - t4 · `C3 riddle spot (hidden waypoint nebula:three_stars)` · cat `vega` · save `v2.hints_used` · obj: "Solve Vega's riddle: find where three bright stars touch the water."
- **`mq_nebula_3`** *The Light-Reed String* · nebula · giver `lyra`
  - Requires: mq_nebula_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a catch_species (any, zone nebula:reeds)` · cat `lyra` · obj: "Catch any fish in Light-reeds."
  - t2 · `B3 retrieve (waypoint nebula:hum_reed)` · cat `lyra` · save `v2.satchel`, `progress.data` (marks) · obj: "Help Bot cut one humming light-reed for Lyra's harp."
  - t3 · `a tool_use reed_anchor (+ shell frog)` · cat `andi` · Bot ability · obj: "Wearing the Frog shell, set the Reed Anchor in Light-reeds for Andi."
  - t4 · `a anchor_idle (zone nebula:current, 30)` · cat `nebula_paws` · obj: "Stay anchored in Astral current for 30 game minutes while Nebula-Paws practices."
  - t5 · `B13 gathering (nebula:landing, window, hail lyra)` · cat `lyra` · dawn/dusk · obj: "Come to Lyra's concert at Cosmic Drift Station (19:00–21:00)."
- **`mq_nebula_4`** *Hold Fast* · nebula · giver `orion_cat`
  - Requires: mq_nebula_1. Reward: cash. Unlocks: nothing further.
  - t1 · `a line_check (zone nebula:current, 60)` · cat `orion_cat` · obj: "Set a line in Astral current, let it soak 60 active minutes, then check how far it drifted."
  - t2 · `a cook_dish moon_pudding (grants spoon) + B2 deliver` · cat `selene` · save `v2.satchel` · obj: "Cook Moon-Milk Pudding and bring Selene the spoon."
  - t3 · `B4 place (mooring at nebula:garden_mooring)` · cat `selene` · save `v2.placed` · obj: "Tie Selene's moon-garden raft fast with Orion-Cat's old knot."
  - t4 · `C2 lead (path nebula:twinkle_home, windows)` · cat `twinkle` · night · save `progress.data` (waypoint, not kept on reload) · obj: "After 20:00, lead Twinkle's skiff and her lanternfish home to Void well."
- **`mq_nebula_5`** *Settle In* · nebula · giver `astra_9` → turn-in (completes in the Star-Whale scene)
  - Requires: mq_nebula_2, mq_nebula_3 and mq_nebula_4. Reward: Astral Starlight shell · Zero-G Winch · Book page Starlight Nebula. Unlocks: chapter 5 complete → mq_homecoming.
  - t1 · `B12 lines_out = 0 (lake nebula)` · obj: "Take up your trotlines on the Lagoon, so nothing tugs at the water."
  - t2 · `B3 retrieve (waypoints nebula:survey_ring_1..3)` · save `v2.satchel`, `progress.data` (marks), `v2.placed` (ring removed) · obj: "Help Bot collect the 3 rings of survey buoys from the calm reflection."
  - t3 · `a settle (zone nebula:open, cues 3)` · obj: "Anchor near the calm reflection in Nebula open and choose "Settle in"."
  - t4 · `C1 sketch (star_whale; the existing Draw it prompt)` · save `v2.sketches` · obj: "Draw the Star-Whale in the book."
- **`mq_homecoming`** *The First New Page* · briar · giver `grandmother_whiskers`
  - Requires: chapter 5. Reward: The Book of Five Waters (retitled) · credits. Unlocks: post-game.
  - t1 · `a visit_zones (briar:landing)` · cross-lake · obj: "Sail home to Briar Landing."
  - t2 · `B2 fetch (talk_to biscuit grants good_thread)` · cat `biscuit` · save `v2.satchel` · obj: "Fetch Grandmother's good thread from Biscuit's barge."
  - t3 · `a talk_to pounce (pinned at briar:landing)` · cat `pounce` · obj: "Ask Postmaster Pounce to bring the radio. Pounce waits at Briar Landing today."
  - t4 · `B4 place (waypoints briar:dock_lantern_1..3)` · save `v2.placed` · obj: "Hang 3 lanterns along the Briar Landing dock."
  - t5 · `a cook_dish (any)` · obj: "Cook a dish to share at the reading."
  - t6 · `B13 gathering (briar:landing, window) → end_01..03` · dawn/dusk · obj: "Come to Briar Landing at dusk (18:00–22:00) to read the five notes."

#### Side quests

- **`q01_tea_leaves_deep_holes`** *Tea Leaves & Deep Holes* · briar · giver `grandmother_whiskers` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q02_lonely_star_current`** *The Lonely Star Current* · cedar · giver `doc_barnaby` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q03_unstrung_line`** *The Unstrung Line* · briar · giver `elder_moss` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q04_great_contour_chart`** *The Great Contour Chart* · briar · giver `pip_pebble` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q05_moonlight_trotlines`** *Moonlight Trotlines* · briar · giver `master_cinder` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q06_unrepeatable_sunrise`** *The Unrepeatable Sunrise* · briar · giver `willow` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q07_art_of_the_nap`** *The Art of the Nap* · briar · giver `silas` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q08_channel_run`** *The Channel Run* · cedar · giver `captain_maeve` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q09_quiet_channel`** *The Quiet Channel* · cedar · giver `sparky` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q10_ballad_lonely_star`** *Ballad of the Lonely Star* · cedar · giver `quill` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q11_deep_water_drift`** *The Deep-Water Drift* · cedar · giver `dr_alder` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`q12_first_voyage`** *The First Voyage* · cedar · giver `patch` · **V3, unchanged.** Same contract, lines, Ripple and claim ids as today. Only its place in the journal is new.
- **`sq_old_lantern`** *Old Lantern* · briar · giver `master_cinder`
  - Requires: mq_briar_4 and q05_moonlight_trotlines. Reward: cash · ks_master_cinder (Moon lantern). Unlocks: nothing further.
  - t1 · `a talk_to grandmother_whiskers (task reward: recipe lantern_liver)` · cat `grandmother_whiskers` · obj: "Ask Grandmother Whiskers about the gold fish under the landing."
  - t2 · `B8 cook_bait lantern_liver` · obj: "Cook Lantern Liver (chicken liver + dough balls + Briar herbs)."
  - t3 · `a catch_species old_lantern` · cat `master_cinder` · night · obj: "Record Old Lantern: 20:00–24:00, a line 50–150 m from the slip, Lantern Liver, Spotlight owned."
- **`sq_lily_queen`** *The Lily Queen* · briar · giver `willow`
  - Requires: chapter 1 and q06_unrepeatable_sunrise. Reward: cash · ks_willow (Misty watercolor). Unlocks: nothing further.
  - t1 · `a wait_weather (mist, zone briar:lilies, 30) (task reward: recipe queens_breakfast)` · cat `willow` · weather · obj: "Wait with Willow in Lily cove for 30 game minutes while it's misty."
  - t2 · `B8 cook_bait queens_breakfast` · obj: "Cook Queen's Breakfast (live minnows + crawfish + Briar herbs)."
  - t3 · `a catch_species lily_queen` · cat `willow` · dawn/dusk, weather · obj: "Record the Lily Queen: Lily cove or Reed Passage, 05:00–08:00, mist or drizzle, Queen's Breakfast."
- **`sq_spillway_monster`** *Lullaby* · cedar · giver `senora_luz`
  - Requires: mq_cedar_4. Reward: cash · ks_senora_luz (Lamp glass). Unlocks: nothing further.
  - t1 · `a catch_species spillway_monster` · cat `senora_luz` · night · obj: "Record the Spillway Monster: heavy line, cut shad, the Marked Pool, 20:00–04:00."
  - t2 · `B5 observe (area cedar:marked_pool, windows)` · cat `senora_luz` · night · save `progress.data` (minutes) · obj: "Stay anchored by the Marked Pool for 10 game minutes while Señora Luz sings."
- **`sq_leviathan`** *Believe Me* · cedar · giver `hank_mudpaw`
  - Requires: mq_cedar_4 · chapter 2. Reward: cash · ks_hank_mudpaw (Lineman's lantern). Unlocks: nothing further.
  - t1 · `B8 cook_bait pecan_smoked_shad` · obj: "Cook Pecan-Smoked Shad (cut shad + chicken liver + pecan smoke chips)."
  - t2 · `a catch_species channel_leviathan` · cat `hank_mudpaw` · night, weather · obj: "Record the Channel Leviathan: Creek channels, 22:00–02:00, within 6 game hours after rain, Pecan-Smoked Shad."
- **`sq_guardian`** *The Last Verse* · cedar · giver `quill`
  - Requires: any 8 of ripple_01..10 (existing), mq_cedar_3 and q10_ballad_lonely_star. Reward: cash · ks_quill (Ballad sheet). Unlocks: nothing further.
  - t1 · `a catch_species whiskered_guardian (witnessed)` · cat `quill` · dawn/dusk · obj: "Witness the Whiskered Guardian in Southern basin at dusk (18:00–20:00)."
  - t2 · `C1 sketch (whiskered_guardian; prompt inside the witness scene)` · cat `quill` · dawn/dusk · save `v2.sketches` · obj: "Sketch the Guardian's whiskers on the water for Quill."
- **`sq_glacial_phantom`** *One Picture* · flathead · giver `freya`
  - Requires: mq_flathead_3 · chapter 3. Reward: cash · ks_freya (Freya's photo of you). Unlocks: nothing further.
  - t1 · `a tool_use thermo_scanner + B5 windows` · cat `freya` · dawn/dusk, Bot ability · save `progress.data` (minutes) · obj: "At dawn (05:00–09:00), find the cold band in Snowmelt inlet with the Thermocline Scanner."
  - t2 · `B8 cook_bait phantom_roe` · obj: "Cook Phantom Roe (trout roe + live minnows + huckleberries)."
  - t3 · `a catch_species glacial_phantom` · cat `freya` · dawn/dusk, weather, Bot ability · obj: "Record the Glacial Phantom: Snowmelt inlet, 05:00–09:00, snow mist, Phantom Roe, a line in the cold band. It is always released."
- **`sq_old_silverhead`** *Before I Really Retire* · flathead · giver `torvald`
  - Requires: mq_flathead_2. Reward: cash · ks_torvald (Brass depth weight). Unlocks: nothing further.
  - t1 · `B8 cook_bait huckleberry_mash` · obj: "Cook Huckleberry Minnow Mash (live minnows + dough balls + huckleberries)."
  - t2 · `a catch_species old_silverhead` · cat `torvald` · night, weather, Bot ability · obj: "Record Old Silverhead: Glacial trench, 03:00–07:00, clear sky, Huckleberry Minnow Mash, a line in the cold band."
- **`sq_whopper`** *Prove Him Right* · flathead · giver `bjorn`
  - Requires: mq_flathead_4. Reward: cash · ks_bjorn (Tall-tale tin cup). Unlocks: nothing further.
  - t1 · `a catch_species huckleberrys_whopper` · cat `bjorn` · night, weather · obj: "Record Huckleberry's Whopper: Gravel reefs, 22:00–02:00, snow mist, trout roe."
  - t2 · `a talk_to captain_huckleberry (bjorn pinned at the outpost)` · cat `bjorn` · obj: "Tell Captain Huckleberry, with Bjorn there to hear it."
- **`sq_obsidian_gar`** *Black Glass* · crater · giver `ignis`
  - Requires: mq_crater_3 · chapter 4. Reward: cash · ks_ignis (Obsidian bead). Unlocks: nothing further.
  - t1 · `B8 cook_bait mineral_shad` · obj: "Cook Mineral Shad (cut shad + ember grubs + mineral salt)."
  - t2 · `a catch_species obsidian_gar` · cat `ignis` · weather · obj: "Record the Obsidian Gar: Obsidian cliffs, 16:00–20:00, clear sky, Mineral Shad."
- **`sq_fire_lizard`** *The Old Bather* · crater · giver `nyx`
  - Requires: mq_crater_2 and mq_crater_4 (Mist's poem). Reward: cash · ks_nyx (Bathhouse token). Unlocks: nothing further.
  - t1 · `B8 cook_bait ember_dumpling` · obj: "Cook Ember Grub Dumplings (ember grubs + dough balls + mineral salt)."
  - t2 · `a catch_species caldera_fire_lizard` · cat `nyx` · night, weather · obj: "Record the Caldera Fire-Lizard: Thermal springs, 00:00–04:00, fog, Ember Grub Dumpling."
- **`sq_nebula_weaver`** *The Dance* · nebula · giver `nebula_paws`
  - Requires: chapter 5. Reward: cash · ks_nebula_paws (Glass chime). Unlocks: nothing further.
  - t1 · `a tool_use zero_g_winch` · cat `orion_cat` · Bot ability · obj: "Hold a line steady in Astral current with the Zero-G Winch."
  - t2 · `B8 cook_bait moonmilk_stardust` · obj: "Cook Moon-Milk Stardust (star-dust + trout roe + moon-milk)."
  - t3 · `a catch_species nebula_weaver` · cat `nebula_paws` · night, weather, Bot ability · obj: "Record the Nebula Weaver: Astral current, 20:00–24:00, aurora, Moon-Milk Stardust, Winch on."
- **`sq_biscuit`** *Taste Test* · briar · giver `biscuit`
  - Requires: mq_homecoming. Reward: cash · ks_biscuit (Bread-loaf buoy). Unlocks: nothing further.
  - t1 · `a catch_species (any, bait dough) · on_accept dough ×12` · cat `biscuit` · obj: "Catch any fish on Biscuit's dough balls (a dozen are provided)."
  - t2 · `a attend_event cookout + B13 bring dish` · cat `biscuit` · obj: "Bring a cooked dish to the Sunday cookout at Briar Landing (17:00–20:00)."
- **`sq_marigold`** *Rainy-Day Ears* · briar · giver `marigold`
  - Requires: mq_briar_3. Reward: cash · ks_marigold (Swim cap). Unlocks: nothing further.
  - t1 · `a wait_weather (drizzle, lake briar, 30)` · cat `marigold` · weather · obj: "Stay anchored anywhere on Little Briar 30 game minutes while it rains, so Marigold can shelter."
  - t2 · `B2 fetch (talk_to grandmother_whiskers grants towel)` · cat `marigold` · save `v2.satchel` · obj: "Fetch a dry towel from Grandmother Whiskers for Marigold."
- **`sq_old_gus`** *A Loon for Gus* · briar · giver `old_gus`
  - Requires: mq_briar_2 · Flathead travel. Reward: cash · ks_old_gus (Ferry bell). Unlocks: nothing further.
  - t1 · `C1 sketch (sound loon, lake flathead, windows)` · cat `old_gus` · dawn/dusk, cross-lake · save `v2.sketches` · obj: "Record a loon calling on Flathead Alpine at dawn or dusk."
- **`sq_kit`** *Badge Day* · cedar · giver `kit`
  - Requires: mq_cedar_2. Reward: cash · ks_kit (Ranger badge). Unlocks: nothing further.
  - t1 · `a line_check (min_tier std, bait worm, zone cedar:flats, 60)` · cat `kit` · obj: "Standard or better line · nightcrawlers · Upper lake flats · 60 active minutes, then check it while Kit watches."
  - t2 · `C2 lead (path cedar:kit_home)` · cat `kit` · save `progress.data` (waypoint, not kept on reload) · obj: "Lead Kit's paddleboat back to Caney Creek landing after it tips (again)."
- **`sq_patch`** *Treasure Tour* · cedar · giver `patch`
  - Requires: mq_cedar_1 and q12_first_voyage. Reward: cash · ks_patch (Lucky spoon). Unlocks: nothing further.
  - t1 · `C3 riddle spots (3 hidden waypoints)` · cat `patch` · save `v2.hints_used` · obj: "Solve Patch's 3 treasure riddles around Cedar Creek."
  - t2 · `B3 retrieve (waypoint cedar:patch_treasure)` · cat `patch` · save `v2.satchel`, `progress.data` (marks) · obj: "Help Bot fish the treasure up from the last riddle spot."
- **`sq_mitzi`** *Two Lakes, One Layer* · flathead · giver `mitzi`
  - Requires: mq_flathead_2 · Crater travel. Reward: cash · ks_mitzi (Rock hammer). Unlocks: nothing further.
  - t1 · `a tool_use thermo_scanner (lake crater)` · cat `mitzi` · Bot ability, cross-lake · obj: "Use the Thermocline Scanner on Crater Caldera."
  - t2 · `a talk_to sora` · cat `mitzi` · cross-lake · obj: "Ask Sora whether the caldera's cold layer moves too."
- **`sq_bramble`** *Cocoa Science* · flathead · giver `bramble`
  - Requires: mq_flathead_3 · Crater travel. Reward: cash · ks_bramble (Wool mitten). Unlocks: nothing further.
  - t1 · `B2 fetch (talk_to ashby grants cocoa_thermos)` · cat `bramble` · cross-lake · save `v2.satchel` · obj: "Fetch a thermos of fog cocoa from Ashby on Crater Caldera."
- **`sq_fog_names`** *Fog Names* · crater · giver `sora`
  - Requires: mq_crater_1. Reward: cash (repeatable: a new fog name each time, no further cash). Unlocks: nothing further.
  - t1 · `a wait_weather (fog, lake crater, 30)` · weather · obj: "Wait anchored in any Crater fog for 30 game minutes. It comes in after midnight."
  - t2 · `C1 sketch (weather fog, lake crater)` · weather · save `v2.sketches` · obj: "Sketch the fog for the margin of Sora's chart."
- **`sq_basalt_bea`** *A Stone From Every Lake* · crater · giver `basalt_bea`
  - Requires: mq_crater_3. Reward: cash · ks_basalt_bea (Pocket stone). Unlocks: nothing further.
  - t1 · `B3 retrieve (waypoints briar:bea_stone, cedar:bea_stone, flathead:bea_stone)` · cat `basalt_bea` · cross-lake · save `v2.satchel`, `progress.data` (marks) · obj: "Help Bot pick up a stone from the rocky shore on Little Briar, Cedar Creek and Flathead Alpine."
- **`sq_fumi`** *Your Lantern* · crater · giver `fumi`
  - Requires: mq_crater_2. Reward: cash · ks_fumi (Paper lantern). Unlocks: nothing further.
  - t1 · `B1 show_fish (any; sets lantern colour)` · cat `fumi` · save `progress.data` (species shown) · obj: "Show Fumi your favorite fish, so she knows your color."
  - t2 · `B4 place (waypoint crater:your_lantern, windows)` · cat `fumi` · night · save `v2.placed` · obj: "After 20:00, hang your lantern in Moss gardens."
- **`sq_andi`** *Tell Me About Frogs* · nebula · giver `andi`
  - Requires: mq_nebula_3 and sq_pounce. Reward: cash · ks_andi (Frog drawing). Unlocks: nothing further.
  - t1 · `C1 sketch (sound frog, lake briar)` · cat `andi` · cross-lake · save `v2.sketches` · obj: "Record the frogs singing on Little Briar."
- **`sq_twinkle`** *The Edge-Sitter* · nebula · giver `twinkle`
  - Requires: mq_nebula_4. Reward: cash · ks_twinkle (Shepherd's crook). Unlocks: nothing further.
  - t1 · `a catch_species event_horizon_goby (bait stardust)` · cat `twinkle` · night · obj: "After dark, catch an event-horizon goby in Void well on star-dust."
  - t2 · `B1 release_fish (zone nebula:deep)` · cat `twinkle` · night · obj: "Let it go again at the edge of Void well."
- **`sq_rigel`** *Burst* · nebula · giver `rigel`
  - Requires: mq_nebula_2. Reward: cash · ks_rigel (Sail patch). Unlocks: nothing further.
  - t1 · `a catch_species supernova_salmon + B7 min_soak_minutes 120` · cat `rigel` · obj: "Catch a supernova salmon from a line that has soaked at least 2 active hours."
- **`sq_thistle`** *The Worst Joke on the Lake* · any · giver `thistle`
  - Requires: nothing (offered on arrival). Reward: a shell paint of your choice. Unlocks: nothing further.
  - t1 · `B10 ask_around (any 3 water-cats) · turn-in on Saturday` · save `progress.data` (cats asked) · obj: "Ask 3 cats, on any lakes, for their worst joke. Then find Tinker Thistle on a Saturday."
- **`sq_pounce`** *Return to Sender* · any · giver `pounce`
  - Requires: Nebula travel. Reward: cash · a Pounce stamp for the Book's inside cover. Unlocks: nothing further.
  - t1 · `C3 deduction (choose the addressee; Bot hint ladder; no wrong-answer cost)` · save `v2.hints_used` · obj: "Work out who the smudged letter is for: a frog stamp, a pecan smell, and very careful handwriting."
  - t2 · `B2 deliver → andi` · cat `andi` · cross-lake · save `v2.satchel` · obj: "Deliver the letter to Andi at Cosmic Drift Station."


## Appendix C: fact lines (`[F]`) and their conditions

All 19 of them. Each needs a registered condition key and exactly the
fallback shown (M3).

| Node | Condition (`cond:`) | Fallback |
| --- | --- | --- |
| `mq_briar_1.t2.done` (Bot, C1) | the line's far end is within 60 m of the reed zone. | `[U]` twin |
| `mq_briar_2.t1.done` (Bot, C1) | a heron is within 150 m (ambient). | `[U]` twin |
| `mq_briar_2.t2.done` (Bot, C1) | the `heron_flight_north` beat played. | silent |
| `mq_briar_3.t4.done` (Bot, C1) | the `crumb_drift` beat played (off when effects are off). | silent |
| `mq_briar_4.t3.done` (Bot, C1) | the `firefly_lane` beat played. | silent |
| `mq_briar_4.t3.done` (Bot, C1) | it is Friday on Little Briar (Lake Day). | silent |
| `story_c1_s2 progress` (Bot, C1) | *(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)* | `[U]` twin |
| `mq_cedar_1.t4.done` (Bot, C2) | the haul held no more than one catfish-group fish (the old spot is tuned thin on catfish). | `[U]` twin |
| `story_c2_s2 progress` (Bot, C2) | *(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)* | `[U]` twin |
| `mq_flathead_1.t1.done` (Bot, C3) | the haul held no fish tagged `cold`. | `[U]` twin |
| `mq_flathead_2.t3.done` (Bot, C3) | *(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)* | `[U]` twin |
| `mq_flathead_4.t3.done` (Bot, C3) | *(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)* | report |
| `story_c3_s2 reports` (Bot, C3) | *(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)* | `[U]` twin |
| `story_c3_s2 afternoon` (Bot, C3) | *(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)* | `[U]` twin |
| `mq_crater_1.t2.done` (Bot, C4) | the weather is fog or mist when the sketch is taken. | `[U]` twin |
| `mq_crater_2.t4.done` (Bot, C4) | the `spring_steam` beat played during the watch (`B5`). | silent |
| `story_c4_s2.progress` (Bot, C4) | *(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)* | `[U]` twin |
| `mq_crater_5.t3.done` (Bot, C4) | the `marker_glint` beat played during the watch (`B5`). | silent |
| `mq_nebula_1.t3.done` (Bot, C5) | the `reflection_wobble` beat played during the watch (`B5`). | silent |
