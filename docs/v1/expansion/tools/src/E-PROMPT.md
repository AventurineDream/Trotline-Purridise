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

<!-- MECH-INDEX -->

## Appendix B: per-quest acceptance rows

Every quest also meets the seven checks in §5. "save" lists the keys a task writes
beyond the ones every task writes: `progress.step` and its reward claim.

<!-- QUESTS -->

## Appendix C: fact lines (`[F]`) and their conditions

All <!-- N-FACTS --> of them. Each needs a registered condition key and exactly the
fallback shown (M3).

<!-- FACTS -->
