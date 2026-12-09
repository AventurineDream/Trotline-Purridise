[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

# The Inherited Book & Shiny Hunting Guide

Press **`J`** (or **Pause → Book**) to open the leather-bound scrapbook Grandmother Whiskers entrusts to you at Briar Landing. Across your journey, the book itself grows and earns two ceremonial title upgrades.

---

## 1. The Three Book Titles

| Title | How It Is Earned | Author Credit |
| --- | --- | --- |
| **Fishypedia** | Given by Grandmother Whiskers during the **Prologue** at Briar Landing. | `the Skipper · with {BotName}` |
| **The Book of Five Waters** | Earned during the **Chapter 5 Ending Ceremony** back at Briar Landing (`end_02`). | `the Skipper & {BotName}` |
| **Pescapedia** | Earned when **all `144` standard species** reach **Verified (`5+` catches each)**; returning to Briar Landing plays a title-page ceremony! | `the Skipper & {BotName}` |

---

## 2. The Six Book Tabs

1. **Fishypedia / Pescapedia (Grid Tab):** Visual thumbnail grid of all `144` standard species. Uncaught species show a faded silhouette and their local **Folk Name** (e.g., *Sunny*, *Whisker-Cat*, *Pebble-Nose*); caught species show their watercolor card and `✦` badge if you've recorded a shiny.
2. **Book (Detailed Spreads):** All `156` spreads (`144` standard + `12` Legendaries). Keeps attributed folklore (*What we heard*, plus any **Bot's Dream** leads) beside your own catch observations (*What we found*), stage stamps, and the **Track Shiny** button.
3. **Ripples & Keepsakes (Three Collection Shelves):** Cycles through your **[44 Ripples](../quests/ripples-and-keepsakes.md#all-44-ripples)**, **[44 Keepsakes](../quests/ripples-and-keepsakes.md#all-44-keepsakes)**, and **Trophies** (Legendary records & carved wooden replicas; press `F` / `X` here to mount plaques on a `trophy_rail` boat).
4. **Story (Lake Whispers & Ripples):** Tracks active, ready, and completed quests, step-by-step progress counters, neighbor appearance forecasts, and Bot's saved journal notes.
5. **Watch (Legendary Watch Cards):** Shows clue leads, `✓` / `✗` requirement checklists, and the exact next forecasted weather/time opportunity for all **[12 Legendaries](../legendaries/README.md)**.
6. **Week (7-Day Forecast & Lake Days):** Displays the active water's deterministic Sunday–Saturday hourly weather spans, active **[Lake Days](calendar-and-weather.md#all-10-weekly-lake-days)**, and Sunday Cookout schedule.

---

## 3. Species Entry Stages (`0 → 10` Catches)

*Truth Rule:* Folklore is attributed, never “corrected.” Both *What we heard* and *What we found* stay side by side forever, and Bot politely asks *“Shall we add that?”* whenever a catch crosses a new stage threshold.

| Catches | Stage ID | Stamp / Milestone |
| ---: | --- | --- |
| `0` | `rumor` | Folk name, silhouette, attributed neighbor rumor, and any Bot's Dream lead. |
| `1` | `identified` | Reveals real species name, painted field card, best weight, and first observation. Counts for *Identified* census quests! |
| `3` | `bait_known` | Confirms proven bait preferences on the spread. |
| `5` | `verified` | Full verification stamp; unlocks **Track Shiny (`F` / `X`)** and counts toward the `144/144` **Pescapedia** title! |
| `10` | `mastered` | Final Mastered collector's stamp. |

---

## 4. Complete ✦ Shiny Hunting Guide

Every standard species (`#001`–`#144`) can appear in a rare **✦ Shiny** coloration—see the **[Complete Shiny Dex](../fish/shinies.md)** for every species' exact Normal vs. Shiny `#RRGGBB` palette!

- **Base Odds (`1 in 64`):** Every standard catch rolls a `1 / 64` (`1.5625%`) chance when hooked.
- **Per-Species Counter Persistence:** Every standard catch of *any* species increments that species' own `since_shiny` counter (`+1`), even while untracked or while tracking a different fish! Rolling a natural shiny resets that species' `since_shiny` counter to `0`.
- **Shiny Tracker & `50`-Catch Guarantee:**
  1. Catch `5` of a species to reach **Verified**.
  2. Open its **Book** page and press **`F`** (gamepad **`X`**) or click **Track shiny** (one species tracked at a time; switching targets never loses progress).
  3. If `since_shiny` reaches **`50`** while that species is your active tracked target, that 50th catch is **guaranteed** to be shiny!
- **Doubling Pity Progress with Moon-Milk Pudding:** Cooking **[Moon-Milk Pudding](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× cosmic` fish + `1× Moon-milk`, taught by Professor Astra-9 in Chapter 5) makes every non-shiny catch of your **tracked** species add **`+2` credit** instead of `+1` across your next **`3` non-empty line checks**—cutting a full pity cycle in half!
- **Escape Protection:** Shiny Trophy credit is confirmed when you **Keep** or **Release** the fish at the haul screen (or immediately on hook for `protected` auto-release species). If a hooked shiny is left for `13+` game hours and escapes, no Trophy is granted and **its reserved `since_shiny` history is refunded** so your pity counter is never wasted!
- **Value & Treasured Safety:** Shinies sell for **`3×` normal value** and automatically receive the **Treasured** mark so `Sell All`, Kitchen recipes, and Sunday Cookouts never consume them unless you deliberately unmark them in the Livewell (`I`).
