# D. Localization impact — approved expansion

*Counts come from `dialogue-strings.tsv`, which `build.py` writes from the script
files. Rerun it after any script edit and the counts here must be updated to match.*

## 1. How many strings

| Kind | Strings | Words (English) | Listed in |
| --- | --- | --- | --- |
| Dialogue, NEW | 395 | 5,812 | `dialogue-strings.tsv` |
| Dialogue, REVISED | 43 | 656 | `dialogue-strings.tsv` |
| Journal `obj:` lines (all new) | 165 | 1,881 | `dialogue-strings.tsv` |
| UI and system copy (incl. 25 quest items × name and description) | 79 | 322 | `C0 §4` and `dialogue-strings.tsv` |
| **New or changed, total** | **682** | **8,671** | |
| Dialogue KEPT and reused in the new quests | 226 | 3,010 | the C1–C5 files (status KEPT) |

- **Strings, not bubbles.** An `[F] · [U]` bubble is two strings (`.f` and `.u`). Only
  10 strings in the expansion are such halves.
- **KEPT lines are already-approved English.** Dialogue localization hasn't started,
  so they still need translating, but not re-reviewing in English.
- **V3 quests q01–q12 are unchanged.** None of their strings move.
- **Retired lines** (in quests marked `retired` in `A §7`, where no line was kept) drop
  out of the translation set. Implementation lists them as content keys that nothing
  references any more, so nobody translates dead text.
- **The UI inventory.** The 1,099 UI strings already done in 12 languages aren't in a
  repo yet (Aven, D12). The 79 new UI strings have ids and are listed in
  `dialogue-strings.tsv`, ready to append when the inventory comes into a repo. The
  game's existing English UI text is the inventory's source, so the expansion doesn't
  change it.

## 2. Placeholder safety

- **New and revised dialogue uses only two placeholders, four times in all.**
  - `{BotName}` appears 3 times, always mid-sentence as a plain subject ("Can {BotName}
    draw the reeds?"). There is no possessive and no article, so no case or gender
    agreement is needed.
  - `{depth_ft}` appears once, as "at {depth_ft} ft." The unit stays "ft", as in the
    existing scout bark (`05 §5.1`).
  - No new line uses `{fish}`, `{lake}`, `{zone}` or `{Skipper}`. One draft line used
    "A {fish}." and was rewritten, because an article before a species name needs
    gender agreement in most of the 12 languages.
- **No placeholder starts a sentence** (checked by `build.py`). The one exception is
  existing text: `pro_01` "{BotName}. What a fine, shiny name." (README D8).
- **UI strings have no placeholders.** Toasts show the item's icon and name *beside*
  the text ("Added to the satchel"), never inside it. The favors counter is a label plus
  two numbers drawn by the UI. Nothing builds a sentence around a number.
- **`obj:` lines carry the numbers.** Hours are written 20:00–24:00 and durations as
  "30 game minutes". The existing UI number and time formats apply. They also use
  zone and place names ("Thermal springs", "Void well"), which must match the localized
  zone names exactly. The audit cross-checks each one against the UI zone strings.
- **An existing pattern to watch:** "This is a {fish}." (`05 §5.4`, reused KEPT in
  Glass Shore) has the same article problem. Recommendation: give each species name an
  "indefinite" form in the species table, rather than editing the line.

## 3. Strings that are hard to translate indirectly

These are marked **transcreate**: the translator may change the words, but must keep
the intent written here. Aven checks the back-translation against the intent, not
against the English words.

| Ids | Why it's hard | Keep |
| --- | --- | --- |
| `dlg.sq_thistle.joke.*` (13) | Bad jokes; knock-knock jokes don't exist in many languages | A short, bad, kind joke in the cat's voice. A local joke form is fine. No puns at anyone's expense. |
| `dlg.mq_cedar_5.t3.done.1` "a very good bobber" | Pun on *bob* | The jug bobs and Bot is pleased with it. Drop the pun if it won't carry. |
| `dlg.mq_nebula_3.t3.done.2`, `dlg.sq_andi.t1.done.1` ("RIBBIT", "brek") and KEPT `05 §5.2` "Ribbit. I said that on purpose." | Frog sounds | The target language's frog sound(s). Andi's line needs two *different* frog sounds. |
| `dlg.mq_nebula_2.done.1` "Slow is a speed." | Aphorism | Short, a little paradoxical, not a proverb. |
| `dlg.sq_bramble.offer.1` "Warm science." | Echo of Bramble's "Science!" | Bramble's catchword, plus warmth. |
| `dlg.mq_nebula_4.t3.brief.1` "Round, through, and back… a cousin of mine" | Knot steps plus Bot's collar-knot joke | Three plain knot steps. Bot feels kin to knots. |
| `dlg.mq_cedar_3.t5.brief.2` (Quill's verse) | Verse riddle | Clues: blue, thirty years, where the catfish slept, walked off with the water, loud stones. Rhyme is optional. Hints t5.hint1–3 must still point at Dam riprap. |
| KEPT `dlg.mq_crater_4.t4.done.1` (Mist's poem) | Verse | Something warm under the cold, a lamp it doesn't know it carries, heard more than seen, and calm. It gates the Fire-Lizard, so it must stay a clue. |
| `dlg.sq_patch.t1.r1`–`r3` and hints | Kid riddles | "Trees drop snacks" = pecans. "The grumpy one" = Hank, who fishes at night. "Where I live" = Patch's own cove. |
| `dlg.mq_nebula_2.t4.*` (Vega's riddle) | Riddle and its hints | Three bright stars *standing* in the water. Hint 2's reefs with three tall points must still match it. |
| `dlg.sq_pounce.*` | Deduction | The frog stamp means it's *for* a frog-lover. The pecan smell and careful handwriting mean it was *written by* kids near Belle's stand. The two wrong-pick lines must stay clues. |
| Astra-9's "feet" lines (`dlg.mq_nebula_1.t1.done.2`, `dlg.mq_nebula_1.t2.done.1`, KEPT "Feet! Fish have no feet!") | The joke needs *feet* as both a unit and a body part | Keep the game's unit word, even where the local unit word isn't "foot"; the joke is Astra-9's confusion. |
| Huckleberry's note and Willa's basket ("forty feet", `mq_flathead_1.*`, `mq_flathead_4.t2.done.2`) | Number in dialogue, tied to an `obj:` line | Forty, in the game's unit. It must agree with `obj.mq_flathead_1.t1` (35–45 ft). |
| `[F]`/`[U]` pairs (`*.f`, `*.u`, 10 strings) | Truth lines | The fact stays exact: no softened "not", no changed numbers. |
| Fog names (`dlg.sq_fog_names.repeat_1..3`, KEPT "Bartholomew") | Names | Keep the names. "Little Tom" may take the local diminutive. |

**Voice markers to keep consistent within each language** (decide once per language):
- **Ignis's capitals and whispers** ("SEE?! Glass!", *(whisper)*). Some of the 12
  languages have no capital letters. Pick one emphasis convention per language.
- **Bot speaks without contractions** ("I do not", "It is"). Keep Bot slightly more
  formal than the cats in every language. That's his voice.
- **Forms of address:** Belle's "sugar", Dakota's "partner", Huckleberry's "Ho-ho!", and
  Ember's and Kit's "ALL CLEAR!" (a lookout call). Use a warm local equivalent.
  Address the Skipper informally everywhere unless the language's cozy-game convention
  says otherwise.
- **Stage directions** in *(parentheses)* are translated, in one style per language.

## 4. Keeping the audit list clean

The goal is that Aven can audit a language she doesn't read.

1. **One row per string** in `dialogue-strings.tsv` with columns `id`, `file`,
   `speaker`, `status`, `chars`, `placeholders` and the English `text`. Each language
   adds three columns: `<lang>`, `<lang>_back` (an independent back-translation into
   English, by a different translator or model than the one who translated) and
   `<lang>_flags`.
2. **Automatic checks on every row** (specified in Deliverable 2):
   - the placeholder set is identical to the English, and no placeholder starts a
     sentence;
   - bubble length stays ≤ 140 characters (a per-language width rule for CJK);
   - `obj:` digits and times are identical;
   - place names match the localized zone strings;
   - the banned phrases (05 §0) are absent from the back-translation;
   - KEPT ids are unchanged.
3. **Rows that need human eyes** are flagged automatically:
   - every transcreate row (§3);
   - any row whose back-translation changes meaning (truth lines first);
   - any row whose length ratio to the English falls outside 0.6–1.6.
   Aven reads only the flagged rows' back-translations.
4. **Cadence (from the brief):** 1-hour human passes until a pass finds fewer than 5
   corrections.
5. **Stable ids:** `dlg.<node>.<n>`. When the English of a row changes, that row is
   marked *stale* in every language, and nothing else moves.
6. **Clean by construction:** UI strings have no placeholders, dialogue has only four
   placeholder uses, and every string is in the list. `build.py` refuses an unknown
   placeholder, an `[F]` line without a fallback, and any task without its `obj:` line.
