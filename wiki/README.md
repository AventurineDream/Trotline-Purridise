[Wiki Home](README.md) · [Getting Started](guides/getting-started.md) · [Five Waters](lakes/README.md) · [Pescapedia (144 Fish)](fish/README.md) · [Shiny Dex](fish/shinies.md) · [Legendaries (12)](legendaries/README.md) · [Quests & Story (111)](quests/README.md) · [Cat Neighbors (52)](characters/README.md) · [Bot & Tools](characters/bot.md) · [Boats & Gear](equipment/boats-and-gear.md) · [Baits & Kitchen](equipment/baits-and-kitchen.md)

# Trotline Purridise — Official Game Wiki & Field Guide

*No rod and reel. No fail states. No hurry.*

Welcome to the **Official Wiki for *Trotline Purridise***—a cozy, first-person trotline-fishing and boating game where you sail as the **Skipper**, a customizable water-cat, accompanied by **Bot** (*Deckhand Unit 04*) riding the bow. Set multi-hook trotlines, let them soak while you explore or catnap, run them by hand, cook dockside suppers, befriend neighbor cats, and fill an inherited scrapbook across five very different waters.

> [!NOTE]
> **Living Official Guide (V1.0 Beta):** This wiki is generated directly from the live `content_v2` game manifests and simulation constants (`python3 scripts/build_wiki.py`) so every bite rate, habitat multiplier, shiny palette, quest requirement, and boat stat stays strictly in sync as tuning evolves toward release. Late-game story beats and secret Legendary gates are tucked inside collapsible spoiler drawers on overview pages.

---

## Quick Portal Directory

| Encyclopedia Section | What You'll Find Inside |
| --- | --- |
| **[First Hour & Beginner's Guide](guides/getting-started.md)** | Your first morning on Little Briar, setting & checking trotlines, selling catches, and smart early upgrades. |
| **[Atlas of the Five Waters](lakes/README.md)** | Dedicated guides for **[Little Briar](lakes/briar.md)**, **[Cedar Creek](lakes/cedar.md)**, **[Flathead Alpine](lakes/flathead.md)**, **[Crater Caldera](lakes/crater.md)**, and **[Starlight Nebula](lakes/nebula.md)**. |
| **[Pescapedia — Fish Database (144)](fish/README.md)** | Bulbapedia-style individual articles for all **`144` standard species**, with folk names, rumors, optimal setups, and exact multipliers. |
| **[✦ Complete Shiny Dex](fish/shinies.md)** | Side-by-side Normal vs. Shiny `#RRGGBB` palettes, `1/64` odds, `50`-catch Shiny Tracker pity rules, and highest-earning shinies. |
| **[The Twelve Legendaries (12)](legendaries/README.md)** | Watch Cards, `10` Caught & `2` Witnessed (*wu wei*) Legendaries, guaranteed-hook rules, and dedicated walkthroughs (`L01`–`L12`). |
| **[Quests & Story (111 Quests)](quests/README.md)** | Complete walkthrough for ***[The Book of Five Waters](quests/story-walkthrough.md)***, **[93 Side Quests](quests/side-quests.md)**, and **[44 Ripples & 44 Keepsakes](quests/ripples-and-keepsakes.md)**. |
| **[Cat Neighbors (52 Cats)](characters/README.md)** | All `5` Landing Hosts, `2` Travelers, and `45` Water-Cats (`44` boats): schedules, breeds, wants, contradictions, greetings & letters. |
| **[Bot (Deckhand Unit 04)](characters/bot.md)** | Stamped names, all `5` Shells, `5` Bot Tools (*Sonar Grid*, *Reed Anchor*, *Wave Chime*, *Thermocline Scanner*, *Zero-G Winch*), and the Wool Collar arc. |
| **[Boats, Motors, Gear & Paint](equipment/boats-and-gear.md)** | All **`25` watercraft** across `8` families, traits (`galley`, `hammock`, `trophy_rail`, `silent`, `ice_hull`), fuel/battery math, and upgrades. |
| **[Baits, Pantry & Kitchen Cookbook](equipment/baits-and-kitchen.md)** | All **`17` baits** (`9` ordinary + `8` recipe baits), `6` pantry items, and `10` cooked picnic dishes. |
| **[Trotline & Bite Math Mechanics](guides/fishing-mechanics.md)** | Exact bite-rate equations, time/depth/weather curves, thermocline formulas, hook freshness, and weight/trophy distributions. |
| **[Time, Weather, Lake Days & Cookouts](guides/calendar-and-weather.md)** | `24`-minute game days, seeded two-week forecasts, all `10` weekly Lake Days, and **Sunday `5–8 PM` Landing Cookouts**. |
| **[Cozy vs. Old Salt & Catnaps](guides/modes-comfort-and-catnaps.md)** | Pace comparison, energy & hunger routines, `2`-hour Catnaps (`Z`), `6`-hour Rested buff, and **Bot's Dream Leads**. |
| **[Skipper Creator, Controls & Settings](guides/skipper-and-controls.md)** | All coat/attire swatches, keyboard/mouse/gamepad tables, accessibility options, save slots, and opt-in **Dev Mode**. |
| **[Wiki Maintainer's Guide](MAINTAINER_GUIDE.md)** | How creators keep this official wiki 100% synced with one command and prepare release-build image captures. |

---

## V1.0 Content at a Glance

| Content Pillar | Total in Game | Notes |
| --- | ---: | --- |
| **Playable Waters** | `5` | Briar & Cedar open at start; Flathead (Ch. 2), Crater (Ch. 3), Nebula (Ch. 4) |
| **Standard Fish Species** | `144` | `36` Briar · `36` Cedar · `34` Flathead · `34` Crater · `34` Nebula (`3` Protected) |
| **✦ Shiny Variants** | `144` | `1 in 64` base roll; `50`-catch pity tracker once Verified (`5` catches); `3×` value |
| **Legendary Encounters** | `12` | `10` Caught (always released; award Gold Trophy Replica) + `2` Witnessed |
| **Cat Neighbors** | `52` | `5` Hosts + `2` Travelers + `45` Water-Cats across `44` moorings (Pip & Pebble share a rowboat) |
| **Authored Quests** | `111` | `18` Story Steps + `5` Host Errands + `44` Quest A's + `44` Quest B's |
| **Ripples & Keepsakes** | `44` + `44` | Earned from every Water-Cat's Quest A (Ripple) and Quest B (Keepsake + Friend Letter) |
| **Watercraft** | `25` | `8` hull families, `7` propulsion types, `8` specialized traits |
| **Baits & Picnic Dishes** | `17` + `10` | `9` shop baits, `8` Clue-Teller recipe baits, `6` pantry items, `10` chapter dishes |
| **Bot Shells & Tools** | `5` + `5` | Free shell swapping at landings; earned tools work with every shell |

---

## The Five Waters Summary

| Water | Hub & Host | Unlock | Standard Fish | Legendaries | Weekly Lake Days |
| --- | --- | --- | ---: | --- | --- |
| **[Little Briar](lakes/briar.md)** | **Briar Landing** · Grandmother Whiskers | Open at start | `36` | [Old Lantern](legendaries/old_lantern.md), [The Lily Queen](legendaries/lily_queen.md) | Mayfly Morning (Tue), Firefly Night (Fri) |
| **[Cedar Creek Lake](lakes/cedar.md)** | **Cedar Landing** · Doc Barnaby | Open at start | `36` | [The Spillway Monster](legendaries/spillway_monster.md), [The Channel Leviathan](legendaries/channel_leviathan.md), [The Whiskered Guardian](legendaries/whiskered_guardian.md) | Shad Run (Thu), Breezy Bass (Sat) |
| **[Flathead Alpine Lake](lakes/flathead.md)** | **Glacial Peak Outpost** · Captain Huckleberry | After Chapter 2 | `34` | [The Glacial Phantom](legendaries/glacial_phantom.md), [Old Silverhead](legendaries/old_silverhead.md), [Huckleberry's Whopper](legendaries/huckleberrys_whopper.md) | Clear-Sky Trout (Mon), Larch Gold (Wed) |
| **[Crater Caldera](lakes/crater.md)** | **Caldera Rim Dock** · Sora the Obsidian | After Chapter 3 | `34` | [The Obsidian Gar](legendaries/obsidian_gar.md), [The Caldera Fire-Lizard](legendaries/caldera_fire_lizard.md) | Warm Springs (Tue), Fog Lift (Fri) |
| **[Starlight Nebula Lagoon](lakes/nebula.md)** | **Cosmic Drift Station** · Professor Astra-9 | After Chapter 4 | `34` | [The Nebula Weaver](legendaries/nebula_weaver.md), [The Celestial Star-Whale](legendaries/star_whale.md) | Meteor Shower (Wed), Aurora Tide (Sat) |
