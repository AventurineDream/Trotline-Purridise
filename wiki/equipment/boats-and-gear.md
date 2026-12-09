[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

# Boats, Motors, Gear & Paint — Complete Fleet Guide

*Trotline Purridise* features **25 playable watercraft across 8 hull families** (`24` purchasable fleet models plus `0` [Beta Tester Reward](../guides/skipper-and-controls.md#beta-tester-rewards) craft). Rather than forcing a rigid vertical power ladder, boats offer distinct **traits**, propulsion styles, drafts, line capacities, and cockpit layouts—and switching back to any boat you already own is always **free** at any landing!

## Propulsion, Fuel & Battery Rules

| Propulsion (`power`) | Fuel / Energy | Speed Scaling | Coast Rate | Special Notes |
| --- | --- | --- | ---: | --- |
| **Paddle (`paddle`)** | None (Unlimited) | Fixed `top_speed` | `1.1/s` | Stops short for precise positioning in tight coves and reeds. |
| **Oars (`oars`)** | None (Rowboat takes optional 18 kWh battery) | Fixed `top_speed` (Rowboat: `1.55 m/s` oars / `4.25 m/s` electric) | `0.65/s` | Rowboat can fit the **$350 9.9 hp Electric Trolling Motor** (`$0.35/kWh`, up to `5 kWh` charge per landing visit). |
| **Tiller (`tiller`)** | Gasoline (`$1.40/L`) | **`MOTORS[tier] × speed_factor`** (`3.15` / `4.95` / `7.15 m/s` base) | `0.65/s` | Benefits directly from **9.9 hp ($175)** and **15 hp ($400)** tiller outboard upgrades! |
| **Console (`console`)** | Gasoline (`$1.40/L`) | Built-in `top_speed` | `0.75/s` | Wheel-steered outboards with crisp handling. |
| **Inboard (`inboard`)** | Gasoline (`$1.40/L`) | Built-in `top_speed` | `0.5/s` | Heavy cruisers and trawlers that carry momentum smoothly. |
| **Sail (`sail`)** | Wind (`0 L/hr`) + Aux Tank (`$1.40/L`) | Wind polar up to `sail_speed` (`1.8 m/s` aux motor) | `0.65/s` | Press **`Q`** to raise/lower sail. Fastest on a beam reach (`90°` to wind = `100%` polar); tack upwind (`0%` thrust within `45°` of headwind). |
| **Starlight (`starlight`)** | None (Unlimited) | Built-in `top_speed` | `0.22/s` | Effortless low-drag cosmic glide (`0.22/s` coast). |

### Fuel Economy & Towing

- **Mode Economy:** Actual full-throttle fuel burn is **`0.5×` table rate in Cozy** (`2×` economy) and **`2/3×` table rate in Old Salt** (`1.5×` economy). Cooking **[Doc's Pecan Chowder](baits-and-kitchen.md#cooked-picnic-dishes)** multiplies fuel use by another **`0.75×`** (`25%` savings) for six game hours!
- **Idle Ignition (`V`):** While an engine is ignited (`engine_on`) at zero throttle away from the dock, it sips **`4%`** of its mode-adjusted full-throttle rate—even at anchor. Press **`V`** (or Pause → *Turn the engine off*) to shut off idle burn completely.
- **Refueling & Individual Tanks:** Every new powered boat arrives with a **full tank**, and each hull remembers its own fuel level. Refuel at the top row of the **Boats** tab (`$1.40/L`, sold in up-to-`5 L` fills).
- **Calling a Tow (`R`):** Idle your boat (and lower the sail) and press **`R`**. Advances `1` game hour (deployed lines keep soaking!). **Free in Cozy**; in **Old Salt**, costs `min(your cash, $25 + 2% of active boat price)`—never stranding you even at `$0`.

---

## Boat Traits Reference

| Trait | Mechanical / Visual Effect | Boats With This Trait |
| --- | --- | --- |
| `shallow` | Ultra-shallow draft (`≤ 0.30 m` / `< 1 ft`) reaches skinny shore margins and flats without grounding. | Cedar Log Raft, Reed Dugout, Birch Bark Skiff, Flat-Bottom Skiff, River Runner Skiff, Marsh Runner, Golden Rubber Ducky Jet-ski |
| `silent` | Boosts bite rates of **`shy`**-tagged species by **`1.15×`** while lines soak. | Cedar Log Raft, Reed Dugout, Birch Bark Skiff, Duck Hunter Jon, Nebula Cruiser, Celestial Flagship |
| `hammock` | Allows taking a 2-hour **Catnap (`Z`)** while idling (`< 0.25 m/s`, sail down) without needing to anchor. | Classic Pontoon, Cedar Log Raft, Fiberglass Cruiser, Small Sloop, Triple-Hull Party Barge, Lake Houseboat, Celestial Flagship |
| `galley` | Onboard stove lets you **cook Picnic Dishes and Recipe Baits (`K`)** anywhere on the water while anchored. | Fiberglass Cruiser, Wooden Tug-Skiff, Triple-Hull Party Barge, Lake Houseboat, Astral Steam-Barge, Celestial Flagship |
| `trophy_rail` | Cockpit rail mounts up to **`4` carved wooden Trophy Replicas** (`F` / `X` on the Book's Trophy shelf). | Deep-V Bass Skiff, Classic Mahogany Runabout, Small Sloop, Triple-Hull Party Barge, Lake Houseboat, Nebula Cruiser, Celestial Flagship |
| `ice_hull` | Reinforced hull ignores Flathead Alpine's **`0.8×` `snow_mist` chop speed penalty**. | Coastal Craft, Wooden Tug-Skiff, Astral Steam-Barge, Celestial Flagship |
| `wind_steady` | Ballasted hull resists **`snow_mist` mountain gust drift** while unanchored. | Classic Wooden Dory, Marsh Runner, Deep-V Bass Skiff, Coastal Craft, Lake Taxi, Lake Houseboat, Celestial Flagship |
| `glow` | Bioluminescent hull/lantern trim softly illuminates surrounding water at night. | Golden Rubber Ducky Jet-ski, Classic Mahogany Runabout, Astral Steam-Barge, Nebula Cruiser, Celestial Flagship |
| *Innate Reed Hull* | **Reed Skiff Dugout** (`reed_dugout`) can set trotlines directly inside **`reeds`** zones even without Frog Bot's Reed Anchor. | Reed Skiff Dugout |

---

## Complete 24-Boat Fleet Table

*Livewell Note:* Standard Livewell upgrades (`40 → 80 → 140 lb`) apply to **Tier 2–7** boats (`upgraded_well + well_bonus`). **Tier 1** ultra-light craft and **Tier 8** flagships use `40 lb + well_bonus`.

| Boat | Family (Tier) | Unlock & Where Sold | Price | Power | Speed | Lines | Tank (Burn) | Well Bonus | Draft | Traits |
| --- | --- | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- |
| **Aluminum Jon Boat** (`jon`) | `jon` (T3) | Start · All landings | Starting boat | `tiller` | `3.15–7.15 m/s` (6–15 hp) | `5` | `12 L` (`1.8 L/h`) | `+0 lb` | `0.47 m` (`1.5 ft`) | — |
| **Cat-Rigged Daysailer** (`sail`) | `sail_trawler` (T6) | Start · All landings | $650 | `sail` | Sail `4.6 m/s` (Aux `1.8`) | `5` | `6 L` (`0.45 L/h`) | `+0 lb` | `0.72 m` (`2.4 ft`) | — |
| **Classic Pontoon** (`pontoon`) | `pontoon` (T7) | Start · All landings | $1,450 | `tiller` | `2.61–5.93 m/s` (6–15 hp) | `6` | `36 L` (`2.6 L/h`) | `+40 lb` | `0.44 m` (`1.4 ft`) | `hammock` |
| **Reinforced Rowboat** (`rowboat`) | `rowed` (T2) | Start · All landings | $325 | `oars` | Oars `1.55` / Elec `4.25 m/s` | `5` | — | `+0 lb` | `0.22 m` (`0.7 ft`) | — |
| **Cedar Log Raft** (`log_raft`) | `pioneer` (T1) | Start · All landings | $300 | `paddle` | `1.2 m/s` | `3` | — | `+-10 lb` | `0.18 m` (`0.6 ft`) | `shallow`, `silent`, `hammock` |
| **Reed Dugout** (`reed_dugout`) | `pioneer` (T1) | Start · All landings | $360 | `paddle` | `1.4 m/s` | `3` | — | `+-5 lb` | `0.2 m` (`0.7 ft`) | `shallow`, `silent`, `reeds` set |
| **Birch Bark Skiff** (`birch_skiff`) | `pioneer` (T1) | Start · All landings | $420 | `paddle` | `1.6 m/s` | `3` | — | `+0 lb` | `0.16 m` (`0.5 ft`) | `shallow`, `silent` |
| **Classic Wooden Dory** (`dory`) | `rowed` (T2) | Start · All landings | $480 | `oars` | `1.7 m/s` | `4` | — | `+20 lb` | `0.28 m` (`0.9 ft`) | `wind_steady` |
| **Flat-Bottom Skiff** (`flat_skiff`) | `rowed` (T2) | Start · All landings | $560 | `oars` | `1.6 m/s` | `5` | — | `+40 lb` | `0.24 m` (`0.8 ft`) | `shallow` |
| **River Runner Skiff** (`river_runner`) | `jon` (T3) | After Ch. 2 · All landings | $900 | `tiller` | `3.45–7.83 m/s` (6–15 hp) | `5` | `14 L` (`1.9 L/h`) | `+40 lb` | `0.3 m` (`1.0 ft`) | `shallow` |
| **Duck Hunter Jon** (`duck_jon`) | `jon` (T3) | After Ch. 2 · All landings | $1,100 | `tiller` | `3.15–7.15 m/s` (6–15 hp) | `6` | `14 L` (`1.9 L/h`) | `+50 lb` | `0.45 m` (`1.5 ft`) | `silent` |
| **Marsh Runner** (`marsh_runner`) | `utility` (T4) | After Ch. 2 · All landings | $1,200 | `console` | `6.5 m/s` | `6` | `40 L` (`4.5 L/h`) | `+80 lb` | `0.3 m` (`1.0 ft`) | `shallow`, `wind_steady` |
| **Deep-V Bass Skiff** (`deepv_skiff`) | `utility` (T4) | After Ch. 2 · All landings | $1,600 | `console` | `7.5 m/s` | `6` | `45 L` (`5.5 L/h`) | `+100 lb` | `0.55 m` (`1.8 ft`) | `wind_steady`, `trophy_rail` |
| **Coastal Craft** (`coastal_craft`) | `utility` (T4) | After Ch. 2 · All landings | $1,900 | `console` | `7 m/s` | `7` | `50 L` (`5 L/h`) | `+120 lb` | `0.6 m` (`2.0 ft`) | `wind_steady`, `ice_hull` |
| **Golden Rubber Ducky Jet-ski** (`golden_ducky`) | `runabout` (T5) | After Ch. 3 · All landings | Starting boat | `inboard` | `11 m/s` | `3` | `18 L` (`3.2 L/h`) | `+-10 lb` | `0.26 m` (`0.9 ft`) | `shallow`, `glow` |
| **Lake Taxi** (`lake_taxi`) | `runabout` (T5) | After Ch. 3 · All landings | $2,000 | `inboard` | `7.5 m/s` | `5` | `60 L` (`6 L/h`) | `+60 lb` | `0.6 m` (`2.0 ft`) | `wind_steady` |
| **Classic Mahogany Runabout** (`mahogany_runabout`) | `runabout` (T5) | After Ch. 3 · All landings | $2,600 | `inboard` | `9.5 m/s` | `4` | `60 L` (`7 L/h`) | `+20 lb` | `0.55 m` (`1.8 ft`) | `trophy_rail`, `glow` |
| **Fiberglass Cruiser** (`fiberglass_cruiser`) | `runabout` (T5) | After Ch. 3 · All landings | $3,000 | `inboard` | `8.5 m/s` | `5` | `80 L` (`7.5 L/h`) | `+80 lb` | `0.7 m` (`2.3 ft`) | `galley`, `hammock` |
| **Small Sloop** (`small_sloop`) | `sail_trawler` (T6) | After Ch. 3 · All landings | $2,200 | `sail` | Sail `5.52 m/s` (Aux `1.8`) | `5` | `8 L` (`0.5 L/h`) | `+70 lb` | `0.72 m` (`2.4 ft`) | `hammock`, `trophy_rail` |
| **Wooden Tug-Skiff** (`tug_skiff`) | `sail_trawler` (T6) | After Ch. 3 · All landings | $2,800 | `inboard` | `4.5 m/s` | `7` | `70 L` (`5 L/h`) | `+220 lb` | `0.7 m` (`2.3 ft`) | `galley`, `ice_hull` |
| **Triple-Hull Party Barge** (`party_barge`) | `pontoon` (T7) | After Ch. 4 · All landings | $3,400 | `console` | `6 m/s` | `8` | `60 L` (`5.5 L/h`) | `+180 lb` | `0.45 m` (`1.5 ft`) | `galley`, `hammock`, `trophy_rail` |
| **Lake Houseboat** (`houseboat`) | `pontoon` (T7) | After Ch. 4 · All landings | $5,200 | `inboard` | `4 m/s` | `8` | `120 L` (`6 L/h`) | `+260 lb` | `0.6 m` (`2.0 ft`) | `galley`, `hammock`, `trophy_rail`, `wind_steady` |
| **Astral Steam-Barge** (`steam_barge`) | `cosmic` (T8) | After Ch. 5 · **Cosmic Drift Station only** | $5,000 | `starlight` | `6.5 m/s` | `8` | — | `+200 lb` | `0.35 m` (`1.1 ft`) | `galley`, `glow`, `ice_hull` |
| **Nebula Cruiser** (`nebula_cruiser`) | `cosmic` (T8) | After Ch. 5 · **Cosmic Drift Station only** | $7,000 | `starlight` | `10 m/s` | `7` | — | `+120 lb` | `0.4 m` (`1.3 ft`) | `glow`, `silent`, `trophy_rail` |
| **Celestial Flagship** (`celestial_flagship`) | `cosmic` (T8) | After Ch. 5 · **Cosmic Drift Station only** | $11,000 | `starlight` | `8 m/s` | `8` | — | `+280 lb` | `0.45 m` (`1.5 ft`) | `galley`, `hammock`, `trophy_rail`, `wind_steady`, `ice_hull`, `glow`, `silent` |

### Hull Families & Descriptions

#### `jon` Family

- **Aluminum Jon Boat** (`3.66 m × 1.40 m` / `12.0 ft × 4.6 ft`, Turn `1`, Accel `1.3`): Light and nimble. A 12 L tank and your familiar 12-foot hull.
- **River Runner Skiff** (`4.27 m × 1.56 m` / `14.0 ft × 5.1 ft`, Turn `1.05`, Accel `1.35`): A shallow jon with a little more speed. Tiller outboard; motor upgrades apply.
- **Duck Hunter Jon** (`4.27 m × 1.60 m` / `14.0 ft × 5.2 ft`, Turn `0.95`, Accel `1.25`): Camo-quiet jon boat with room for six lines. Tiller outboard; motor upgrades apply.

#### `sail_trawler` Family

- **Cat-Rigged Daysailer** (`3.66 m × 1.72 m` / `12.0 ft × 5.6 ft`, Turn `0.72`, Accel `0.65`): Wind power uses no fuel. Small auxiliary, 6 L tank. Q raises or lowers the sail.
- **Small Sloop** (`5.49 m × 2.10 m` / `18.0 ft × 6.9 ft`, Turn `0.7`, Accel `0.6`): A bigger sail plan than the daysailer, a hammock and a trophy rail. Q raises the sail.
- **Wooden Tug-Skiff** (`5.49 m × 2.30 m` / `18.0 ft × 7.5 ft`, Turn `0.6`, Accel `0.55`): A slow wooden tug with a huge livewell and a galley. Snow-mist chop never slows it.

#### `pontoon` Family

- **Classic Pontoon** (`4.57 m × 2.40 m` / `15.0 ft × 7.9 ft`, Turn `0.52`, Accel `0.72`): Wide deck, sheltered helm, 36 L tank, and 40 lb of extra livewell capacity.
- **Triple-Hull Party Barge** (`7.32 m × 2.60 m` / `24.0 ft × 8.5 ft`, Turn `0.48`, Accel `0.68`): Three hulls, eight lines, a galley, a hammock and a trophy rail.
- **Lake Houseboat** (`9.75 m × 3.00 m` / `32.0 ft × 9.8 ft`, Turn `0.38`, Accel `0.45`): A slow, steady floating home: galley, hammock, trophy rail and the biggest well afloat.

#### `rowed` Family

- **Reinforced Rowboat** (`3.05 m × 1.36 m` / `10.0 ft × 4.5 ft`, Turn `0.88`, Accel `0.78`): Blue 10-foot plastic hull, cream interior, two-place front bench, backless center stool, and two aft seats. Row with W/S; steer with A/D.
- **Classic Wooden Dory** (`4.27 m × 1.44 m` / `14.0 ft × 4.7 ft`, Turn `0.9`, Accel `0.75`): High-sided and steady in a gust. Rowed with long oars; no fuel.
- **Flat-Bottom Skiff** (`4.27 m × 1.56 m` / `14.0 ft × 5.1 ft`, Turn `0.85`, Accel `0.72`): A flat, roomy rowing skiff for shallow flats and a bigger livewell. No fuel.

#### `pioneer` Family

- **Cedar Log Raft** (`3.05 m × 1.44 m` / `10.0 ft × 4.7 ft`, Turn `1`, Accel `0.7`): Cedar logs lashed tight and poled along. Silent, shallow, a hammock for idle naps. No fuel.
- **Reed Dugout** (`3.35 m × 0.80 m` / `11.0 ft × 2.6 ft`, Turn `1.05`, Accel `0.8`): A hollowed log that sets lines in the reeds without the Reed Anchor. Paddled; no fuel.
- **Birch Bark Skiff** (`3.66 m × 0.92 m` / `12.0 ft × 3.0 ft`, Turn `1.1`, Accel `0.85`): A light bark skiff that slips into skinny water without a sound. Paddled; no fuel.

#### `utility` Family

- **Marsh Runner** (`4.88 m × 1.80 m` / `16.0 ft × 5.9 ft`, Turn `0.9`, Accel `1.15`): A console skiff that runs the shallows and holds its line in a gust.
- **Deep-V Bass Skiff** (`5.18 m × 2.00 m` / `17.0 ft × 6.6 ft`, Turn `0.85`, Accel `1.2`): A fast deep-V console boat with a trophy rail for shiny mounts.
- **Coastal Craft** (`5.49 m × 2.16 m` / `18.0 ft × 7.1 ft`, Turn `0.8`, Accel `1.1`): A broad console boat for weather: steady in gusts and unbothered by snow-mist chop.

#### `runabout` Family

- **Golden Rubber Ducky Jet-ski** (`3.20 m × 1.16 m` / `10.5 ft × 3.8 ft`, Turn `1.3`, Accel `1.9`): A beta tester's thank-you: a golden rubber ducky you ride standing. The quickest hull on the lakes, a jet drive that skims the shallows, and a glow after dark. Three lines, a small well.
- **Lake Taxi** (`5.79 m × 2.20 m` / `19.0 ft × 7.2 ft`, Turn `0.85`, Accel `1.25`): A sturdy inboard runabout that shrugs off gusts. Plenty of seats.
- **Classic Mahogany Runabout** (`5.18 m × 1.90 m` / `17.0 ft × 6.2 ft`, Turn `0.95`, Accel `1.6`): Varnished mahogany with a lit hull at night. Fast and smooth; a small well.
- **Fiberglass Cruiser** (`6.10 m × 2.30 m` / `20.0 ft × 7.5 ft`, Turn `0.8`, Accel `1.3`): A cabin cruiser with a galley for cooking aboard and a hammock for idle naps.

#### `cosmic` Family

- **Astral Steam-Barge** (`6.70 m × 2.70 m` / `22.0 ft × 8.9 ft`, Turn `0.6`, Accel `0.8`): A star-lit barge that glides on any water without fuel. Sold at Cosmic Drift Station.
- **Nebula Cruiser** (`6.10 m × 2.00 m` / `20.0 ft × 6.6 ft`, Turn `1`, Accel `1.5`): The fastest glide on the lakes: silent, star-lit, no fuel. Sold at Cosmic Drift Station.
- **Celestial Flagship** (`9.14 m × 3.20 m` / `30.0 ft × 10.5 ft`, Turn `0.5`, Accel `0.7`): Every comfort and every trait, gliding without fuel. Sold at Cosmic Drift Station.

---

## Trotlines & Landing Shop Gear

### Trotline Tiers (`Lines` Tab)

Every deployed trotline can be divided into **1, 2, or 3 equal bait sections** (`Q` / `G` or gamepad `LB` while setting; `Tab` / `Back` switches section) and must sit at least **`16 m`** clear of other deployed lines.

| Tier ID | Item Name | Hooks | Price | Span Length | Surface Buoys | Description |
| --- | --- | ---: | ---: | --- | ---: | --- |
| `std` | **Trotline, 12 hooks** | `12` | $70 | `19.60 m` (`64.3 ft`) | `2` | A staged line with a buoy at each end. |
| `prem` | **Trotline, 18 hooks** | `18` | $145 | `25.90 m` (`85.0 ft`) | `3` | More hooks, more soak, more to check. |
| `heavy` | **Trotline, 24 hooks** | `24` | $250 | `32.20 m` (`105.6 ft`) | `3` | A long line. Mind the livewell. |

### Motors, Livewells, Bait Boxes & Instruments (`Gear` Tab)

| Category | Upgrade Tier | Price | Stat / Effect |
| --- | --- | ---: | --- |
| **Tiller Motor 1** | **6 hp tiller** | Included | `3.15 m/s` base speed on all `tiller` boats (`× speed_factor`) |
| **Tiller Motor 2** | **9.9 hp tiller** | $175 | `4.95 m/s` base speed on all `tiller` boats (`× speed_factor`) |
| **Tiller Motor 3** | **15 hp tiller** | $400 | `7.15 m/s` base speed on all `tiller` boats (`× speed_factor`) |
| **Rowboat Electric** | **9.9 hp Electric Trolling Motor** | $350 | `4.25 m/s` on Reinforced Rowboat (`7.4 kW`, `18 kWh` battery; charges up to `5 kWh`/visit at `$0.35/kWh`) |
| **Livewell 1** | **40 lb Livewell** | Included | Base capacity `40 lb` (`+ well_bonus` on Tier 2–7 boats) |
| **Livewell 2** | **80 lb Livewell** | $100 | Base capacity `80 lb` (`+ well_bonus` on Tier 2–7 boats) |
| **Livewell 3** | **140 lb Livewell** | $240 | Base capacity `140 lb` (`+ well_bonus` on Tier 2–7 boats) |
| **Bait Box 1** | **48 Piece Bait Box** | Included | Holds up to `48` total pieces across all 17 baits |
| **Bait Box 2** | **96 Piece Bait Box** | $50 | Holds up to `96` total pieces across all 17 baits |
| **Bait Box 3** | **180 Piece Bait Box** | $120 | Holds up to `180` total pieces across all 17 baits |
| **Instrument** | **Depth Finder** | $95 | Exact water depth on HUD & Bot reports, live idle bait hint, and prerequisite for Bot's **Sonar Grid ($150)** |
| **Lighting** | **Bow Spotlight** | $80 | Illuminates night water ahead of the bow and unlocks **[Old Lantern](../legendaries/old_lantern.md)** on Little Briar |

---

## Paint & Trim Swatches (`Paint` Tab & Tinker Thistle)

Once purchased, any paint color stays owned permanently and can be re-applied for **free**.

| Slot | Swatch ID | Label | Color Chip | Price |
| --- | --- | --- | --- | ---: |
| **Hull** | `aluminum` | Aluminum | `#A3A8AD` | Included |
| **Hull** | `green` | John-boat green | `#335C42` | $20 |
| **Hull** | `olive` | Olive drab | `#4D522E` | $20 |
| **Hull** | `carolina` | Carolina blue | `#3D6B94` | $20 |
| **Hull** | `red` | Barn red | `#852E29` | $20 |
| **Hull** | `black` | Black | `#242629` | $20 |
| **Hull** | `sand` | Sand | `#A89466` | $20 |
| **Hull** | `white` | White | `#D1D1C7` | $20 |
| **Deck** | `aluminum` | Bare aluminum | `#80858A` | Included |
| **Deck** | `wood` | Wood floor | `#7A5733` | $20 |
| **Deck** | `carpet` | Blue carpet | `#294266` | $20 |
| **Buoys** | `orange` | Orange jug | `#E66B1F` | Included |
| **Buoys** | `white` | White jug | `#E6E6DB` | $15 |
| **Buoys** | `red` | Red jug | `#BF2924` | $15 |
| **Buoys** | `yellow` | Yellow jug | `#E6C733` | $15 |
| **Tiller** | `black` | Black tiller | `#1F1F21` | Included |
| **Tiller** | `red` | Red tiller | `#9E241F` | $15 |
| **Tiller** | `white` | White tiller | `#D9D9D1` | $15 |
| **Tiller** | `green` | Green tiller | `#295C3D` | $15 |
