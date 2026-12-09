[Wiki Home](README.md) · [Getting Started](guides/getting-started.md) · [Five Waters](lakes/README.md) · [Pescapedia (144 Fish)](fish/README.md) · [Shiny Dex](fish/shinies.md) · [Legendaries (12)](legendaries/README.md) · [Quests & Story (111)](quests/README.md) · [Cat Neighbors (52)](characters/README.md) · [Bot & Tools](characters/bot.md) · [Boats & Gear](equipment/boats-and-gear.md) · [Baits & Kitchen](equipment/baits-and-kitchen.md)

# Official Wiki Architecture & Maintainer's Guide

This official wiki is designed to set a practical standard for indie and studio teams maintaining **comprehensive, spoiler-respectful, zero-drift official documentation** alongside an evolving game.

---

## 1. Single-Source-of-Truth Pipeline

Rather than duplicating numbers by hand—where a price tweak or bite-rate balance pass silently leaves wiki tables stale—`scripts/build_wiki.py` reads the **exact live files the game engine executes**:

| Game Source File | What the Wiki Builder Extracts Live |
| --- | --- |
| `fishing/assets/content_v2/species.json` + `fishing/data.py` | All `144` species stats, weights, prices, tiers, rates, habitats, baits, weather affinities, tags, and anatomical `look` palettes. |
| `fishing/assets/content_v2/book.json` | All `144` attributed cat rumors (*What we heard*) and `12` Legendary folklore stories. |
| `fishing/fishmesh.py` (`ast` literal extraction) | Canonical `SHINY_PALETTES` (`#RRGGBB` chips) and `FAMILY_PRESETS`. |
| `fishing/assets/content_v2/lakes.json` | All `5` waters, localized `zone_labels`, `rate_multipliers`, `placeholder_depths`, `areas`, `waypoints`, and `loading_quips`. |
| `fishing/assets/content_v2/legendaries.json` + `fishing/legendary.py` | All `12` Legendary windows, weights, gates, clue tellers, and underwater `idle` sway parameters. |
| `fishing/assets/content_v2/quests.json` + `narrative_v1.json` | All `111` quests (`18` story steps, `5` host errands, `88` water-cat A/B quests), `19` story scenes, greetings, and friend letters. |
| `fishing/assets/content_v2/npcs.json` + `docs/v1/04-CHARACTERS.md` | All `51` roster entries (`52` cats), breeds, appearances, schedules, watercraft, Wants, and Contradictions. |
| `fishing/assets/content_v2/ripples.json` + `keepsakes.json` | All `44` Ripples and `44` Keepsakes. |
| `fishing/assets/content_v2/boats.json` + `fishing/boat.py` + `fleet.py` | All `24` boats, `8` families, traits, chapter unlocks, landing exclusives, motors, wells, boxes, and paint swatches. |
| `fishing/assets/content_v2/baits.json` + `pantry.json` + `dishes.json` | All `17` baits (`9` shop + `8` recipes), `6` pantry items, and `10` cooked picnic dishes. |
| `fishing/assets/content_v2/bot.json` + `fishing/bottools.py` | Bot name prefixes, `5` shells, `5` tools, thermocline/chime/winch constants, and wool collar stages/knots. |
| `fishing/assets/content_v2/calendar.json` | All `10` weekly Lake Days, rare-weather reservations, and Sunday Cookout schedules. |
| `fishing/skipperlook.py` + `fishing/gamepad.py` | All Skipper Creator swatches/options and default keyboard/gamepad bindings. |

> [!TIP]
> **Zero Third-Party Dependencies:** `scripts/build_wiki.py` runs on **pure Python 3.10+ standard library**—you do not even need SDL2, NumPy, or ModernGL installed in your shell environment to regenerate or verify the wiki!

---

## 2. Everyday Commands

Run from the repository root:

```sh
# Regenerate every Markdown page in wiki/ from live game data (~0.3s)
python3 scripts/build_wiki.py

# Verify zero drift, 100% entity coverage, and zero broken links/anchors (CI-ready exit code)
python3 scripts/build_wiki.py --check
```

### What `--check` Validates Automatically

1. **Zero Data Drift:** Re-renders every page in memory and confirms the committed `wiki/` files match byte-for-byte.
2. **Link & Heading-Anchor Integrity:** Parses every relative Markdown link (`[label](path.md#anchor)`) and HTML anchor across all `175+` files and verifies both the target file and exact GitHub heading slug exist.
3. **Balanced Spoiler Tags:** Confirms every `<details>` and `<summary>` block is cleanly closed.
4. **100% Roster Coverage:** Verifies dedicated pages/entries exist for every species, legendary, lake, quest, cat, boat, bait, dish, pantry item, Bot shell/tool, Ripple, and Keepsake.

---

## 3. Adding Rendered Visuals Closer to Release

Right now, the wiki stays lightweight in Git by using native GitHub `#RRGGBB` inline color swatches (`#F2AE30`) for every fish, shiny, cat coat, boat paint, and Bot shell. When visual designs lock closer to V1.0 release, you can generate and embed official in-game PNGs directly from the game's deterministic renderers:

1. **Normal & ✦ Shiny Watercolor Cards (`512×256`):** Call `fishing.fishmesh.fish_card(species_id, shiny=False)` and `fish_card(species_id, shiny=True)` (or `./play.sh --shots ... --species`) to export `wiki/assets/fish/<species_id>.png` and `wiki/assets/fish/<species_id>_shiny.png`.
2. **Legendary Portraits & Lake Charts:** Export via `./play.sh --shots ... --legendary` and `./play.sh --chart wiki/assets/lakes/<lake_id>_chart.png`.
3. **Automatic Embedding:** Add an image row in `scripts/wiki_builder/pages_fish.py`, `pages_legendaries.py`, and `pages_lakes.py` pointing to `../../assets/fish/{sp.id}.png`—then run `python3 scripts/build_wiki.py --check` to verify every asset path resolves!
