[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

[← Cedar Creek Lake](cedar.md) · **[Five Waters Atlas](README.md)** · [Crater Caldera →](crater.md)

# Flathead Alpine Lake

*A crystal-clear glacial alpine lake framed by golden larch, spruce, snow peaks, and a shifting thermocline.*

**Flathead Alpine Lake** opens once you complete **Chapter 2** on Cedar Creek (pull your deployed lines and travel via the landing's **Lakes** tab). Inspired by Montana's Flathead and Glacier country, its teal-clear waters reach `131 ft (40 m)` in the glacial trench beneath snow-dusted peaks and autumn-gold larch forests. **Captain Huckleberry** hosts **Glacial Peak Outpost**, trading huckleberries, tall tales of his legendary burbot, and warm smoked trout.

## Water Profile

| Attribute | Details |
| --- | --- |
| **Lake ID** | `flathead` |
| **Region / Setting** | Montana, glacier country |
| **Landing Hub** | **Glacial Peak Outpost** |
| **Landing Host** | **[Captain Huckleberry](../characters/README.md#captain-huckleberry)** |
| **How to Unlock** | Completing **Chapter 2** of *[The Book of Five Waters](../quests/story-walkthrough.md)* |
| **Arrival Caption** | *“Doc's trailer rattles north toward the mountains.”* |
| **Standard Species** | `34` catchable (`34` exclusive to Flathead Alpine Lake) |
| **Legendaries** | **[L06 The Glacial Phantom](../legendaries/glacial_phantom.md)** (caught), **[L07 Old Silverhead](../legendaries/old_silverhead.md)** (caught), **[L08 Huckleberry's Whopper](../legendaries/huckleberrys_whopper.md)** (caught) |
| **Resident Neighbors** | `1` Host + `7` Day Encounters + `2` Night Encounter(s) |
| **Host Specialty Ingredient** | **Huckleberries** ($8) (+ **Kibble Tin** $3) |
| **Host Taught Dishes** | **Glacial Smoked Trout** (Ch. 3), **Huckleberry Fish Pie** (Ch. 3) |
| **Specialty Shop Baits** | **Trout roe** ($15/doz) |
| **Landing-Exclusive Boats** | None (sells all unlocked universal fleet models) |
| **Weekly Lake Days** | **Clear-Sky Trout** (Monday), **Larch Gold** (Wednesday) |
| **Sunday Cookout** | Sundays `5:00 PM – 8:00 PM (17:00–20:00)` on the landing piers |
| **Map Palette** | Water `#084752` · Shore `#737D6B` |

---

## Signature Mechanics & Fishing Tips

- **Shifting Cold Layer (Thermocline):** Species tagged `cold` follow a 6-metre-thick cold band whose top depth shifts smoothly with the clock and weather: `d(h) = 12.0 + 3.0 * sin(2π(h - 15)/24) + Δweather` (`+1.5 m` in Snow Mist, `-1.0 m` in Clear sky; clamped between `3.0 m` and `32.0 m`). Setting hooks inside `[d, d + 6.0 m]` grants full `1.0×` bite rate; outside the band, `cold` species drop to `0.35×`. **[Clockwork Copper Sub's Thermocline Scanner](../characters/bot.md#bot-tools)** (granted free when talking to Huckleberry in Chapter 3) shows the exact cold-layer depth live on your HUD.
- **Snow Mist Chop & Gusts:** During `snow_mist`, icy chop trims boat top speed to `0.8×` unless your hull carries the `ice_hull` trait, and mountain gusts gently drift unanchored boats unless stabilized by `wind_steady` or **Glacial Smoked Trout** (`steady_scout` buff).
- **Protected Conservation Species:** Two Flathead residents—**Bull Trout** and **White Sturgeon** (plus **The Glacial Phantom**)—are `protected` and automatically released at the hook after recording their Book notes.

---

## Habitat Zones & Soundings

| Canonical Zone | Local Chart Name | Soundings / Typical Depth | Top Local Species & Notes |
| --- | --- | --- | --- |
| `landing` | **Glacial Peak Outpost** | 3.0–26.2 ft (0.9–8 m) | Main service slip, shop, kitchen, Boat & Lakes travel menu (`E` / `A`). No lines set inside the slip. |
| `inlet` | **Snowmelt inlet** | 3.0–98.4 ft (0.9–30 m) | [Arctic grayling](../fish/species/arctic_grayling.md), [Brook trout](../fish/species/brook_trout.md), [Bull trout](../fish/species/bull_trout.md), [Golden trout](../fish/species/golden_trout.md) (+9 more) |
| `flats` | **Gravel flats** | 3.0–98.4 ft (0.9–30 m) | [Fathead minnow](../fish/species/fathead_minnow.md), [Lake chub](../fish/species/lake_chub.md), [Redside shiner](../fish/species/redside_shiner.md) |
| `lilies` | **Pondweed bay** | 3.0–39.4 ft (0.9–12 m) | [Northern pike](../fish/species/northern_pike.md), [Peamouth](../fish/species/peamouth.md), [Pumpkinseed](../fish/species/pumpkinseed.md), [Yellow perch](../fish/species/yellow_perch.md) |
| `cypress` | **Larch snags** | 3.3–49.2 ft (1–15 m) | Mixed cruising species |
| `rocks` | **Gravel reefs** | 3.0–131.2 ft (0.9–40 m) | [Brown trout](../fish/species/brown_trout.md), [Longnose sucker](../fish/species/longnose_sucker.md), [Northern pikeminnow](../fish/species/northern_pikeminnow.md), [Slimy sculpin](../fish/species/slimy_sculpin.md) (+2 more) |
| `deep` | **Glacial trench** | 6.6–131.2 ft (2–40 m) | [Burbot](../fish/species/burbot.md), [Lake trout](../fish/species/lake_trout.md), [Lake whitefish](../fish/species/lake_whitefish.md), [Pygmy whitefish](../fish/species/pygmy_whitefish.md) (+2 more) |
| `open` | **Big open water** | 3.3–131.2 ft (1–40 m) | [Cisco](../fish/species/cisco.md), [Kokanee salmon](../fish/species/kokanee.md) |

### Thermocline Cold-Layer Schedule (`cold` Species Guide)

On Flathead Alpine Lake, the top of the `6 m` (`19.7 ft`) cold band follows `d(h) = 12 + 3 * sin(2π(h - 15)/24) + Δweather`:

| Clock Time | **Clear** Band (`1.0×`) | **Fair** Band (`1.0×`) | **Snow Mist** Band (`1.0×`) |
| --- | --- | --- | --- |
| `06:00 AM (Dawn)` | 29.2–48.9 ft (8.9–14.9 m) | 32.5–52.2 ft (9.9–15.9 m) | 37.4–57.1 ft (11.4–17.4 m) |
| `09:00 AM (Morning)` | 26.2–45.9 ft (8–14 m) | 29.5–49.2 ft (9–15 m) | 34.4–54.1 ft (10.5–16.5 m) |
| `03:00 PM (Afternoon)` | 36.1–55.8 ft (11–17 m) | 39.4–59.1 ft (12–18 m) | 44.3–64.0 ft (13.5–19.5 m) |
| `09:00 PM (Evening Peak)` | 45.9–65.6 ft (14–20 m) | 49.2–68.9 ft (15–21 m) | 54.1–73.8 ft (16.5–22.5 m) |
| `03:00 AM (Pre-Dawn Shallowest)` | 36.1–55.8 ft (11–17 m) | 39.4–59.1 ft (12–18 m) | 44.3–64.0 ft (13.5–19.5 m) |

---

## Weekly Lake Days & Weather Windows

| Weekday | Lake Day | Active Band | Multiplier | Boosted Fish & Zones | Weather / Visual Bias |
| --- | --- | --- | ---: | --- | --- |
| **Monday** | **Clear-Sky Trout** | Dawn (05:00–08:00) | `1.3×` | All `trout` food-group species | Forces `clear` |
| **Wednesday** | **Larch Gold** | Day (08:00–17:00) | `1.25×` | Yellow perch, Northern pike | Standard forecast |

**Daily Forecast Weather Reservations** (guaranteed rare-weather opportunities seeded into every day's plan):

- `03:00–05:00`: reserves `clear` so weather-dependent species and Watch Cards never starve.
- `05:00–07:00`: reserves `snow_mist` so weather-dependent species and Watch Cards never starve.
- `22:00–02:00`: reserves `snow_mist` so weather-dependent species and Watch Cards never starve.

---

## Regional Fish Roster

**34 standard species** swim in Flathead Alpine Lake. `★` marks species found **exclusively** in this water.

| # | Species | Folk Name | Local Rate | Weight | $/lb | Time | Depth | Best Local Zone | Best Bait | ✦ Shiny |
| ---: | --- | --- | ---: | --- | ---: | --- | --- | --- | --- | --- |
| `#043` | **[Lake trout](../fish/species/lake_trout.md)** ★ | *Deep Mackinaw* | `0.0180` | 2.0 lb – 30.0 lb | $5.04 | Dawn | 26–131 ft | Glacial trench | Live minnows | `#6BABE8` Starry |
| `#044` | **[Bull trout](../fish/species/bull_trout.md)** ★ | *Old Bull* | `0.0005` | 2.0 lb – 18.0 lb | Protected | Dawn | 20–98 ft | Snowmelt inlet | Live minnows | `#2EC7BA` Bioluminescent Glow |
| `#045` | **[Westslope cutthroat trout](../fish/species/westslope_cutthroat.md)** ★ | *Red-Throat* | `0.0200` | 0.5 lb – 4.0 lb | $5.52 | Day | 3–33 ft | Snowmelt inlet | Nightcrawlers | `#E0667A` Dawn Rose |
| `#046` | **[Rainbow trout](../fish/species/rainbow_trout.md)** ★ | *Sky-Side* | `0.0250` | 0.5 lb – 8.0 lb | $5.28 | Day | 3–39 ft | Snowmelt inlet | Nightcrawlers | `#F2AD30` Golden |
| `#047` | **[Brook trout](../fish/species/brook_trout.md)** ★ | *Speckle* | `0.0060` | 0.3 lb – 3.0 lb | $6.24 | Dawn | 2–20 ft | Snowmelt inlet | Nightcrawlers | `#E0667A` Dawn Rose |
| `#048` | **[Brown trout](../fish/species/brown_trout.md)** ★ | *Butter-Belly* | `0.0070` | 1.0 lb – 14.0 lb | $5.76 | Dusk | 7–49 ft | Gravel reefs | Live minnows | `#F2AD30` Golden |
| `#049` | **[Kokanee salmon](../fish/species/kokanee.md)** ★ | *Silver Bullet* | `0.0250` | 0.5 lb – 3.0 lb | $4.92 | Dawn | 20–82 ft | Big open water | Trout roe | `#E0667A` Dawn Rose |
| `#050` | **[Lake whitefish](../fish/species/lake_whitefish.md)** ★ | *Snow-Belly* | `0.0300` | 1.0 lb – 8.0 lb | $3.84 | Day | 26–98 ft | Glacial trench | Nightcrawlers | `#2EC7BA` Bioluminescent Glow |
| `#051` | **[Mountain whitefish](../fish/species/mountain_whitefish.md)** ★ | *Pebble-Nose* | `0.0250` | 0.5 lb – 3.0 lb | $3.48 | Day | 3–26 ft | Snowmelt inlet | Nightcrawlers | `#6BABE8` Starry |
| `#052` | **[Pygmy whitefish](../fish/species/pygmy_whitefish.md)** ★ | *Thimble* | `0.0100` | 0.05 lb – 0.3 lb | $2.64 | Night | 49–131 ft | Glacial trench | Nightcrawlers | `#2EC7BA` Bioluminescent Glow |
| `#053` | **[Northern pike](../fish/species/northern_pike.md)** ★ | *Water Wolf* | `0.0070` | 2.0 lb – 25.0 lb | $4.32 | Day | 3–20 ft | Pondweed bay | Live minnows | `#F2AD30` Golden |
| `#054` | **[Yellow perch](../fish/species/yellow_perch.md)** ★ | *Tiger-Stripe* | `0.0450` | 0.2 lb – 1.8 lb | $4.08 | Day | 3–26 ft | Pondweed bay | Nightcrawlers | `#F2AD30` Golden |
| `#055` | **[Burbot](../fish/species/burbot.md)** ★ | *Eelpout* | `0.0080` | 1.0 lb – 12.0 lb | $4.56 | Night | 33–131 ft | Glacial trench | Live minnows | `#454F70` Midnight Ink |
| `#056` | **[Largescale sucker](../fish/species/largescale_sucker.md)** ★ | *Rubber-Lip* | `0.0250` | 1.0 lb – 6.0 lb | $1.44 | Day | 3–33 ft | Snowmelt inlet | Nightcrawlers | `#E8C4A6` Albino |
| `#057` | **[Longnose sucker](../fish/species/longnose_sucker.md)** ★ | *Snoot* | `0.0140` | 0.5 lb – 4.0 lb | $1.56 | Day | 7–49 ft | Gravel reefs | Nightcrawlers | `#E0667A` Dawn Rose |
| `#058` | **[Peamouth](../fish/species/peamouth.md)** ★ | *Pea-Pod* | `0.0300` | 0.2 lb – 1.2 lb | $1.92 | Dusk | 3–26 ft | Pondweed bay | Nightcrawlers | `#F2AD30` Golden |
| `#059` | **[Northern pikeminnow](../fish/species/northern_pikeminnow.md)** ★ | *Big-Mouth Minnow* | `0.0120` | 1.0 lb – 8.0 lb | $2.16 | Dusk | 3–33 ft | Gravel reefs | Live minnows | `#6BABE8` Starry |
| `#060` | **[Redside shiner](../fish/species/redside_shiner.md)** ★ | *Sunset Flicker* | `0.0350` | 0.02 lb – 0.2 lb | $1.68 | Day | 1–13 ft | Gravel flats | Nightcrawlers | `#E0667A` Dawn Rose |
| `#061` | **[Slimy sculpin](../fish/species/slimy_sculpin.md)** ★ | *Puddle-Puss* | `0.0120` | 0.02 lb – 0.1 lb | $1.80 | Night | 7–66 ft | Gravel reefs | Nightcrawlers | `#454F70` Midnight Ink |
| `#062` | **[Mottled sculpin](../fish/species/mottled_sculpin.md)** ★ | *Patchwork* | `0.0140` | 0.02 lb – 0.12 lb | $1.80 | Night | 2–20 ft | Snowmelt inlet | Nightcrawlers | `#E8C4A6` Albino |
| `#063` | **[Lake chub](../fish/species/lake_chub.md)** ★ | *Button* | `0.0350` | 0.05 lb – 0.4 lb | $1.56 | Day | 2–20 ft | Gravel flats | Nightcrawlers | `#F2AD30` Golden |
| `#064` | **[Pumpkinseed](../fish/species/pumpkinseed.md)** ★ | *Penny-Cheek* | `0.0300` | 0.1 lb – 0.8 lb | $2.88 | Day | 1–13 ft | Pondweed bay | Nightcrawlers | `#E0667A` Dawn Rose |
| `#065` | **[Cisco](../fish/species/cisco.md)** ★ | *Lake Herring* | `0.0160` | 0.3 lb – 2.0 lb | $3.12 | Dawn | 20–98 ft | Big open water | Nightcrawlers | `#2EC7BA` Bioluminescent Glow |
| `#066` | **[Arctic grayling](../fish/species/arctic_grayling.md)** ★ | *Sail-Fin* | `0.0004` | 0.3 lb – 2.5 lb | $7.80 | Day | 2–13 ft | Snowmelt inlet | Nightcrawlers | `#6BABE8` Starry |
| `#067` | **[Golden trout](../fish/species/golden_trout.md)** ★ | *Sunbeam* | `0.0003` | 0.2 lb – 2.5 lb | $8.64 | Day | 2–13 ft | Snowmelt inlet | Nightcrawlers | `#6BABE8` Starry |
| `#068` | **[Tiger trout](../fish/species/tiger_trout.md)** ★ | *Marble-Back* | `0.0006` | 1.0 lb – 8.0 lb | $7.20 | Dusk | 7–33 ft | Gravel reefs | Live minnows | `#F2AD30` Golden |
| `#069` | **[Splake](../fish/species/splake.md)** ★ | *Twice-Char* | `0.0050` | 1.0 lb – 8.0 lb | $5.88 | Dawn | 13–66 ft | Glacial trench | Live minnows | `#2EC7BA` Bioluminescent Glow |
| `#070` | **[Longnose dace](../fish/species/longnose_dace.md)** ★ | *Riffle-Nose* | `0.0120` | 0.01 lb – 0.06 lb | $1.68 | Day | 1–7 ft | Snowmelt inlet | Nightcrawlers | `#E0667A` Dawn Rose |
| `#071` | **[Mountain sucker](../fish/species/mountain_sucker.md)** ★ | *Cobble-Kiss* | `0.0120` | 0.1 lb – 0.8 lb | $1.56 | Day | 2–16 ft | Snowmelt inlet | Nightcrawlers | `#E8C4A6` Albino |
| `#072` | **[White sturgeon](../fish/species/white_sturgeon.md)** ★ | *The Old Plates* | `0.0001` | 20.0 lb – 150.0 lb | Protected | Night | 49–131 ft | Glacial trench | Cut shad | `#E8C4A6` Albino |
| `#073` | **[Walleye](../fish/species/walleye.md)** ★ | *Glass-Eye* | `0.0090` | 1.0 lb – 10.0 lb | $5.40 | Dusk | 10–49 ft | Gravel reefs | Live minnows | `#F2AD30` Golden |
| `#074` | **[Sauger](../fish/species/sauger.md)** ★ | *Sand-Eye* | `0.0080` | 0.5 lb – 4.0 lb | $5.04 | Night | 10–49 ft | Snowmelt inlet | Live minnows | `#2EC7BA` Bioluminescent Glow |
| `#075` | **[Shorthead redhorse](../fish/species/shorthead_redhorse.md)** ★ | *Rusty Tail* | `0.0120` | 1.0 lb – 5.0 lb | $1.68 | Day | 3–26 ft | Snowmelt inlet | Nightcrawlers | `#E0667A` Dawn Rose |
| `#076` | **[Fathead minnow](../fish/species/fathead_minnow.md)** ★ | *Pudge* | `0.0400` | 0.005 lb – 0.03 lb | $1.20 | Day | 1–10 ft | Gravel flats | Nightcrawlers | `#F2AD30` Golden |

---

## Local Legendaries

| # | Legendary | Kind | Nominal Weight | Clue Teller |
| ---: | --- | --- | ---: | --- |
| `L06` | **[The Glacial Phantom](../legendaries/glacial_phantom.md)** | Caught | 22 lb | **Freya** |
| `L07` | **[Old Silverhead](../legendaries/old_silverhead.md)** | Caught | 60 lb | **Torvald** |
| `L08` | **[Huckleberry's Whopper](../legendaries/huckleberrys_whopper.md)** | Caught | 18 lb | **Captain Huckleberry** |

<details>
<summary><strong>Reveal Flathead Alpine Lake Legendary Catch & Sighting Conditions (Spoilers)</strong></summary>

- **[The Glacial Phantom](../legendaries/glacial_phantom.md):** Snowmelt inlet · `05:00–09:00` · Weather: snow_mist · Bait: **Phantom Roe** · Gate: *Line in the cold band*
- **[Old Silverhead](../legendaries/old_silverhead.md):** Glacial trench · `03:00–07:00` · Weather: clear · Bait: **Huckleberry Minnow Mash** · Gate: *Line in the cold band*
- **[Huckleberry's Whopper](../legendaries/huckleberrys_whopper.md):** Gravel reefs · `22:00–02:00` · Weather: snow_mist · Bait: **Trout roe** · Gate: *Heard Whopper story on 3 different days*

</details>

---

## Resident Cat Neighbors & Schedules

Each game day (`06:00` to `06:00`), **Captain Huckleberry** tends **Glacial Peak Outpost** permanently, while `3` of the `7` Day cats rotate onto the water (`06:00–20:00`, seeded round-robin so every neighbor appears at least once every 3 days) and `1` Night cat watches from `20:00–04:00`. Any cat needed for an active `talk_to` step or ready quest turn-in is automatically pinned onto the water! On **Sundays from 5:00 PM to 8:00 PM (`17:00–20:00`)**, the entire cast gathers on the landing piers for the weekly cookout.

| Cat | Role & Schedule | Anchor Zone | Watercraft | Quests & Clues |
| --- | --- | --- | --- | --- |
| **[Captain Huckleberry](../characters/README.md#captain-huckleberry)** | Permanent Host (Landing) | Glacial Peak Outpost | Landing Pier | [The Long Story](../quests/side-quests.md#the-long-story) · *Clue: Huckleberry's Whopper* |
| **[Freya](../characters/README.md#freya)** | Day Pool (`06:00–20:00`) | Snowmelt inlet | Small Sloop | [Snow Light](../quests/side-quests.md#snow-light) · [The Phantom](../quests/side-quests.md#the-phantom) · *Clue: The Glacial Phantom* |
| **[Bramble](../characters/README.md#bramble)** | Day Pool (`06:00–20:00`) | Gravel flats | Reed Dugout | [Field Test](../quests/side-quests.md#field-test) · [Cocoa Science](../quests/side-quests.md#cocoa-science) |
| **[Ingrid](../characters/README.md#ingrid)** | Day Pool (`06:00–20:00`) | Larch snags | Triple-Hull Party Barge | [Models from Life](../quests/side-quests.md#models-from-life) · [The Burbot Figure](../quests/side-quests.md#the-burbot-figure) |
| **[Bjorn](../characters/README.md#bjorn)** | Day Pool (`06:00–20:00`) | Big open water | Classic Wooden Dory | [Uncle's Stories](../quests/side-quests.md#uncles-stories) · [The Whopper](../quests/side-quests.md#the-whopper) |
| **[Willa Larch](../characters/README.md#willa-larch)** | Day Pool (`06:00–20:00`) | Larch Bay | Cedar Log Raft | [Larch Gold](../quests/side-quests.md#larch-gold) · [Outpost Supper](../quests/side-quests.md#outpost-supper) |
| **[Dakota](../characters/README.md#dakota)** | Day Pool (`06:00–20:00`) | Wind Reach | Birch Bark Skiff | [Big Open](../quests/side-quests.md#big-open) · [Trout Trail](../quests/side-quests.md#trout-trail) |
| **[Mitzi](../characters/README.md#mitzi)** | Day Pool (`06:00–20:00`) | Trench Edge | Coastal Craft | [Cold Layer](../quests/side-quests.md#cold-layer) · [Two Lakes, One Layer](../quests/side-quests.md#two-lakes-one-layer) |
| **[Torvald](../characters/README.md#torvald)** | Night Pool (`20:00–04:00`) | Glacial trench | Fiberglass Cruiser | [The Deep Lantern](../quests/side-quests.md#the-deep-lantern) · [Silverhead](../quests/side-quests.md#silverhead) · *Clue: Old Silverhead* |
| **[Elk-Ears Eli](../characters/README.md#elk-ears-eli)** | Night Pool (`20:00–04:00`) | Gravel reefs | Birch Bark Skiff | [Back They Go](../quests/side-quests.md#back-they-go) · [Owl Count](../quests/side-quests.md#owl-count) |

**Visiting Travelers:**
- **[Postmaster Pounce](../characters/README.md#postmaster-pounce):** Visits one unlocked lake per day (`08:00–16:00`) at the mail mooring, delivering Friend letters.
- **[Tinker Thistle](../characters/README.md#tinker-thistle):** Moors at your active lake every **Saturday (`10:00–18:00`)** with hull paints, trims, and jokes.

---

## Local Kitchen, Recipe Baits & Fleet

- **Host Pantry Specialty:** **Huckleberries** (`$8`, max `20` in pantry) sold by **Captain Huckleberry**.
- **Chapter 3 Dish:** **[Glacial Smoked Trout](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× trout` fish + `1× Huckleberries`) — No gust push in snow mist; elsewhere Bot scouts 25% farther for six game hours.
- **Chapter 3 Dish:** **[Huckleberry Fish Pie](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** (`1× fillet` fish + `1× Huckleberries`) — The next catnap leaves a new dream lead even if another is unread.
- **Local Recipe Bait:** **[Phantom Roe](../equipment/baits-and-kitchen.md#recipe-baits)** (`Trout roe + Live minnows + Huckleberries` → `12` pieces), taught by **Freya**.
- **Local Recipe Bait:** **[Huckleberry Minnow Mash](../equipment/baits-and-kitchen.md#recipe-baits)** (`Live minnows + Dough balls + Huckleberries` → `12` pieces), taught by **Torvald**.

---

## Flathead Alpine Lake Loading-Card Quips

- *“Captain Huckleberry is stoking the stove...”*
- *“Shaking snow off the outpost porch...”*
- *“Snowmelt is trickling down the inlet...”*
- *“Sweeping larch needles off the dock...”*
- *“Reading the ripples over the gravel reefs...”*
- *“Peering into the cold glacial trench...”*
- *“Spruce smoke curls over the ridge...”*
- *“Pondweed sways in the quiet bay...”*
- *“Bundling up against the mountain air...”*
- *“The peaks are wearing fresh snow...”*
- *“Something silver flashed below the snags...”*
- *“Clear water, cold paws, big sky...”*

---

[← Cedar Creek Lake](cedar.md) · **[Five Waters Atlas](README.md)** · [Crater Caldera →](crater.md)
