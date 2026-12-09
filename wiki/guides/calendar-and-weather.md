[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

# Time, Weather, Lake Days & Sunday Cookouts

## The Lake Clock & Weekly Calendar

- **Pace of Time:** At `1×` speed, **`1` real second = `1` game minute**, making an entire 24-hour day on the water **`24` real minutes**.
- **Time Scale (`T`):** While anchored or idling (`0` speed), press **`T`** to cycle **`1×` → `3×` → `6×` → `12×`** (`12×` runs a full day in `2` real minutes!).
- **Dawn-to-Dawn Days (`06:00`):** Game minute `0` is **Sunday `6:00 AM`**. Each new calendar day and weekday rolls over at **`6:00 AM`** (`06:00`), matching neighbor day shifts and morning toasts. Weeks run **Sunday (Day 0) through Saturday (Day 6)**.

### The Four Time Bands

| Time Band | Clock Hours | Duration | Ambient Mood |
| --- | --- | --- | --- |
| **Dawn** | `5:00 AM – 8:00 AM` (`05:00–08:00`) | `3` game hours | Warm golden horizon, mist, shoreline birds waking |
| **Day** | `8:00 AM – 5:00 PM` (`08:00–17:00`) | `9` game hours | Clear sun, dragonflies on margins, circling gulls & herons |
| **Dusk** | `5:00 PM – 8:00 PM` (`17:00–20:00`) | `3` game hours | Amber sunset reflections, Sunday Cookout window (`17:00–20:00`) |
| **Night** | `8:00 PM – 5:00 AM` (`20:00–05:00`) | `9` game hours | Continuous moon & star orbits, frogs, fireflies, aurora on Nebula |

---

## Seeded Forecasts & Rare-Weather Reservations

Every save maintains a deterministic **two-week hourly forecast across all five waters** (`Book → Week` tab), derived from a private SHA-256 fork of your schedule seed. Reloading or traveling between lakes never scrambles the forecast, and weather visuals (clouds, rain, mist, chop, light) blend smoothly over an hour.

- **Base 2-Hour Weather Weights:** Ordinary two-hour slots roll **`Fair` (40%)**, **`Clear` (30%)**, **`Overcast` (20%)**, and **`Drizzle` (10%)**.
- **Daily Rare-Weather Reservations:** Before filling ordinary slots, every day reserves dedicated rare-weather windows so weather-gated species, quests, and Legendaries are guaranteed regular opportunities:

| Water | Daily Reserved Slot(s) | Possible Reserved Weather |
| --- | --- | --- |
| **[Little Briar](../lakes/briar.md)** | `05:00 – 08:00` | `mist` or `drizzle` |
| **[Cedar Creek Lake](../lakes/cedar.md)** | `22:00 – 24:00` | `drizzle` |
| **[Flathead Alpine Lake](../lakes/flathead.md)** | `03:00 – 05:00` | `clear` |
| **[Flathead Alpine Lake](../lakes/flathead.md)** | `05:00 – 07:00` | `snow_mist` |
| **[Flathead Alpine Lake](../lakes/flathead.md)** | `22:00 – 02:00` | `snow_mist` |
| **[Crater Caldera](../lakes/crater.md)** | `00:00 – 04:00` | `fog` |
| **[Crater Caldera](../lakes/crater.md)** | `16:00 – 20:00` | `clear` |
| **[Starlight Nebula Lagoon](../lakes/nebula.md)** | `20:00 – 24:00` | `aurora` |
| **[Starlight Nebula Lagoon](../lakes/nebula.md)** | `00:00 – 04:00` | `clear` |

---

## All 10 Weekly Lake Days

Every water celebrates **two signature Lake Days each week**. When a Lake Day is active on your water, Bot announces it in the morning and matching hooks receive a direct bite-rate multiplier:

| Water | Weekday | Lake Day | Active Hours | Mult. | Weather / Visuals | Boosted Species & Zones |
| --- | --- | --- | --- | ---: | --- | --- |
| **[Little Briar](../lakes/briar.md)** | **Tuesday** | **Mayfly Morning** | Dawn (05:00–08:00) | **`1.3×`** | Normal forecast | All `panfish` food-group fish |
| **[Little Briar](../lakes/briar.md)** | **Friday** | **Firefly Night** | Night (20:00–05:00) | **`1.25×`** | Fireflies | All `catfish` food-group fish |
| **[Cedar Creek Lake](../lakes/cedar.md)** | **Thursday** | **Shad Run** | Night (20:00–05:00) | **`1.3×`** | Normal forecast | Blue catfish, Channel catfish |
| **[Cedar Creek Lake](../lakes/cedar.md)** | **Saturday** | **Breezy Bass** | Day (08:00–17:00) | **`1.25×`** | Normal forecast | All `bass` food-group fish in *Cedar open water*, *Dam riprap* |
| **[Flathead Alpine Lake](../lakes/flathead.md)** | **Monday** | **Clear-Sky Trout** | Dawn (05:00–08:00) | **`1.3×`** | Biases `clear` | All `trout` food-group fish |
| **[Flathead Alpine Lake](../lakes/flathead.md)** | **Wednesday** | **Larch Gold** | Day (08:00–17:00) | **`1.25×`** | Normal forecast | Yellow perch, Northern pike |
| **[Crater Caldera](../lakes/crater.md)** | **Tuesday** | **Warm Springs** | Any Hour (All Day & Night) | **`1.3×`** | Normal forecast | Redband trout, Speckled dace, Alvord chub, Ember char, Cinder sculpin, Fumarole perch, Sulfur shiner, Lava-belly sunfish, Geyser goby, Steam carp, Vent catfish |
| **[Crater Caldera](../lakes/crater.md)** | **Friday** | **Fog Lift** | Dawn (05:00–08:00) | **`1.4×`** | `06:00` Fog → `07:00` Clear | Mistfin dace, Fog mudminnow |
| **[Starlight Nebula Lagoon](../lakes/nebula.md)** | **Wednesday** | **Meteor Shower** | Night (20:00–05:00) | **`1.15×`** | Normal forecast | All local species |
| **[Starlight Nebula Lagoon](../lakes/nebula.md)** | **Saturday** | **Aurora Tide** | Any Hour (All Day & Night) | **`1.3×`** | Biases `aurora` | Galaxy gar, Aurora trout, Saturnfin puffer, Twinkle shad, Constellation char, Supernova salmon, Ion icefish |

---

## Bot's Favorable-Water Invitations

- Once per game day during active online play (or manually via **`K` → Ask Bot about nearby water**), Bot scans non-landing zones within **`300 m`** of your boat.
- If nearby water has active species currently boosted (`> 1.0×`) by **weather** or a **Lake Day** during their preferred time band, Bot marks that spot on your chart for **`2` game hours** (`120` minutes). Eating **[Smoky Bass Tacos](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** grants **one extra weather mark** that day!

---

## Sunday Landing Cookouts

Every **Sunday from `5:00 PM to 8:00 PM` (`17:00–20:00`)**, the active lake's entire resident cat cast gathers along the two piers of the main landing! Missing a cookout never carries any penalty.

- **Sharing a Fish for a Pantry Gift:** Dock at the landing, open **Kitchen (`K` or Landing → Kitchen)**, and choose **Share a fish at the Sunday cookout**. Confirming any one ordinary fish (Shiny, Treasured, `protected`, and Legendary fish are kept safe; even `food: none` ordinary fish are welcome!) awards **`1` deterministic local pantry item** (either that host's specialty ingredient or a Kibble Tin), claimable once per lake each Sunday.
- **Cookout Chats & Quests:** Hail any neighbor along the piers with **`C` (`RB`)**—or click the quick **Chat** rows in the Kitchen menu on Briar and Cedar—to hear their Sunday cookout remarks. Hailing the lake's **Landing Host** while docked during the cookout also completes the four cookout quests (*Cookout Bread*, *Pie for Everyone*, *Outpost Supper*, and *Station Song*).
