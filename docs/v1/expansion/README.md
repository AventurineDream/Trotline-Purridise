# Script and quest expansion — Deliverable 1 (approved)

**Status: approved by Aven.** Her calls are recorded below under "Aven's decisions". They
override the original brief wherever the two differ. Nothing in the game's code has
changed yet. **Deliverable 2**, the implementation prompt, is
[`E-IMPLEMENTATION-PROMPT.md`](E-IMPLEMENTATION-PROMPT.md).

**Two repo edits made outside this folder:** Aven's `pro_05b` wording from her reading
copy is now in `05-SCRIPT.md` and in `content_v2/quests.json` ("when the weeds move").

## What's here

| File | What it is | Read it for |
| --- | --- | --- |
| `A-QUEST-MAP.md` | Every main and side quest: lake, giver, tasks, mechanic per task, reward and unlock. Also the task-type tally, per-lake cash, the friendship ledger, and where each of the 99 current quest ids went | The shape and the variety |
| `B-MECHANICS.md` | The mechanics, split into (a) existing, (b) small extension and (c) new feature. Each (b)/(c) item covers what the player does, what is tracked, failure/soft-lock behavior, save and UI, with flags for the core loop, Bot scouting and the Fishypedia | What to build |
| `C0-SCRIPT-FRAME.md` | How the script is marked, the friendship rule, generic barks for the new mechanics, the two traveller quests, and the new UI copy | The format key |
| `C1`–`C5` `-SCRIPT-*.md` | The expanded script, one file per lake, in 05 format and voice. Every node is marked KEPT, REVISED or NEW | The writing |
| `D-LOCALIZATION.md` | String counts, placeholder safety, the hard-to-translate list, and the audit method | Localization |
| `dialogue-strings.tsv` | Every NEW and REVISED string and every `obj:` and UI string, with id, status, length and placeholders | The audit list |
| `quest-map.json` | The quest map as data | Tooling |
| `E-IMPLEMENTATION-PROMPT.md` | Deliverable 2: the prompt for the implementing agent. Build order, acceptance criteria per mechanic and per quest, what must not break, verification, QA cadence, process and non-goals | Handing the work on |
| `tools/` | `questmap.py` makes `A` and the JSON. `build.py` makes C1–C5 and the TSV from `tools/src/` and checks the 05 §0 rules. `prompt.py` makes `E` from `tools/src/E-PROMPT.md` and the plan. Edit `tools/src/`, then run all three | Re-checking after edits |

## The numbers

- **27 main quests** with 4–6 tasks each: 115 tasks, mean 4.3. **38 side quests** with
  1–3 tasks each: 62 tasks. Side quests are 12 V3 quests kept unchanged, 11 legend
  hunts and 15 neighbor and traveller quests.
- **Each lake has the same spine with different tasks.** The host's arrival quest opens
  three neighbor arcs, playable in any order. The existing chapter (the lake's *useful
  note*) opens once **all three** are done. Nothing closes or fails.
- **Variety.** There are 21 task types. Catching is 21 of 177 tasks (12%), mostly in the
  legend hunts, where the catch is the point. Only 7 of the 115 main-quest tasks are
  catches. "Catch N fish" censuses and repeated cookouts were cut, and their cats got
  real tasks instead (A §7).
- **Engine needs:** 86 tasks (49%) run on what the game has today, 65 (37%) need a small
  extension, and 26 (15%) need one of three new features.
- **Script:** 395 new and 43 revised dialogue strings, plus 226 kept lines reused in the
  new quests, 165 journal lines and 79 UI strings. `build.py` reports **0 rule errors**.
  Its 7 warnings are on existing approved text, which Aven chose to keep (D8).
- **Cash per lake matches today's quest cash to within $15.**

## What is preserved

- **Aven's wording edits stand, word for word**, and are marked do-not-change in `C1`:
  - `pro_05b`, from her reading copy: "The kind that helps the next cat. Where the fish
    really are, when the weeds move, which way the mist goes. You'll know it when you
    find it."
  - `pro_05` (#157): "This is the landing's old fish book, the Fishypedia. My
    grandmother started it, and anyone who tied up here wrote in it." / "It's mostly
    stories, and not every one happened quite the way it's told. The last pages are
    empty."
- **Kept as they are:**
  - every story-chapter line (`story_c0`–`c5`, the knot scenes, the whale) and the
    ending `end_01`–`03`;
  - the hosts' greetings;
  - the V3 quests q01–q12 and their Ripples 01–10, so the Whiskered Guardian gate (8 of
    10) is unchanged;
  - most of the 05 water-cat lines, reused inside the new quests where they fit.
- **The five notes, the 44 Ripples and the 44 Keepsakes are all still there.**

## Canon additions (approved)

No new characters, lakes or fish. Aven approved these new facts for the canon:

1. **Pip & Pebble write to Andi** (Pounce's smudged letter). They are pen pals across
   the lakes.
2. **Three more named Crater fogs** (Agnes, Little Tom, Odette) for repeat turn-ins of
   Fog Names, alongside the existing Bartholomew and Marguerite.
3. **Huckleberry's old note has a second line** in his own writing, woven into Willa's
   basket lid: "Forty feet in summer. Deeper when Old Bull goes deeper."
4. **Astra-9's survey buoys are why the whale wouldn't come.** They ring the calm
   reflection and keep it wobbling.
5. **Nyx believes the springs make the caldera's fog.** It's her belief, not a stated
   fact. Juno spots one extra star in the reflection drawing, a hint that the reflection
   is a real place.
6. **A light turns over under the water during Lyra's concert**, an early glimpse of
   the Star-Whale.
7. **One new sound: the freshwater drum's grunt** on Cedar. The drum's existing folk
   name is "Grunter".

## Aven's decisions

| # | Question | Aven's call |
| --- | --- | --- |
| D1 | Story length: how many arcs open each lake's note | **All three arcs.** All 27 main quests (115 tasks) are on the story path, plus *The Channel Run* (D13). |
| D2 | The small extensions B1–B13 | **All approved.** |
| D3 | The new features C1–C3 (Field Sketches and Field Notes, moving neighbors, riddle spots with Bot's hint ladder) | **All approved.** |
| D4 | Saves from before the expansion | **They don't carry over.** No migration (B §4). |
| D5 | New content to make (sound, illustrations, props, items, beats) | Approved with the features. |
| D6 | Cutting over-repeated task types (19 old quests retired) | **Approved.** |
| D7 | Gus and the loon | **Remove `loon` from Briar's ambience.** If a quest brings loons back to Briar, the calls return when it completes. |
| D8 | Existing lines slightly over the length and bubble rules | **Fine as they are.** |
| D9 | Drifting pauses observe tasks instead of resetting them | Approved with B5. |
| D10 | When Keepsakes arrive (Ripple at the first task, Keepsake after the last) | Approved with B11. |
| D11 | Crater clear-night tasks use 20:00–24:00 | No change needed (it's a truth fix). |
| D12 | Where the localized UI inventory lives | **Not in a repo yet.** There is nothing to append to in this work. The 79 new UI strings stay listed with ids in `dialogue-strings.tsv`, ready for when the inventory comes into a repo. The game's existing English UI text is the inventory's source, so the implementation must not change it. |
| D13 | Keepsake gift lines that could play before a cat's last favor (found in review: nine cats) | **Gate the quest order.** Each of those quests now requires the cat's other quests (B11). Biscuit's *Taste Test* moves after the ending, Andi's after Pounce's letter, the Spillway Monster hunt after Luz's arc, and Captain Maeve's arc needs her V3 quest *The Channel Run* first. `questmap.py` checks every gift line. |

**What D1 means for length.**
- At 6–8 real minutes per task while fishing normally, 115 tasks come to roughly
  11.5–15 hours. That's above the 10–12 h target in `02 §1`.
- This is an untimed estimate. The playtest in Deliverable 2 measures it, and `02 §1`
  is updated to the measured figure.

## Deliverable 2

[`E-IMPLEMENTATION-PROMPT.md`](E-IMPLEMENTATION-PROMPT.md) is the prompt to hand to the
implementing agent. It builds the expansion in five PRs, each gated on Aven's call:
plumbing, small extensions, moving neighbors and riddles, Field Sketches, then the
content switch-over with the playthrough proof and the 1-hour QA passes. Its appendices
are generated from this plan: the tasks behind each mechanic, one acceptance row per
quest, and the 19 fact lines.

Before it starts, the agent asks Aven one thing: whether this PR is merged. Aven runs
the dooracle benchmark herself, later. Each PR that renders or allocates will list the
two commits and the exact commands for her, and its performance criteria stay open
until she pastes her results.
