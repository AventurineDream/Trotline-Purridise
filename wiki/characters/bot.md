[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

# Bot (Deckhand Unit 04) — Shells, Tools & Collar Guide

**Bot** (pronoun *he*) is your earnest, literal, quietly funny tin-and-brass deckhand who rides the bow of every watercraft you pilot. His brass plate reads *Deckhand Unit 04*, stamped underneath with a unique name per save file (`Word-###`, such as *Argon-385* or *Copper-316*).

## What Bot Does on the Water

- **Scouting (`B` / Gamepad `Y` tap):** Sends Bot out to your nearest deployed trotline (or a short distance ahead of the bow if no line is set, or directly to the nearest pending quest scout waypoint!). He calls back the **water depth** (a general class—*skinny*, *middling*, or *deep*—until you buy the `$95` Depth Finder for exact feet/metres), **habitat ground**, and **recommended bait**. Pressing `B` (`Y` tap) again recalls him immediately.
- **Enhanced Scout Reports:** Cooking **[Herbal Catfish Stew](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** lets Bot name the **two likeliest species** in every scout report for six game hours. Cooking **[Glacial Smoked Trout](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** extends his scout range by `25%` outside snow mist.
- **Daily Favorable-Water Marks:** Up to once per game day (plus one bonus mark if you eat **Smoky Bass Tacos**), Bot marks nearby water (`≤ 300 m`) currently favored by weather or a Lake Day on your chart for two game hours.
- **Dream Leads During Catnaps (`Z`):** Taking your first catnap (`2` game hours) in a `6`-hour Rested window can inspire a **Bot's Dream** habitat note under *What we heard* for a local species you haven't caught yet on that water.
- **Accessible Captions:** Every shell's brass chime, ribbit-click, squeak, sub tick, and glass bell carries its own text caption.

---

## Stamped Name Generator

When a new save is created, Bot's name is deterministically drawn from a private SHA-256 fork of the save seed (`41` periodic-element prefixes × numbers `100–999` = **`36,900`** possible names):

> `Hydrogen`, `Helium`, `Lithium`, `Beryllium`, `Boron`, `Carbon`, `Nitrogen`, `Oxygen`, `Fluorine`, `Neon`, `Sodium`, `Magnesium`, `Aluminum`, `Silicon`, `Phosphorus`, `Sulfur`, `Chlorine`, `Argon`, `Potassium`, `Calcium`, `Titanium`, `Chromium`, `Manganese`, `Iron`, `Cobalt`, `Nickel`, `Copper`, `Zinc`, `Arsenic`, `Selenium`, `Bromine`, `Krypton`, `Silver`, `Tin`, `Iodine`, `Xenon`, `Platinum`, `Gold`, `Mercury`, `Lead`, `Uranium`

---

## Bot Shells

Swap shells for **free** anytime while docked at a landing (**Landing → Bot Tab**). Changing shells never resets Bot's name, saved notes, scouting progress, wool collar, or owned tools—and **any tool you own works regardless of which shell Bot is wearing!**

| Shell ID | Shell Name | Unlocked By | Unlocks Tool | Palette (Body · Trim · Secondary) | Chime Caption |
| --- | --- | --- | --- | --- | --- |
| `tin` | **Classic Tin Deckhand** | Starting shell | **Sonar Grid** | `#C7D1D6` · `#A3632B` · `#2E3D45` | *“Bot's tin triangle rings softly.”* |
| `frog` | **Frog Bot** | Completing **[Chapter 1](../quests/story-walkthrough.md#chapter-1)** | **Reed Anchor** | `#408F4F` · `#B88238` · `#BDD17D` | *“Bot gives a wooden ribbit-click.”* |
| `duck` | **Rubber Duck Bot** | Completing **[Chapter 2](../quests/story-walkthrough.md#chapter-2)** | **Wave Chime** | `#FAC41F` · `#ED6312` · `#B37836` | *“Bot's duck shell gives a soft squeak.”* |
| `sub` | **Clockwork Copper Sub** | Completing **[Chapter 3](../quests/story-walkthrough.md#chapter-3)** | **Thermocline Scanner** | `#AB5C30` · `#D69E4D` · `#2E7D8F` | *“Bot's sub gives a bubbly tick.”* |
| `astral` | **Astral Starlight Bot** | Completing **[Chapter 5](../quests/story-walkthrough.md#chapter-5)** | **Zero-G Winch** | `#6B40AD` · `#33B8B3` · `#ADEBDB` | *“Bot's glass bell shimmers.”* |

*Visual Note:* **Astral Starlight Bot** softly glows after dark, and enabling **Reduced Motion** in Settings stills decorative joint sway.

---

## Bot Tools

Earning a shell permanently unlocks its matching tool for purchase in the landing's **Bot** tab (and two tools are gifted **for free** during the main story so you never hit a paywall!).

| Tool ID | Tool Name | Price & Story Grant | Prerequisite | Exact In-Game Effect |
| --- | --- | --- | --- | --- |
| `sonar_grid` | **Sonar Grid** | `$150` | Classic Tin + **Depth Finder ($95)** | Overlays bathymetric depth contours directly onto your chart (`Tab` / `Back`). |
| `reed_anchor` | **Reed Anchor** | `$120` (**Free** in Ch. 1 Step 2) | Frog Bot (or Chapter 1) | Allows setting trotlines inside dense **`reeds`** zones (Little Briar's Reed Passage & Starlight Nebula's Light-Reeds). |
| `wave_chime` | **Wave Chime** | `$180` | Rubber Duck Bot (Ch. 2) | Press **`G`** (gamepad **`LB`**) while slow (`< 0.5 m/s`) within `30 m` of a set line: boosts **`surface`**-tagged species bite rates by **`1.6×`** for `60` game minutes (`120`-min cooldown). |
| `thermo_scanner` | **Thermocline Scanner** | `$260` (**Free** in Ch. 3 Step 1) | Clockwork Copper Sub (or Ch. 3) | Displays live **`Cold layer X m`** readout on your HUD on Flathead Alpine & Crater Caldera so you can set lines inside the `6.0 m` cold band (`1.0×` vs `0.35×` for `cold` species). |
| `zero_g_winch` | **Zero-G Winch** | `$400` | Astral Starlight Bot (Ch. 5) | Prevents trotlines from drifting in Starlight Nebula **`current`** lanes, boosts **`current`**-tagged species by **`1.2×`**, gates **[The Nebula Weaver](../legendaries/nebula_weaver.md)**, and adds a floating-line flourish to Legendary hauls. |

---

## The Wool Collar Arc

Bot cares more about the red wool collar Grandmother Whiskers knits him than any gadget aboard. Its state advances through five story beats and renders across all five shells (you can toggle **Collar visibility** in Settings anytime without affecting story continuity):

| Stage ID | Collar State | Story Moment |
| --- | --- | --- |
| `none` | **Not received** | Start of a new morning before Chapter 1 is completed. |
| `received` | **Wool collar** | **Chapter 1 Complete:** Grandmother Whiskers knits Bot a snug wool collar after charting the Reed Passage. |
| `loose` | **Loose loop** | **Chapter 3 Complete:** High mountain winds on Flathead Alpine stretch the wool into a loose loop. |
| `retied` | **Adjustable knot** | **Chapter 4 Survey Marker (`story_c4_knot`):** Bot asks you to help pick an adjustable knot—**Square knot** (`square`), **Bow** (`bow`), or **Sailor's hitch** (`sailors_hitch`). You can also adjust it at a landing while loose. |
| `favorite` | **Still my favorite** | **Chapter 5 Ending (`end_03`):** Back at Briar Landing, Bot touches his retied collar: *“Different knot. Still my favorite.”* |

**Selectable Chapter 4 Knots:** **Square knot** (`square`) · **Bow** (`bow`) · **Sailor's hitch** (`sailors_hitch`)
