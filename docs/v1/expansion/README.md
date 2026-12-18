# Script and quest expansion — Deliverable 1 (for Aven's approval)

**Status: proposal, waiting at the approval gate.** Nothing in `docs/v1/01`–`07`, the
content files or the code has changed. No implementation instructions are written yet.
Deliverable 2 (the Opus implementation prompt) comes only after Aven approves, cuts or
reshapes the mechanics below. Her calls override the original brief.

## What's here

| File | What it is | Read it for |
| --- | --- | --- |
| `A-QUEST-MAP.md` | Every main and side quest: lake, giver, tasks, mechanic per task, reward and unlock. Also the task-type tally, per-lake cash, the friendship ledger, and what happens to all 99 current quest ids | The shape and the variety |
| `B-MECHANICS.md` | The mechanics, split into (a) existing, (b) small extension and (c) new feature. Each (b)/(c) item covers what the player does, what is tracked, failure/soft-lock behavior, save and UI, with flags for the core loop, Bot scouting and the Fishypedia | **The decisions** |
| `C0-SCRIPT-FRAME.md` | How the script is marked, the friendship rule, generic barks for the new mechanics, the two traveller quests, and the new UI copy | The format key |
| `C1`–`C5` `-SCRIPT-*.md` | The expanded script, one file per lake, in 05 format and voice. Every node is marked KEPT, REVISED or NEW | The writing |
| `D-LOCALIZATION.md` | String counts, placeholder safety, the hard-to-translate list, and the audit method | Localization |
| `dialogue-strings.tsv` | Every NEW and REVISED string and every `obj:` and UI string, with id, status, length and placeholders | The audit list |
| `quest-map.json` | The quest map as data | Tooling |
| `tools/` | `questmap.py` (makes A and the JSON), `build.py` (makes C1–C5 and the TSV from `tools/src/`, and checks the 05 §0 rules) | Re-checking after edits |

**Suggested reading order:**
1. This page.
2. `A-QUEST-MAP.md` §1 and §4.
3. `B-MECHANICS.md` §0.
4. One lake's script, say `C3`.
5. The decisions below.

## The numbers

- **27 main quests** with 4–6 tasks each: 115 tasks, mean 4.3. **38 side quests** with
  1–3 tasks each: 62 tasks. Side quests are 12 V3 quests kept unchanged, 11 legend
  hunts and 15 neighbor and traveller quests.
- **Each lake has the same spine with different tasks.** The host's arrival quest opens
  three neighbor arcs, playable in any order. The existing chapter (the lake's *useful
  note*) opens after **any two** of them. Nothing closes or fails.
- **Variety.** There are 21 task types. Catching is 21 of 177 tasks (12%), mostly in the
  legend hunts, where the catch is the point. Only 7 of the 115 main-quest tasks are
  catches. "Catch N fish" censuses and repeated cookouts were cut, and their cats got
  real tasks instead (A §7).
- **Engine needs:** 86 tasks (49%) run on what the game has today, 65 (37%) need a small
  extension, and 26 (15%) need one of three new features.
- **Script:** 395 new and 43 revised dialogue strings, plus 226 kept lines reused in the
  new quests, 165 journal lines and 78 UI strings. `build.py` reports **0 rule errors**.
  The 7 warnings are all on existing approved text (D8).
- **Cash per lake matches today's quest cash to within $15.**

## What is preserved

- **Aven's edit stands, word for word:** `pro_05` "This is the landing's old fish book,
  the Fishypedia. My grandmother started it, and anyone who tied up here wrote in it." /
  "It's mostly stories, and not every one happened quite the way it's told. The last
  pages are empty." (issue #157). It is marked KEPT in `C1` with a do-not-change note.
  The test `test_prologue_names_the_fishypedia_without_claiming_its_stories_true` still
  describes it.
- **Kept as they are:**
  - every story-chapter line (`story_c0`–`c5`, the knot scenes, the whale) and the
    ending `end_01`–`03`;
  - the hosts' greetings;
  - the V3 quests q01–q12 and their Ripples 01–10, so the Whiskered Guardian gate (8 of
    10) is unchanged;
  - most of the 05 water-cat lines, reused inside the new quests where they fit.
- **The five notes, the 44 Ripples and the 44 Keepsakes are all still there.**

## Canon additions

**No new characters, lakes or fish.** Every cat, place, dish, bait and legendary already
exists in 01–04. These are the small new facts the script adds. Each is easy to cut:

1. **Pip & Pebble write to Andi** (Pounce's smudged letter). This makes them pen pals
   across the lakes.
2. **Three more named Crater fogs** (Agnes, Little Tom, Odette) for repeat turn-ins of
   Fog Names, alongside the existing Bartholomew and Marguerite.
3. **Huckleberry's old note has a second line** in his own writing, woven into Willa's
   basket lid: "Forty feet in summer. Deeper when Old Bull goes deeper."
4. **Astra-9's survey buoys explain why the whale wouldn't come.** They ring the calm
   reflection and keep it wobbling. This turns her existing "measure nothing" line
   into the chapter's puzzle.
5. **Nyx believes the springs make the caldera's fog.** It's her belief, not a stated
   fact. Juno spots one extra star in the reflection drawing, a hint that the reflection
   is a real place.
6. **A light turns over under the water during Lyra's concert**, an early glimpse of
   the Star-Whale.
7. **One new sound: the freshwater drum's grunt** on Cedar. It's a real behavior, and
   the drum's existing folk name is "Grunter".

## Decisions for Aven

**D1. Story length.**
- The brief's 10–12 h target (`02 §1`) is for the story path.
- The critical path is now 22 main quests: the prologue, then per lake the arrival
  quest, two arcs and the note, then the homecoming. That is **92 tasks**.
- The "any two arcs" gate is the dial: any one arc gives 71 tasks, all three give 115.
- My rough estimate, at 6–8 real minutes per task while fishing normally, is about
  9–12 h for 92 tasks. **I have not timed this in the game**, so it needs the
  playtest pass.
- Recommendation: keep "any two".

**D2. The (b) small extensions, B1–B13** (`B-MECHANICS.md` §2). Approve, cut or reshape
each one.
- B6 (multi-task quests) and B11 (task rewards and the friendship ledger) are
  structural: the 4–6-task shape needs them.
- B7 and B12 touch the trotline core loop: soak-length and depth-band conditions on
  catches and lines.
- B3 touches Bot scouting: a scout can bring an item up.
- Cutting any of the others means rewriting the tasks that use it (counts are in
  `A` §4).

**D3. The (c) new features** (`B-MECHANICS.md` §3).
- **C1, Field Sketches and a *Field Notes* section in the Fishypedia** (13 tasks). It
  adds a section to the Book. It doesn't touch species pages, stages or the five notes.
- **C2, moving neighbors** (follow, lead and race; 9 tasks). This is the first time a
  cat's boat moves. Cats wait for the player and never fail.
- **C3, riddle spots and Bot's hint ladder** (4 tasks). It adds a hint behavior to Bot.
  Hint 3 always marks the spot, so every riddle can be solved by asking.

**D4. Old saves.**
- A save with `chapter_complete: N` gets that lake's arrival quest, two arcs and note
  marked done.
- Which two arcs: I propose the two that overlap most with the cat quests the save had
  finished (`B` §4).
- Alternatively, mark all three done for finished chapters, which is simpler but
  skips content.

**D5. New content to make:**
- one sound asset (the drum grunt);
- 12 sketch illustrations (the Star-Whale one already exists);
- the Field Notes section of the Book;
- props: birdhouses, lanterns, practice and lamp buoys, the jug, Selene's mooring and
  the survey-buoy rings;
- 25 quest items (a name and a description each);
- six short scripted ambient beats (herons lifting off, crumbs drifting, a firefly lane,
  steam on the springs, a glint on the marker, the reflection wobbling);
- the light under the water at Lyra's concert.

**D6. Cuts and consolidations.**
- 19 current quests are retired, each with its reason in `A` §7: the book censuses,
  "catch N" quests, repeated cookouts (folded into Biscuit's *Taste Test*), and two
  "talk after the chapter" quests, which become Ember's after-chapter-4 greeting and
  Juno's Keepsake line.
- 80 are absorbed into tasks, and 12 V3 quests are kept.
- Each cat whose quest was cut has a real task elsewhere (A §6).

**D7. Gus and the loon.** Gus's side quest is about Briar having no loons. Briar's
ambience currently plays loon calls. Recommendation: remove `loon` from Briar's
ambience. The other option is to change Gus's quest.

**D8. Existing approved text that breaks the 05 §0 rules.** I didn't change any of it:
- `pro_01` starts a sentence with {BotName};
- `story_c1_end` to `story_c4_end` each have 4 bubbles;
- `story_c4_end` bubble 2 (145 characters) and Nyx's clue (151) are over 140.

Recommendation: split the two long lines at their sentence break, with no word changed,
and leave the rest as written. Your call.

**D9. Drifting during observe tasks.** Today, lifting the anchor resets an anchored-time
task. I propose that observe tasks use the gentler weather-wait rule instead: drifting
pauses the watch and never resets it (B5).

**D10. When Keepsakes arrive.**
- A cat's Ripple comes with the first task done for them. Their Keepsake comes in a
  one-line *befriend* hail after their last task (C0 §0.4).
- Some cats' last task is now in an optional side quest, so their Keepsake waits for
  it. Examples: Nyx's Fire-Lizard, Orion-Cat's winch, Nebula-Paws's Weaver.
- Juno's Keepsake waits for chapter 5, as her V3 line implies.

**D11. Weather truth on Crater.**
- The forecast always has fog from 00:00 to 04:00 and clear sky from 16:00 to 20:00, so
  the clear-night tasks use 20:00–24:00.
- No new line says fog comes "in the morning". The existing chapter's staged morning fog
  is unchanged.
- The same check moved Huckleberry's old-note test to his after-nap hours, so that it
  fails the way the sim says it should.

**D12. Where does the localized UI inventory live?** The brief mentions 1,099 UI strings
in 12 languages. I couldn't find them in the repo, any branch or the issues. The 78 new UI
strings are ready to append to it (D-LOCALIZATION §1).

## Next step

When Aven has approved, cut or reshaped D1–D12, I'll update the quest map and script to
match. Then I'll write Deliverable 2: one self-contained Opus prompt with the approved
mechanics in dependency order, acceptance criteria per mechanic and per quest, the save
migration, the do-not-break list, verification and the PR process.
