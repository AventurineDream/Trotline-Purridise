[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

# Skipper Creator, Controls, Settings & Saves

## Skipper Creator & Customization

Your **Skipper** is built on the same procedural 3D cat rig as all 52 neighbors—visible as your paws on the tiller, oars, wheel, and trotline in first person, in calm-water reflections, and at every boat's helm station in third person! Open the creator at **New morning** or anytime during play via **Pause → Your Skipper** (`Q`/`E` or `LB`/`RB` rotates the preview; `Esc` cancels without overwriting).

### Body, Coat, Ears, Tail & Attire Options

| Creator Row | Available Choices |
| --- | --- |
| **Name** | Up to `16` characters (letters, digits, spaces, `'`, `.`, `-`; default **`Fluffers`**). Includes a full gamepad on-screen keyboard (`A` to open). |
| **Pattern (`9`)** | **Solid** (`base`) · **Tabby** (`base + secondary`) · **Mackerel** (`base + secondary`) · **Calico** (`base + secondary + accent`) · **Tortoiseshell** (`base + secondary + accent`) · **Tuxedo** (`base + accent`) · **Colorpoint** (`base + secondary`) · **Spotted** (`base + secondary`) · **Bicolor** (`base + accent`) |
| **Ears (`6`)** | **Pointed** (`pointed`) · **Rounded** (`rounded`) · **Tufted** (`tufted`) · **Folded back** (`folded`) · **Folded left** (`folded_left`) · **Folded right** (`folded_right`) |
| **Tail (`5`)** | **Long** (`long`) · **Plume** (`plume`) · **Bobbed** (`bob`) · **Short** (`none`) · **None** (`tailless`) |
| **Fur (`3`)** | **Short** (`short`) · **Long** (`long`) · **Hairless** (`hairless`) |
| **Hat & Specs (`4`)** | **None** · **Cap** · **Spectacles** · **Goggles** |
| **Neckwear (`3`)** | **None** · **Scarf** · **Bandana** |
| **Jacket (`7`)** | **None** · **Oilskin** · **Parka** · **Sweater** · **Vest** · **Life jacket** · **Shawl** *(Jacket Color and Trim Color are saved independently!)* |

### Natural Coat Swatches (`17` — Coat, Markings, Bib & Mitts)

`#A88A66` **Dusk brown** · `#54402B` **Dark stripe** · `#EDE6D6` **Mitten cream** · `#F2F0E8` **Snow** · `#E08A38` **Ginger** · `#9E613D` **Cinnamon** · `#5C3D29` **Cocoa** · `#CCAD8C` **Fawn** · `#B3A3A8` **Lilac** · `#C2C4C7` **Silver** · `#858F99` **Blue grey** · `#333338` **Charcoal** · `#1A1717` **Ink** · `#B82E24` **Red** · `#734D33` **Seal brown** · `#8C9EB3` **Dusty blue** · `#8C7359` **Mink**

### Eye Color Swatches (`11`)

`#DBB338` **Gold** · `#7ABD4D` **Green** · `#D97A2E` **Copper** · `#619EE6` **Blue** · `#A39E4D` **Hazel** · `#EB941F` **Amber** · `#F2D959` **Lemon** · `#8C9440` **Olive** · `#59CCBF` **Turquoise** · `#A673CC` **Violet** · `#8C8C94` **Grey**

### Cloth & Trim Swatches (`23` — Hat, Neckwear, Jacket & Trim) & Frame Finishes (`4`)

- **Cloth Swatches:** `#EDBD29` **Oilskin yellow** · `#CC9926` **Mustard** · `#B35C2E` **Rust** · `#F0806B` **Coral** · `#B83333` **Harbour red** · `#661F2E` **Burgundy** · `#EB8FAD` **Pink** · `#B36B75` **Dusky rose** · `#734080` **Plum** · `#C2B3E0` **Lavender** · `#9E85B3` **Heather** · `#293866` **Navy** · `#4D6B94` **Denim** · `#5999D9` **Sky blue** · `#2E8585` **Teal** · `#9ED6B8` **Mint** · `#266138` **Forest green** · `#5C7A42` **Moss** · `#94A885` **Sage** · `#D6C7A3` **Oatmeal** · `#F7F0D6` **Cream** · `#2E2E33` **Charcoal** · `#0F0F12` **Black**
- **Spectacle / Goggle Frames:** `#C2B899` **Brass** · `#C7CCD4` **Silver** · `#F2B333` **Gold** · `#D98C7A` **Rose gold**

---

## 2. Keyboard, Mouse & Gamepad Controls

Every keyboard action below can be rebound in **Pause → Settings → Keyboard controls** (rebinding a key already in use cleanly swaps the two bindings, and the in-game `H` Field Guide updates live to display your bound keys!).

| Action | Default Key | Gamepad Input | Context / Notes |
| --- | --- | --- | --- |
| **Throttle Up / Down** | `W` / `S` | `RT` / `LT` or `Left Stick ↑/↓` | Throttle setting holds when released (reverse down to `-45%`). |
| **Steer Left / Right** | `A` / `D` (`←`/`→`) | `Left Stick ←/→` | Steers rudder, oars, paddle, or sail heading. |
| **Idle Engine** | `Shift` / `R Shift` | Release triggers to zero | Immediately zeros throttle lever without dropping anchor. |
| **Engine On / Off** | `V` | `Start` (Pause) → *Engine* | Stops `4%` idle fuel burn on fuelled boats while soaking. |
| **Anchor Down / Up** | `Space` | — *(or Auto-Anchor via stick)* | Holds boat in place; held throttle drags slowly at `20%` creep. |
| **Raise / Lower Sail** | `Q` | `Start` (Pause) → *Sail* | Raises sail on Wind craft (`sail`, `sloop`, `trawler_sail`, `solar_racer`). |
| **Set Trotline / Track Shiny** | `F` | `X` | Sets line when idle (`≤ 0.5 m/s`); toggles Shiny Tracker / Trophy Rail in Book. |
| **Check Line / Open Landing** | `E` | `A` | Runs a nearby trotline or opens shop/travel when nosed into a slip. |
| **Line Check Screen Shortcuts** | `Tab` / `Shift` / `Q` | Menu buttons | On a checked line: **`Tab`** resolves catches, **`Shift`** rebaits bare hooks, **`Q`** pulls & coils the line. |
| **Send / Recall Bot** | `B` | `Y` (tap `< 300 ms`) | Sends Bot to nearest line, ahead of bow, or to next quest scout point. |
| **Use Wave Chime** | `G` | `LB` | Rings Wave Chime (`1.6×` surface fish for 60m) within `30 m` of a line while `< 0.5 m/s`. |
| **Hail / Advance Dialogue** | `C` | `RB` (or `A` in chat) | Hails waving neighbor within `20 m` below `3 knots`. |
| **Catnap (`2` Game Hours)** | `Z` | `Y` (hold) or `Pause → X` | Naps at anchor, landing, or idle on a `hammock` boat. |
| **Cycle Time Scale** | `T` | `Start` (Pause) → *Time* | Cycles `1× → 3× → 6× → 12×` while anchored or idling; marks Treasured in Livewell. |
| **Call a Tow** | `R` | `Start` (Pause) → *Call a tow* | `1`-hour tow back to current landing while idle & sail lowered. |
| **Inherited Book** | `J` | `Start` (Pause) → *Book* | Opens the 6-tab Fishypedia / Book of Five Waters / Pescapedia. |
| **Pantry & Kitchen** | `K` | `Start` (Pause) → `Y` | Eats Kibble, asks Bot for weather mark, or cooks at landing / `galley` boat. |
| **Livewell** | `I` | `Start` (Pause) → *Livewell* | Inspects kept fish and toggles **Treasured** protection. |
| **Full Chart & Corner Zoom** | `Tab` / `X` | `Back` / `RS Click` | Opens full lake chart (`Tab`/`Back`) or cycles corner chart zoom `1×/2×/4×` (`X`/`RS`). |
| **Camera View (1st / 3rd)** | `P` | Settings → *Camera view* | Switches between First-Person cockpit and Third-Person chase helm view. |
| **Field Guide (Help)** | `H` | `Start` (Pause) → *Help* | Opens the lined two-page notebook Field Guide. |
| **Mute / Hide Hints / Pause** | `M` / `U` / `Esc` | Settings / `LS Click` / `Start` | Toggles audio mute (`M`), HUD hint bar (`U`/`LS`), or Pause menu (`Esc`/`Start`). |

### Mouse Pointer & Mouse Look

- **Full Pointer Menus:** Hover focuses rows, left-click activates buttons/tabs, mouse wheel scrolls lists or turns Field Guide spreads, and clicking menus never steers or fires water actions.
- **Mouse Look (`Settings → Mouse look`):** `Off`, `Gentle` (`~46°` sweep), `Normal` (`~75°`, default), or `Quick` (`~115°`). In **First Person**, look turns up to `70°` either side and eases back to center after `1.2 s` of stillness; in **Third Person**, it freely orbits `360°` around your boat and holds its angle!

---

## 3. Settings, Accessibility & Graphics Tiers

- **Accessibility & Comfort (`Pause → Settings`):**
  - **Text Size:** `Small`, `Standard`, or `Large` (every panel and Field Guide spread re-paginates dynamically with zero clipped text, down to `480×270`).
  - **Dyslexia-Friendly Font:** Switches UI typography to bundled **Atkinson Hyperlegible**.
  - **Reduced Motion:** Disables camera sway, snaps recentering, stills Legendary/Bot decorative idle motion, and simplifies screen fades.
  - **Haul Speed:** `Normal`, `Quick`, or `Instant` (or hold `E` / `A` to hurry a haul).
  - **Audio Captions & 4 Volume Sliders:** Every chime, Bot sound, splash, and horn displays a readable caption (timed for an 8-year-old reading pace), paired with independent `Master`, `Music`, `Ambience`, and `SFX` sliders (`0%–100%`).
  - **Units & Objective Marker:** Switch distances, speeds, depths, and Book entries between **Feet (`ft`)** and **Metres (`m`)**, and toggle the on-water gold diamond **Objective Marker** on or off.
  - **Auto Anchor & Collar Visibility:** Let throttle automatically weigh anchor (`Off` by default for manual realism), or hide Bot's wool collar visually without altering story state.
- **3 GB RAM Budget & Detail Tiers (`--detail auto|low|standard|high|ultra` or `--software`):** Procedural OpenGL 3.3 scenery (`low` 55%, `standard` 60%, `high` 90% 4× MSAA, `ultra` 100% 4× MSAA up to `1440×810` scene target) plus a pure CPU software renderer (`--software`), strictly engineered under a **3 GB combined CPU + GPU memory ceiling**.

---

## 4. Save Slots, Backups & Playtest Dev Mode

- **Where Saves Live:** Stored as `save.json` in your OS per-user application data folder (autosaving every `~45` seconds, on quit, on return to title, and on lake travel), with automatic `backup/` snapshots and seamless migration from older `saves/briar.json` files. Use **`--save PATH`** to target a custom file.
- **Named Save Slots & *Make Main*:** Open **Saves** on the title screen to create, rename, or switch slots (`slots/<name>/save.json`). Selecting a slot and pressing **Make main** swaps it (with its backups) into the primary startup slot while preserving the previous main save as a named slot—nothing is ever overwritten or lost.
- **Opt-In Playtest Dev Mode (`./play.sh --dev` or `Settings → Dev mode`):**
  - Press the **`** / **Grave** key (left of `1`) from any screen to open the playtest panel (`+$1,000`, `Refill bait`, `Starter kit`, `Advance 1 game hour`, `Catch standard fish`, `Fill first line`, `Change lake`, `Set up Old Lantern encounter`, `Reset in-memory session`).
  - **Save Protection:** While Dev Mode is active, **disk autosaving is paused** so experiments stay purely in memory. Turning Dev Mode *off* in Settings resumes saving your modified state (except after an explicit *Reset in-memory session*, which never overwrites your disk save until you reload from Title). Dev Mode also includes **Preview beta rewards** for single-session testing without spending a code.

---

## Beta Tester Rewards

Beta testers receive a single-use 16-character code (`XXXX-XXXX-XXXX-XXXX`), redeemable under **Pause → Settings → Beta rewards** (stored across all save slots on your computer in `rewards.json`):

| Tier | Recipient Group | Cumulative Rewards Unlocked |
| --- | --- | --- |
| **1 · Tester** | Every beta tester | **Beta Outfit Pack** *(recorded immediately; marked Coming soon until outfits ship)* |
| **2 · Contributor** | Testers who submitted feedback | + **Four Bonus Songs** (*Golden Ducky Bob*, *Thank-You Tide*, *Lantern Bug Hunt*, *Testers' Sunset Waltz*) added to every lake's rotation |
| **3 · Champion** | Testers who submitted 3+ useful pieces of feedback | + **[Golden Rubber Ducky Jet-ski](../equipment/boats-and-gear.md#complete-24-boat-fleet-table)** (`golden_ducky` — `11 m/s` shallow jet drive, `3` lines, `glow` after dark, recolorable with hull paint!) |
