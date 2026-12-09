[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

[← Atlas of the Five Waters](README.md) · **[Five Waters Atlas](README.md)** · [Cedar Creek Lake →](cedar.md)

# Little Briar

*A sheltered woodland lake of cypress knees, lily coves, warm morning mist, and hidden reed channels.*

**Little Briar** is where every Skipper's journey begins. Tucked inside a dense procedural woodland, Briar Landing's planked promenade, finger piers, and lantern-lit service slip look out over calm coves where dragonflies work the sunny margins by day and fireflies pulse after dusk. **Grandmother Whiskers** keeps the kettle warm at Briar Landing and entrusts you with the landing's inherited **Fishypedia**.

## Water Profile

| Attribute | Details |
| --- | --- |
| **Lake ID** | `briar` |
| **Region / Setting** | A quiet woodland lake |
| **Landing Hub** | **Briar Landing** |
| **Landing Host** | **[Grandmother Whiskers](../characters/README.md#grandmother-whiskers)** |
| **How to Unlock** | Open from the start of a new game |
| **Arrival Caption** | *“The boat rides the trailer back to Briar Landing.”* |
| **Standard Species** | `36` catchable (`6` exclusive to Little Briar) |
| **Legendaries** | **[L01 Old Lantern](../legendaries/old_lantern.md)** (caught), **[L02 The Lily Queen](../legendaries/lily_queen.md)** (caught) |
| **Resident Neighbors** | `1` Host + `7` Day Encounters + `1` Night Encounter(s) |
| **Host Specialty Ingredient** | **Briar herbs** ($4) (+ **Kibble Tin** $3) |
| **Host Taught Dishes** | **Herbal Catfish Stew** (Ch. 1), **Sunny Pan Fritters** (Ch. 1) |
| **Specialty Shop Baits** | Stocks the 6 core baits (Nightcrawlers, Chicken Liver, Cut Shad, Live Minnows, Crawfish, Dough Balls) |
| **Landing-Exclusive Boats** | None (sells all unlocked universal fleet models) |
| **Weekly Lake Days** | **Mayfly Morning** (Tuesday), **Firefly Night** (Friday) |
| **Sunday Cookout** | Sundays `5:00 PM – 8:00 PM (17:00–20:00)` on the landing piers |
| **Map Palette** | Water `#092429` · Shore `#24331F` |

---

## Signature Mechanics & Fishing Tips

- **The Reed Passage (`reeds`):** A real, dense reed bed along the western margin with three openings marked by Pip & Pebble's pennant stakes. Boats entering `reeds` slow to a gentle `0.6 m/s` crawl. Setting a trotline inside the reeds requires **[Frog Bot's Reed Anchor](../characters/bot.md#bot-tools)** (granted during Chapter 1, or $120) or the **Reed Skiff Dugout** (`reed_dugout`). Completing Chapter 1 permanently charts the Reed Passage on your map.
- **Prologue First-Bite Nudge:** On a brand-new morning during the Prologue, hook bite rates receive an `8.0×` boost until your very first fish is hooked so you never wait long for your first cork flag.
- **Classic Panfish, Catfish & Gar Fishery:** Home to all 36 foundational species—including six Briar specialties absent from Cedar Creek (`Smallmouth Bass`, `Striped Bass`, `Brown Bullhead`, `Blue Sucker`, `Black Buffalo`, and `Chain Pickerel`).

---

## Habitat Zones & Soundings

| Canonical Zone | Local Chart Name | Soundings / Typical Depth | Top Local Species & Notes |
| --- | --- | --- | --- |
| `landing` | **Briar Landing** | Dockside slip & service marina | Main service slip, shop, kitchen, Boat & Lakes travel menu (`E` / `A`). No lines set inside the slip. |
| `inlet` | **Creek inlet** | 2.6–11.5 ft (0.8–3.5 m) | [Black bullhead](../fish/species/black_bullhead.md), [Brown bullhead](../fish/species/brown_bullhead.md), [Channel catfish](../fish/species/channel.md) |
| `flats` | **North flats** | 1.6–9.2 ft (0.5–2.8 m) | [Bluegill](../fish/species/bluegill.md), [Yellow bullhead](../fish/species/bullhead.md), [Common carp](../fish/species/carp.md), [Golden shiner](../fish/species/golden_shiner.md) (+4 more) |
| `lilies` | **Lily cove** | 1.3–7.9 ft (0.4–2.4 m) | [Chain pickerel](../fish/species/chain_pickerel.md), [Black crappie](../fish/species/crappie.md), [Largemouth bass](../fish/species/largemouth.md), [Warmouth](../fish/species/warmouth.md) (+1 more) |
| `cypress` | **Cypress shore** | 2.3–11.8 ft (0.7–3.6 m) | [Alligator gar](../fish/species/alligator_gar.md), [Bowfin](../fish/species/bowfin.md), [Longnose gar](../fish/species/gar.md), [Shortnose gar](../fish/species/shortnose_gar.md) (+1 more) |
| `rocks` | **South rocks** | 3.9–17.1 ft (1.2–5.2 m) | [Flathead catfish](../fish/species/flathead.md), [Smallmouth bass](../fish/species/smallmouth.md), [Spotted bass](../fish/species/spotted_bass.md) |
| `deep` | **Deep hole** | 13.1–31.2 ft (4–9.5 m) | [Bigmouth buffalo](../fish/species/bigmouth_buffalo.md), [Black buffalo](../fish/species/black_buffalo.md), [Blue catfish](../fish/species/blue.md), [Blue sucker](../fish/species/blue_sucker.md) (+6 more) |
| `open` | **Open water** | 7.2–21.3 ft (2.2–6.5 m) | [Gizzard shad](../fish/species/gizzard_shad.md), [Threadfin shad](../fish/species/threadfin_shad.md) |
| `reeds` | **Reed Passage** | 1.6–7.2 ft (0.5–2.2 m) | Mixed cruising species *(Requires Reed Anchor or Reed Skiff Dugout)* |

### Charted Areas & Story Waypoints

<details>
<summary><strong>Reveal Named Quest Places & Coordinates (Story / Legendary Spoilers)</strong></summary>

| Place ID | Name | Kind | Coordinates & Radius | Purpose |
| --- | --- | --- | --- | --- |
| `briar:landing_edge` | **Landing edge** | Named Area | `(-435.789, 107.381)`, `r = 50–150 m` | Prologue first trotline zone & **Old Lantern** night fishing area |
| `briar:reed_edge_1` | **Reed edge 1** | Waypoint | `(-342, -92)`, `r = 25 m` | Chapter 1 pennant stake along Pip & Pebble's Reed Passage |
| `briar:reed_edge_2` | **Reed edge 2** | Waypoint | `(-324, 10)`, `r = 25 m` | Chapter 1 pennant stake along Pip & Pebble's Reed Passage |
| `briar:reed_edge_3` | **Reed edge 3** | Waypoint | `(-390, -32)`, `r = 25 m` | Chapter 1 pennant stake along Pip & Pebble's Reed Passage |

</details>

---

## Weekly Lake Days & Weather Windows

| Weekday | Lake Day | Active Band | Multiplier | Boosted Fish & Zones | Weather / Visual Bias |
| --- | --- | --- | ---: | --- | --- |
| **Tuesday** | **Mayfly Morning** | Dawn (05:00–08:00) | `1.3×` | All `panfish` food-group species | Standard forecast |
| **Friday** | **Firefly Night** | Night (20:00–05:00) | `1.25×` | All `catfish` food-group species | Extra evening fireflies |

**Daily Forecast Weather Reservations** (guaranteed rare-weather opportunities seeded into every day's plan):

- `05:00–08:00`: reserves `mist` or `drizzle` so weather-dependent species and Watch Cards never starve.

---

## Regional Fish Roster

**36 standard species** swim in Little Briar. `★` marks species found **exclusively** in this water.

| # | Species | Folk Name | Local Rate | Weight | $/lb | Time | Depth | Best Local Zone | Best Bait | ✦ Shiny |
| ---: | --- | --- | ---: | --- | ---: | --- | --- | --- | --- | --- |
| `#001` | **[Bluegill](../fish/species/bluegill.md)** | *Sunny* | `0.0550` | 0.12 lb – 0.9 lb | $1.40 | Day | 1–10 ft | North flats | Nightcrawlers | `#F2AD30` Golden |
| `#002` | **[Yellow bullhead](../fish/species/bullhead.md)** | *Mud Kitten* | `0.0400` | 0.3 lb – 2.2 lb | $1.55 | Dusk | 1–15 ft | North flats | Nightcrawlers | `#E8C4A6` Albino |
| `#003` | **[Black crappie](../fish/species/crappie.md)** | *Papermouth* | `0.0220` | 0.25 lb – 2.0 lb | $3.10 | Dawn | 3–20 ft | Lily cove | Live minnows | `#6BABE8` Starry |
| `#004` | **[Common carp](../fish/species/carp.md)** | *Golden Bucket* | `0.0160` | 2.0 lb – 18.0 lb | $0.72 | Day | 3–26 ft | North flats | Nightcrawlers | `#F2AD30` Golden |
| `#005` | **[Freshwater drum](../fish/species/drum.md)** | *Grunter* | `0.0120` | 1.0 lb – 12.0 lb | $1.15 | Day | 7–46 ft | Deep hole | Cut shad | `#2EC7BA` Bioluminescent Glow |
| `#006` | **[Channel catfish](../fish/species/channel.md)** | *The Wage* | `0.0260` | 1.0 lb – 16.0 lb | $2.55 | Night | 5–39 ft | Creek inlet | Chicken liver | `#E8C4A6` Albino |
| `#007` | **[Blue catfish](../fish/species/blue.md)** | *Old Blue* | `0.0065` | 3.0 lb – 30.0 lb | $3.15 | Night | 20–59 ft | Deep hole | Cut shad | `#2EC7BA` Bioluminescent Glow |
| `#008` | **[Flathead catfish](../fish/species/flathead.md)** | *Yellow Cat* | `0.0070` | 2.0 lb – 28.0 lb | $3.40 | Night | 7–33 ft | South rocks | Live minnows | `#F2AD30` Golden |
| `#009` | **[Largemouth bass](../fish/species/largemouth.md)** | *Bucketmouth* | `0.0100` | 0.8 lb – 8.5 lb | $4.10 | Dawn | 2–16 ft | Lily cove | Live minnows | `#F2AD30` Golden |
| `#010` | **[Smallmouth bass](../fish/species/smallmouth.md)** ★ | *Bronzeback* | `0.0080` | 0.7 lb – 5.5 lb | $5.00 | Day | 3–21 ft | South rocks | Crawfish | `#E0667A` Dawn Rose |
| `#011` | **[Longnose gar](../fish/species/gar.md)** | *Needle-Nose* | `0.0070` | 2.0 lb – 16.0 lb | $0.95 | Night | 3–26 ft | Cypress shore | Cut shad | `#6BABE8` Starry |
| `#012` | **[Smallmouth buffalo](../fish/species/buffalo.md)** | *Drifter* | `0.0100` | 2.0 lb – 22.0 lb | $1.05 | Day | 13–52 ft | Deep hole | Nightcrawlers | `#E8C4A6` Albino |
| `#013` | **[White crappie](../fish/species/white_crappie.md)** | *Silver Paper* | `0.0140` | 0.25 lb – 2.4 lb | $3.15 | Dawn | 3–23 ft | Lily cove | Live minnows | `#6BABE8` Starry |
| `#014` | **[Redear sunfish](../fish/species/redear.md)** | *Shellcracker* | `0.0120` | 0.15 lb – 1.5 lb | $1.85 | Day | 2–15 ft | North flats | Nightcrawlers | `#E0667A` Dawn Rose |
| `#015` | **[Green sunfish](../fish/species/green_sunfish.md)** | *Green Grump* | `0.0090` | 0.08 lb – 0.8 lb | $1.10 | Day | 1–10 ft | North flats | Nightcrawlers | `#F2AD30` Golden |
| `#016` | **[Warmouth](../fish/species/warmouth.md)** | *Goggle-Eye* | `0.0090` | 0.15 lb – 1.2 lb | $1.75 | Dusk | 1–13 ft | Lily cove | Live minnows | `#454F70` Midnight Ink |
| `#017` | **[Redbreast sunfish](../fish/species/redbreast.md)** | *Copper Belly* | `0.0080` | 0.1 lb – 1.0 lb | $1.55 | Day | 1–11 ft | North flats | Nightcrawlers | `#E0667A` Dawn Rose |
| `#018` | **[Longear sunfish](../fish/species/longear.md)** | *Painted Ear* | `0.0080` | 0.08 lb – 0.7 lb | $1.45 | Day | 1–10 ft | North flats | Nightcrawlers | `#6BABE8` Starry |
| `#019` | **[Spotted bass](../fish/species/spotted_bass.md)** | *Spot* | `0.0060` | 0.6 lb – 5.5 lb | $4.35 | Dawn | 3–26 ft | South rocks | Live minnows | `#F2AD30` Golden |
| `#020` | **[White bass](../fish/species/white_bass.md)** | *Sand Bass* | `0.0100` | 0.4 lb – 3.2 lb | $2.95 | Dawn | 7–39 ft | Deep hole | Live minnows | `#6BABE8` Starry |
| `#021` | **[Yellow bass](../fish/species/yellow_bass.md)** | *Stripey* | `0.0070` | 0.2 lb – 1.6 lb | $1.95 | Day | 5–33 ft | Deep hole | Live minnows | `#F2AD30` Golden |
| `#022` | **[Hybrid striped bass](../fish/species/hybrid_striper.md)** | *The Wiper* | `0.0040` | 1.2 lb – 13.0 lb | $5.20 | Dawn | 10–54 ft | Deep hole | Live minnows | `#6BABE8` Starry |
| `#023` | **[Striped bass](../fish/species/striped_bass.md)** ★ | *Rockfish* | `0.0006` | 2.0 lb – 22.0 lb | $5.35 | Dawn | 16–59 ft | Deep hole | Live minnows | `#2EC7BA` Bioluminescent Glow |
| `#024` | **[Bowfin](../fish/species/bowfin.md)** | *Grinnel* | `0.0040` | 1.0 lb – 11.0 lb | $1.30 | Night | 2–20 ft | Cypress shore | Cut shad | `#454F70` Midnight Ink |
| `#025` | **[Spotted gar](../fish/species/spotted_gar.md)** | *Spotted Stick* | `0.0040` | 0.8 lb – 9.0 lb | $1.15 | Dusk | 2–20 ft | Cypress shore | Cut shad | `#6BABE8` Starry |
| `#026` | **[Shortnose gar](../fish/species/shortnose_gar.md)** | *Stubby Snout* | `0.0006` | 0.6 lb – 7.5 lb | $1.10 | Dusk | 3–26 ft | Cypress shore | Cut shad | `#E0667A` Dawn Rose |
| `#027` | **[Alligator gar](../fish/species/alligator_gar.md)** | *Gator* | `0.0002` | 5.0 lb – 65.0 lb | $1.70 | Night | 7–39 ft | Cypress shore | Cut shad | `#2EC7BA` Bioluminescent Glow |
| `#028` | **[Black bullhead](../fish/species/black_bullhead.md)** | *Inky* | `0.0060` | 0.3 lb – 3.0 lb | $1.55 | Night | 2–16 ft | Creek inlet | Chicken liver | `#454F70` Midnight Ink |
| `#029` | **[Brown bullhead](../fish/species/brown_bullhead.md)** ★ | *Horned Pout* | `0.0040` | 0.4 lb – 4.0 lb | $1.70 | Night | 2–20 ft | Creek inlet | Chicken liver | `#F2AD30` Golden |
| `#030` | **[Blue sucker](../fish/species/blue_sucker.md)** ★ | *Blue Racer* | `0.0005` | 1.5 lb – 12.0 lb | $1.60 | Day | 13–49 ft | Deep hole | Nightcrawlers | `#2EC7BA` Bioluminescent Glow |
| `#031` | **[Bigmouth buffalo](../fish/species/bigmouth_buffalo.md)** | *Gourdhead* | `0.0030` | 3.0 lb – 35.0 lb | $0.95 | Day | 10–46 ft | Deep hole | Nightcrawlers | `#E8C4A6` Albino |
| `#032` | **[Black buffalo](../fish/species/black_buffalo.md)** ★ | *Shadow Drifter* | `0.0005` | 3.0 lb – 30.0 lb | $1.15 | Day | 13–52 ft | Deep hole | Nightcrawlers | `#454F70` Midnight Ink |
| `#033` | **[Golden shiner](../fish/species/golden_shiner.md)** | *Gold Flash* | `0.0060` | 0.04 lb – 0.35 lb | $0.80 | Day | 1–10 ft | North flats | Nightcrawlers | `#F2AD30` Golden |
| `#034` | **[Gizzard shad](../fish/species/gizzard_shad.md)** | *Hickory* | `0.0005` | 0.15 lb – 1.8 lb | $0.70 | Day | 5–33 ft | Open water | Trout roe | `#6BABE8` Starry |
| `#035` | **[Threadfin shad](../fish/species/threadfin_shad.md)** | *Thread* | `0.0005` | 0.02 lb – 0.25 lb | $0.60 | Day | 3–26 ft | Open water | Trout roe | `#6BABE8` Starry |
| `#036` | **[Chain pickerel](../fish/species/chain_pickerel.md)** ★ | *Jack* | `0.0030` | 0.6 lb – 5.0 lb | $3.40 | Dawn | 1–16 ft | Lily cove | Live minnows | `#F2AD30` Golden |

---

## Local Legendaries

| # | Legendary | Kind | Nominal Weight | Clue Teller |
| ---: | --- | --- | ---: | --- |
| `L01` | **[Old Lantern](../legendaries/old_lantern.md)** | Caught | 38 lb | **Grandmother Whiskers** |
| `L02` | **[The Lily Queen](../legendaries/lily_queen.md)** | Caught | 14 lb | **Willow** |

<details>
<summary><strong>Reveal Little Briar Legendary Catch & Sighting Conditions (Spoilers)</strong></summary>

- **[Old Lantern](../legendaries/old_lantern.md):** Landing edge (Little Briar) · `20:00–24:00` · Weather: Any weather · Bait: **Lantern Liver** · Gate: *Bow spotlight owned*
- **[The Lily Queen](../legendaries/lily_queen.md):** Lily cove, Reed Passage · `05:00–08:00` · Weather: mist, drizzle · Bait: **Queen's Breakfast** · Gate: *Chapter 1 complete*

</details>

---

## Resident Cat Neighbors & Schedules

Each game day (`06:00` to `06:00`), **Grandmother Whiskers** tends **Briar Landing** permanently, while `3` of the `7` Day cats rotate onto the water (`06:00–20:00`, seeded round-robin so every neighbor appears at least once every 3 days) and `1` Night cat watches from `20:00–04:00`. Any cat needed for an active `talk_to` step or ready quest turn-in is automatically pinned onto the water! On **Sundays from 5:00 PM to 8:00 PM (`17:00–20:00`)**, the entire cast gathers on the landing piers for the weekly cookout.

| Cat | Role & Schedule | Anchor Zone | Watercraft | Quests & Clues |
| --- | --- | --- | --- | --- |
| **[Grandmother Whiskers](../characters/README.md#grandmother-whiskers)** | Permanent Host (Landing) | Briar Landing | Landing Pier | [Tea Leaves & Deep Holes](../quests/side-quests.md#tea-leaves--deep-holes) · *Clue: Old Lantern* |
| **[Elder Moss](../characters/README.md#elder-moss)** | Day Pool (`06:00–20:00`) | Cypress shore | Cedar Log Raft | [The Unstrung Line](../quests/side-quests.md#the-unstrung-line) · [The Second Stillness](../quests/side-quests.md#the-second-stillness) |
| **[Pip & Pebble](../characters/README.md#pip--pebble)** | Day Pool (`06:00–20:00`) | North flats | Classic Wooden Dory | [The Great Contour Chart](../quests/side-quests.md#the-great-contour-chart) · [Map Party](../quests/side-quests.md#map-party) |
| **[Willow](../characters/README.md#willow)** | Day Pool (`06:00–20:00`) | Lily cove | Birch Bark Skiff | [The Unrepeatable Sunrise](../quests/side-quests.md#the-unrepeatable-sunrise) · [Paint the Queen](../quests/side-quests.md#paint-the-queen) · *Clue: The Lily Queen* |
| **[Silas](../characters/README.md#silas)** | Day Pool (`06:00–20:00`) | Creek inlet | Flat-Bottom Skiff | [The Art of the Nap](../quests/side-quests.md#the-art-of-the-nap) · [Birdhouse Row](../quests/side-quests.md#birdhouse-row) |
| **[Marigold](../characters/README.md#marigold)** | Day Pool (`06:00–20:00`) | Open water | Cedar Log Raft | [Swim Buddy](../quests/side-quests.md#swim-buddy) · [Rainy-Day Ears](../quests/side-quests.md#rainy-day-ears) |
| **[Old Gus](../characters/README.md#old-gus)** | Day Pool (`06:00–20:00`) | South rocks | Flat-Bottom Skiff | [Heron Clock](../quests/side-quests.md#heron-clock) · [A Loon for Gus](../quests/side-quests.md#a-loon-for-gus) |
| **[Biscuit](../characters/README.md#biscuit)** | Day Pool (`06:00–20:00`) | Bread Flats | Marsh Runner | [Taste Test](../quests/side-quests.md#taste-test) · [Cookout Bread](../quests/side-quests.md#cookout-bread) |
| **[Master Cinder](../characters/README.md#master-cinder)** | Night Pool (`20:00–04:00`) | Deep hole | Flat-Bottom Skiff | [Moonlight Trotlines](../quests/side-quests.md#moonlight-trotlines) · [Lantern Watch](../quests/side-quests.md#lantern-watch) |

**Visiting Travelers:**
- **[Postmaster Pounce](../characters/README.md#postmaster-pounce):** Visits one unlocked lake per day (`08:00–16:00`) at the mail mooring, delivering Friend letters.
- **[Tinker Thistle](../characters/README.md#tinker-thistle):** Moors at your active lake every **Saturday (`10:00–18:00`)** with hull paints, trims, and jokes.

---

## Local Kitchen, Recipe Baits & Fleet

- **Host Pantry Specialty:** **Briar herbs** (`$4`, max `20` in pantry) sold by **Grandmother Whiskers**.
- **Chapter 1 Dish:** **[Herbal Catfish Stew](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× catfish` fish + `1× Briar herbs`) — Bot names the two likeliest species in scout reports for six game hours.
- **Chapter 1 Dish:** **[Sunny Pan Fritters](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× panfish` fish + `1× Briar herbs`) — The next three line checks rise 25% quicker.
- **Local Recipe Bait:** **[Lantern Liver](../equipment/baits-and-kitchen.md#recipe-baits)** (`Chicken liver + Dough balls + Briar herbs` → `12` pieces), taught by **Grandmother Whiskers**.
- **Local Recipe Bait:** **[Queen's Breakfast](../equipment/baits-and-kitchen.md#recipe-baits)** (`Live minnows + Crawfish + Briar herbs` → `12` pieces), taught by **Willow**.

---

## Little Briar Loading-Card Quips

- *“Grandmother Whiskers is knitting on the porch...”*
- *“Lighting the lamp at Briar Landing...”*
- *“Easing through Reed Passage...”*
- *“Breathing in the cypress shore...”*
- *“Lily pads are opening in the cove...”*
- *“The old fish book waits on the counter...”*
- *“Listening to the creek inlet chatter...”*
- *“Peering down into the Deep hole...”*
- *“Frogs are tuning up on the North flats...”*
- *“Dew is still beaded on the landing rail...”*
- *“Something glows softly under the lilies...”*
- *“Stepping carefully past the South rocks...”*

---

[← Atlas of the Five Waters](README.md) · **[Five Waters Atlas](README.md)** · [Cedar Creek Lake →](cedar.md)
