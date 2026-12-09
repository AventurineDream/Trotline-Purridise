[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

[← Flathead Alpine Lake](flathead.md) · **[Five Waters Atlas](README.md)** · [Starlight Nebula Lagoon →](nebula.md)

# Crater Caldera

*A deep cobalt caldera with sheer volcanic walls, an obsidian cinder isle, steaming fumarole springs, and a sky-mirror surface.*

**Crater Caldera** opens after completing **Chapter 3** on Flathead Alpine Lake. Inspired by Oregon's high volcanic calderas (procedurally generated; a natural caldera lake rather than a dammed reservoir), its indigo-cobalt basin plunges to `197 ft (60 m)` around an obsidian cinder island. Morning fog banks roll across the water—each secretly named by host **Sora the Obsidian** at **Caldera Rim Dock**—while warm mineral springs bubble along the vents and clear nights turn the still surface into a mirror of the stars.

## Water Profile

| Attribute | Details |
| --- | --- |
| **Lake ID** | `crater` |
| **Region / Setting** | A quiet volcanic caldera |
| **Landing Hub** | **Caldera Rim Dock** |
| **Landing Host** | **[Sora the Obsidian](../characters/README.md#sora-the-obsidian)** |
| **How to Unlock** | Completing **Chapter 3** of *[The Book of Five Waters](../quests/story-walkthrough.md)* |
| **Arrival Caption** | *“Huckleberry knows a cat with a truck.”* |
| **Standard Species** | `34` catchable (`34` exclusive to Crater Caldera) |
| **Legendaries** | **[L09 The Obsidian Gar](../legendaries/obsidian_gar.md)** (caught), **[L10 The Caldera Fire-Lizard](../legendaries/caldera_fire_lizard.md)** (caught) |
| **Resident Neighbors** | `1` Host + `7` Day Encounters + `2` Night Encounter(s) |
| **Host Specialty Ingredient** | **Mineral salt** ($10) (+ **Kibble Tin** $3) |
| **Host Taught Dishes** | **Cobalt Mineral Broth** (Ch. 4), **Ember Hotpot** (Ch. 4) |
| **Specialty Shop Baits** | **Trout roe** ($15/doz), **Ember grubs** ($15/doz) |
| **Landing-Exclusive Boats** | None (sells all unlocked universal fleet models) |
| **Weekly Lake Days** | **Warm Springs** (Tuesday), **Fog Lift** (Friday) |
| **Sunday Cookout** | Sundays `5:00 PM – 8:00 PM (17:00–20:00)` on the landing piers |
| **Map Palette** | Water `#0B1752` · Shore `#3D3D4D` |

---

## Signature Mechanics & Fishing Tips

- **Deep Caldera Thermocline:** Like Flathead, Crater has a cold thermocline layer for `cold`-tagged fish, centered deeper in the caldera: `d(h) = 18.0 + 4.0 * sin(2π(h - 15)/24) + Δweather` (`+1.5 m` in Fog, `-1.0 m` in Clear sky; clamped between `3.0 m` and `48.0 m`), spanning a `6.0 m` band (`[d, d + 6.0 m]`).
- **Warm Springs (`springs`) & Ember Grubs:** Crater introduces the `springs` habitat zone—geothermal vents teeming with specialty volcanic species—and stocks **Ember Grubs ($15/doz)** alongside **Trout Roe ($15/doz)** at Caldera Rim Dock.
- **Caldera Fog & Visibility:** Dense morning `fog` boosts fog-loving endemics (`Mistfin Dace`, `Fog Mudminnow` at `1.4×`) and gates **The Caldera Fire-Lizard**. Cooking **Cobalt Mineral Broth** thins fog within `150 m` of your boat for six game hours.

---

## Habitat Zones & Soundings

| Canonical Zone | Local Chart Name | Soundings / Typical Depth | Top Local Species & Notes |
| --- | --- | --- | --- |
| `landing` | **Caldera Rim Dock** | Dockside slip & service marina | Main service slip, shop, kitchen, Boat & Lakes travel menu (`E` / `A`). No lines set inside the slip. |
| `flats` | **Pumice shelf** | 3.0–49.2 ft (0.9–15 m) | [Ash minnow](../fish/species/ash_minnow.md), [Klamath smallscale sucker](../fish/species/klamath_smallscale_sucker.md), [Pumice skipper](../fish/species/pumice_skipper.md), [Tui chub](../fish/species/tui_chub.md) |
| `lilies` | **Moss gardens** | 3.0–32.8 ft (0.9–10 m) | [Blue chub](../fish/species/blue_chub.md), [Mistfin dace](../fish/species/mistfin_dace.md), [Oregon chub](../fish/species/oregon_chub.md) |
| `cypress` | **Drowned pines** | 3.0–39.4 ft (0.9–12 m) | [Coastal cutthroat trout](../fish/species/coastal_cutthroat.md), [Fog mudminnow](../fish/species/fog_mudminnow.md), [Snagtooth pike](../fish/species/snagtooth_pike.md), [Umpqua pikeminnow](../fish/species/umpqua_pikeminnow.md) |
| `rocks` | **Obsidian cliffs (cinder isle)** | 3.0–82.0 ft (0.9–25 m) | [Basalt bass](../fish/species/basalt_bass.md), [Chiselmouth](../fish/species/chiselmouth.md), [Obsidian darter](../fish/species/obsidian_darter.md), [Prickly sculpin](../fish/species/prickly_sculpin.md) (+1 more) |
| `deep` | **Cobalt deep** | 6.6–196.9 ft (2–60 m) | [Chinook salmon](../fish/species/chinook.md), [Cobalt cisco](../fish/species/cobalt_cisco.md), [Indigo eelpout](../fish/species/indigo_eelpout.md), [Lahontan cutthroat trout](../fish/species/lahontan_cutthroat.md) (+1 more) |
| `open` | **Caldera open** | 3.3–196.9 ft (1–60 m) | [Coho salmon](../fish/species/coho.md), [Glasswing trout](../fish/species/glasswing_trout.md) |
| `springs` | **Thermal springs** | 3.0–131.2 ft (0.9–40 m) | [Alvord chub](../fish/species/alvord_chub.md), [Cinder sculpin](../fish/species/cinder_sculpin.md), [Ember char](../fish/species/ember_char.md), [Fumarole perch](../fish/species/fumarole_perch.md) (+7 more) |

### Thermocline Cold-Layer Schedule (`cold` Species Guide)

On Crater Caldera, the top of the `6 m` (`19.7 ft`) cold band follows `d(h) = 18 + 4 * sin(2π(h - 15)/24) + Δweather`:

| Clock Time | **Clear** Band (`1.0×`) | **Fair** Band (`1.0×`) | **Fog** Band (`1.0×`) |
| --- | --- | --- | --- |
| `06:00 AM (Dawn)` | 46.6–66.3 ft (14.2–20.2 m) | 49.9–69.6 ft (15.2–21.2 m) | 54.8–74.5 ft (16.7–22.7 m) |
| `09:00 AM (Morning)` | 42.7–62.3 ft (13–19 m) | 45.9–65.6 ft (14–20 m) | 50.9–70.5 ft (15.5–21.5 m) |
| `03:00 PM (Afternoon)` | 55.8–75.5 ft (17–23 m) | 59.1–78.7 ft (18–24 m) | 64.0–83.7 ft (19.5–25.5 m) |
| `09:00 PM (Evening Peak)` | 68.9–88.6 ft (21–27 m) | 72.2–91.9 ft (22–28 m) | 77.1–96.8 ft (23.5–29.5 m) |
| `03:00 AM (Pre-Dawn Shallowest)` | 55.8–75.5 ft (17–23 m) | 59.1–78.7 ft (18–24 m) | 64.0–83.7 ft (19.5–25.5 m) |

### Charted Areas & Story Waypoints

<details>
<summary><strong>Reveal Named Quest Places & Coordinates (Story / Legendary Spoilers)</strong></summary>

| Place ID | Name | Kind | Coordinates & Radius | Purpose |
| --- | --- | --- | --- | --- |
| `crater:safe_cove_1` | **Safe cove 1** | Named Area | `(-414, -108)`, `r = 35 m` | Chapter 4 sheltered cove for waiting out Crater fog |
| `crater:safe_cove_2` | **Safe cove 2** | Named Area | `(312, 174)`, `r = 35 m` | Chapter 4 sheltered cove for waiting out Crater fog |
| `crater:safe_cove_3` | **Safe cove 3** | Named Area | `(-48, -324)`, `r = 35 m` | Chapter 4 sheltered cove for waiting out Crater fog |
| `crater:survey_marker` | **Survey marker** | Waypoint | `(60, 252)`, `r = 25 m` | Chapter 4 Sora's orange survey spar & Bot's collar-knot moment |

</details>

---

## Weekly Lake Days & Weather Windows

| Weekday | Lake Day | Active Band | Multiplier | Boosted Fish & Zones | Weather / Visual Bias |
| --- | --- | --- | ---: | --- | --- |
| **Tuesday** | **Warm Springs** | Any Hour (All Day & Night) | `1.3×` | Redband trout, Speckled dace, Alvord chub, Ember char, Cinder sculpin, Fumarole perch, Sulfur shiner, Lava-belly sunfish, Geyser goby, Steam carp, Vent catfish | Standard forecast |
| **Friday** | **Fog Lift** | Dawn (05:00–08:00) | `1.4×` | Mistfin dace, Fog mudminnow | 06:00 Fog → 07:00 Clear |

**Daily Forecast Weather Reservations** (guaranteed rare-weather opportunities seeded into every day's plan):

- `00:00–04:00`: reserves `fog` so weather-dependent species and Watch Cards never starve.
- `16:00–20:00`: reserves `clear` so weather-dependent species and Watch Cards never starve.

---

## Regional Fish Roster

**34 standard species** swim in Crater Caldera. `★` marks species found **exclusively** in this water.

| # | Species | Folk Name | Local Rate | Weight | $/lb | Time | Depth | Best Local Zone | Best Bait | ✦ Shiny |
| ---: | --- | --- | ---: | --- | ---: | --- | --- | --- | --- | --- |
| `#077` | **[Redband trout](../fish/species/redband_trout.md)** ★ | *Ember-Stripe* | `0.0220` | 0.5 lb – 6.0 lb | $9.75 | Day | 3–39 ft | Thermal springs | Nightcrawlers | `#E0667A` Dawn Rose |
| `#078` | **[Coastal cutthroat trout](../fish/species/coastal_cutthroat.md)** ★ | *Rain-Throat* | `0.0080` | 0.5 lb – 4.0 lb | $10.53 | Dawn | 3–33 ft | Drowned pines | Nightcrawlers | `#F2AD30` Golden |
| `#079` | **[Lahontan cutthroat trout](../fish/species/lahontan_cutthroat.md)** ★ | *Desert King* | `0.0007` | 2.0 lb – 20.0 lb | Protected | Dawn | 7–66 ft | Cobalt deep | Live minnows | `#6BABE8` Starry |
| `#080` | **[Chinook salmon](../fish/species/chinook.md)** ★ | *King's Supper* | `0.0005` | 5.0 lb – 40.0 lb | $12.09 | Dawn | 33–131 ft | Cobalt deep | Trout roe | `#F2AD30` Golden |
| `#081` | **[Coho salmon](../fish/species/coho.md)** ★ | *Silver-Side* | `0.0070` | 3.0 lb – 15.0 lb | $11.31 | Dawn | 20–98 ft | Caldera open | Trout roe | `#E0667A` Dawn Rose |
| `#082` | **[Tui chub](../fish/species/tui_chub.md)** ★ | *Button-Belly* | `0.0400` | 0.1 lb – 1.0 lb | $3.51 | Day | 3–33 ft | Pumice shelf | Nightcrawlers | `#F2AD30` Golden |
| `#083` | **[Speckled dace](../fish/species/speckled_dace.md)** ★ | *Freckle* | `0.0350` | 0.01 lb – 0.05 lb | $3.12 | Day | 1–10 ft | Thermal springs | Nightcrawlers | `#6BABE8` Starry |
| `#084` | **[Oregon chub](../fish/species/oregon_chub.md)** ★ | *Moss Pip* | `0.0120` | 0.01 lb – 0.04 lb | $4.29 | Day | 1–10 ft | Moss gardens | Nightcrawlers | `#2EC7BA` Bioluminescent Glow |
| `#085` | **[Klamath smallscale sucker](../fish/species/klamath_smallscale_sucker.md)** ★ | *Soft-Mouth* | `0.0160` | 1.0 lb – 5.0 lb | $3.32 | Day | 7–49 ft | Pumice shelf | Nightcrawlers | `#E8C4A6` Albino |
| `#086` | **[Blue chub](../fish/species/blue_chub.md)** ★ | *Bluebell* | `0.0300` | 0.2 lb – 1.5 lb | $3.71 | Day | 3–26 ft | Moss gardens | Nightcrawlers | `#2EC7BA` Bioluminescent Glow |
| `#087` | **[Prickly sculpin](../fish/species/prickly_sculpin.md)** ★ | *Pincushion* | `0.0140` | 0.02 lb – 0.15 lb | $3.51 | Night | 7–82 ft | Obsidian cliffs (cinder isle) | Nightcrawlers | `#454F70` Midnight Ink |
| `#088` | **[Umpqua pikeminnow](../fish/species/umpqua_pikeminnow.md)** ★ | *River Wolf* | `0.0100` | 1.0 lb – 6.0 lb | $4.29 | Dusk | 7–39 ft | Drowned pines | Live minnows | `#6BABE8` Starry |
| `#089` | **[Chiselmouth](../fish/species/chiselmouth.md)** ★ | *Scraper* | `0.0300` | 0.2 lb – 1.5 lb | $3.12 | Day | 2–20 ft | Obsidian cliffs (cinder isle) | Nightcrawlers | `#F2AD30` Golden |
| `#090` | **[Alvord chub](../fish/species/alvord_chub.md)** ★ | *Dust Pip* | `0.0004` | 0.02 lb – 0.1 lb | $7.80 | Day | 2–13 ft | Thermal springs | Ember grubs | `#2EC7BA` Bioluminescent Glow |
| `#091` | **[Cobalt cisco](../fish/species/cobalt_cisco.md)** ★ | *Blue Ghost* | `0.0180` | 0.3 lb – 2.0 lb | $6.24 | Dawn | 49–197 ft | Cobalt deep | Trout roe | `#2EC7BA` Bioluminescent Glow |
| `#092` | **[Obsidian darter](../fish/species/obsidian_darter.md)** ★ | *Glass Bead* | `0.0090` | 0.01 lb – 0.05 lb | $6.83 | Day | 3–33 ft | Obsidian cliffs (cinder isle) | Ember grubs | `#6BABE8` Starry |
| `#093` | **[Ember char](../fish/species/ember_char.md)** ★ | *Coal-Belly* | `0.0004` | 1.0 lb – 9.0 lb | $14.43 | Dusk | 13–98 ft | Thermal springs | Ember grubs | `#2EC7BA` Bioluminescent Glow |
| `#094` | **[Ash minnow](../fish/species/ash_minnow.md)** ★ | *Smudge* | `0.0450` | 0.01 lb – 0.04 lb | $2.73 | Day | 1–13 ft | Pumice shelf | Nightcrawlers | `#E8C4A6` Albino |
| `#095` | **[Cinder sculpin](../fish/species/cinder_sculpin.md)** ★ | *Hot-Rock* | `0.0100` | 0.05 lb – 0.25 lb | $5.46 | Night | 7–66 ft | Thermal springs | Ember grubs | `#454F70` Midnight Ink |
| `#096` | **[Pumice skipper](../fish/species/pumice_skipper.md)** ★ | *Bobber-Fish* | `0.0250` | 0.1 lb – 0.6 lb | $4.68 | Day | 0–7 ft | Pumice shelf | Dough balls | `#F2AD30` Golden |
| `#097` | **[Fumarole perch](../fish/species/fumarole_perch.md)** ★ | *Steam-Stripe* | `0.0200` | 0.2 lb – 1.6 lb | $7.41 | Day | 3–26 ft | Thermal springs | Nightcrawlers | `#E0667A` Dawn Rose |
| `#098` | **[Sulfur shiner](../fish/species/sulfur_shiner.md)** ★ | *Yellow Spark* | `0.0350` | 0.02 lb – 0.1 lb | $3.32 | Day | 2–16 ft | Thermal springs | Nightcrawlers | `#F2AD30` Golden |
| `#099` | **[Basalt bass](../fish/species/basalt_bass.md)** ★ | *Black Brick* | `0.0070` | 1.0 lb – 7.0 lb | $10.14 | Dawn | 7–39 ft | Obsidian cliffs (cinder isle) | Crawfish | `#6BABE8` Starry |
| `#100` | **[Glasswing trout](../fish/species/glasswing_trout.md)** ★ | *Window-Fin* | `0.0003` | 1.0 lb – 6.0 lb | $15.21 | Day | 7–66 ft | Caldera open | Trout roe | `#2EC7BA` Bioluminescent Glow |
| `#101` | **[Mistfin dace](../fish/species/mistfin_dace.md)** ★ | *Fog-Flicker* | `0.0100` | 0.02 lb – 0.08 lb | $5.07 | Dawn | 2–13 ft | Moss gardens | Nightcrawlers | `#6BABE8` Starry |
| `#102` | **[Lava-belly sunfish](../fish/species/lava_belly_sunfish.md)** ★ | *Hot Penny* | `0.0250` | 0.2 lb – 1.4 lb | $5.66 | Day | 2–16 ft | Thermal springs | Nightcrawlers | `#E0667A` Dawn Rose |
| `#103` | **[Geyser goby](../fish/species/geyser_goby.md)** ★ | *Hiccup* | `0.0100` | 0.02 lb – 0.12 lb | $5.27 | Night | 2–20 ft | Thermal springs | Ember grubs | `#2EC7BA` Bioluminescent Glow |
| `#104` | **[Moonpool whitefish](../fish/species/moonpool_whitefish.md)** ★ | *Night-Lamp* | `0.0090` | 1.0 lb – 6.0 lb | $8.97 | Night | 33–164 ft | Cobalt deep | Trout roe | `#2EC7BA` Bioluminescent Glow |
| `#105` | **[Snagtooth pike](../fish/species/snagtooth_pike.md)** ★ | *Old Crook-Jaw* | `0.0060` | 3.0 lb – 20.0 lb | $8.58 | Dusk | 3–26 ft | Drowned pines | Live minnows | `#F2AD30` Golden |
| `#106` | **[Fog mudminnow](../fish/species/fog_mudminnow.md)** ★ | *Hide-Away* | `0.0120` | 0.01 lb – 0.04 lb | $4.10 | Dawn | 1–10 ft | Drowned pines | Nightcrawlers | `#454F70` Midnight Ink |
| `#107` | **[Indigo eelpout](../fish/species/indigo_eelpout.md)** ★ | *Velvet Rope* | `0.0006` | 2.0 lb – 14.0 lb | $10.92 | Night | 66–197 ft | Cobalt deep | Cut shad | `#6BABE8` Starry |
| `#108` | **[Steam carp](../fish/species/steam_carp.md)** ★ | *Kettle-Lips* | `0.0250` | 2.0 lb – 16.0 lb | $2.73 | Day | 3–20 ft | Thermal springs | Dough balls | `#F2AD30` Golden |
| `#109` | **[Rimrock bullhead](../fish/species/rimrock_bullhead.md)** ★ | *Pebble-Whisker* | `0.0220` | 0.3 lb – 2.5 lb | $5.07 | Night | 3–33 ft | Obsidian cliffs (cinder isle) | Chicken liver | `#E8C4A6` Albino |
| `#110` | **[Vent catfish](../fish/species/vent_catfish.md)** ★ | *Warm-Whiskers* | `0.0080` | 2.0 lb – 25.0 lb | $8.19 | Night | 26–131 ft | Thermal springs | Chicken liver | `#2EC7BA` Bioluminescent Glow |

---

## Local Legendaries

| # | Legendary | Kind | Nominal Weight | Clue Teller |
| ---: | --- | --- | ---: | --- |
| `L09` | **[The Obsidian Gar](../legendaries/obsidian_gar.md)** | Caught | 48 lb | **Ignis** |
| `L10` | **[The Caldera Fire-Lizard](../legendaries/caldera_fire_lizard.md)** | Caught | 30 lb | **Nyx** |

<details>
<summary><strong>Reveal Crater Caldera Legendary Catch & Sighting Conditions (Spoilers)</strong></summary>

- **[The Obsidian Gar](../legendaries/obsidian_gar.md):** Obsidian cliffs (cinder isle) · `16:00–20:00` · Weather: clear · Bait: **Mineral Shad** · Gate: *Chapter 4 complete*
- **[The Caldera Fire-Lizard](../legendaries/caldera_fire_lizard.md):** Thermal springs · `00:00–04:00` · Weather: fog · Bait: **Ember Grub Dumpling** · Gate: *Heard Mist's poem*

</details>

---

## Resident Cat Neighbors & Schedules

Each game day (`06:00` to `06:00`), **Sora the Obsidian** tends **Caldera Rim Dock** permanently, while `3` of the `7` Day cats rotate onto the water (`06:00–20:00`, seeded round-robin so every neighbor appears at least once every 3 days) and `1` Night cat watches from `20:00–04:00`. Any cat needed for an active `talk_to` step or ready quest turn-in is automatically pinned onto the water! On **Sundays from 5:00 PM to 8:00 PM (`17:00–20:00`)**, the entire cast gathers on the landing piers for the weekly cookout.

| Cat | Role & Schedule | Anchor Zone | Watercraft | Quests & Clues |
| --- | --- | --- | --- | --- |
| **[Sora the Obsidian](../characters/README.md#sora-the-obsidian)** | Permanent Host (Landing) | Caldera Rim Dock | Landing Pier | [Fog Names](../quests/side-quests.md#fog-names) |
| **[Ignis](../characters/README.md#ignis)** | Day Pool (`06:00–20:00`) | Obsidian cliffs (cinder isle) | Deep-V Bass Skiff | [Glass Shore](../quests/side-quests.md#glass-shore) · [Black Glass](../quests/side-quests.md#black-glass) · *Clue: The Obsidian Gar* |
| **[Ashby](../characters/README.md#ashby)** | Day Pool (`06:00–20:00`) | Pumice shelf | Lake Houseboat | [Fog Cocoa](../quests/side-quests.md#fog-cocoa) · [Mineral Cup](../quests/side-quests.md#mineral-cup) |
| **[Basalt Bea](../characters/README.md#basalt-bea)** | Day Pool (`06:00–20:00`) | Basalt | Classic Wooden Dory | [Pumice Float](../quests/side-quests.md#pumice-float) · [Stone Tour](../quests/side-quests.md#stone-tour) |
| **[Ember](../characters/README.md#ember)** | Day Pool (`06:00–20:00`) | Caldera open | River Runner Skiff | [Lookout Loop](../quests/side-quests.md#lookout-loop) · [All Clear](../quests/side-quests.md#all-clear) |
| **[Mist](../characters/README.md#mist)** | Day Pool (`06:00–20:00`) | Drowned pines | Reed Dugout | [The Poem](../quests/side-quests.md#the-poem) · [Hide-Away](../quests/side-quests.md#hide-away) |
| **[Juno](../characters/README.md#juno)** | Day Pool (`06:00–20:00`) | Star Water | Triple-Hull Party Barge | [Clear Water](../quests/side-quests.md#clear-water) · [I Told You So](../quests/side-quests.md#i-told-you-so) |
| **[Tamsin](../characters/README.md#tamsin)** | Day Pool (`06:00–20:00`) | Cobalt deep | Birch Bark Skiff | [Clear Keepers](../quests/side-quests.md#clear-keepers) · [Clear Count](../quests/side-quests.md#clear-count) |
| **[Nyx](../characters/README.md#nyx)** | Night Pool (`20:00–04:00`) | Thermal springs | Wooden Tug-Skiff | [Warm Water](../quests/side-quests.md#warm-water) · [The Old Bather](../quests/side-quests.md#the-old-bather) · *Clue: The Caldera Fire-Lizard* |
| **[Fumi](../characters/README.md#fumi)** | Night Pool (`20:00–04:00`) | Moss gardens | Flat-Bottom Skiff | [Moss Lanterns](../quests/side-quests.md#moss-lanterns) · [Night Friends](../quests/side-quests.md#night-friends) |

**Visiting Travelers:**
- **[Postmaster Pounce](../characters/README.md#postmaster-pounce):** Visits one unlocked lake per day (`08:00–16:00`) at the mail mooring, delivering Friend letters.
- **[Tinker Thistle](../characters/README.md#tinker-thistle):** Moors at your active lake every **Saturday (`10:00–18:00`)** with hull paints, trims, and jokes.

---

## Local Kitchen, Recipe Baits & Fleet

- **Host Pantry Specialty:** **Mineral salt** (`$10`, max `20` in pantry) sold by **Sora the Obsidian**.
- **Chapter 4 Dish:** **[Cobalt Mineral Broth](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× fillet` fish + `1× Mineral salt`) — Fog thins within 150 metres of the boat for six game hours.
- **Chapter 4 Dish:** **[Ember Hotpot](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× hearty` fish + `1× Mineral salt`) — Empty hooks keep their bait on the next three line checks.
- **Local Recipe Bait:** **[Mineral Shad](../equipment/baits-and-kitchen.md#recipe-baits)** (`Cut shad + Ember grubs + Mineral salt` → `12` pieces), taught by **Ignis**.
- **Local Recipe Bait:** **[Ember Grub Dumpling](../equipment/baits-and-kitchen.md#recipe-baits)** (`Ember grubs + Dough balls + Mineral salt` → `12` pieces), taught by **Nyx**.

---

## Crater Caldera Loading-Card Quips

- *“Sora is sweeping cinders off the rim dock...”*
- *“The thermal springs are breathing steam...”*
- *“Drifting over the pumice shelf...”*
- *“The moss gardens are soft and green today...”*
- *“Gliding quietly past the drowned pines...”*
- *“Peering into the cobalt deep...”*
- *“The cinder isle glints like black glass...”*
- *“Waiting for the caldera sky to clear...”*
- *“Warm water, cool rim, sleepy cat...”*
- *“Something warm is basking near the springs...”*
- *“Counting stars along the caldera rim...”*
- *“The obsidian cliffs remember every ripple...”*

---

[← Flathead Alpine Lake](flathead.md) · **[Five Waters Atlas](README.md)** · [Starlight Nebula Lagoon →](nebula.md)
