[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

# Trotlines, Bite Math & Catch Mechanics

This page documents the exact mathematical formulas used by *Trotline Purridise*'s simulation (`fishing/sim.py`, `fishing/catchpace.py`, `fishing/data.py`, `fishing/bottools.py`, `fishing/calendar.py`). Every tooltip, Depth Finder hint, and Bot report reads these exact numbers.

---

## 1. Trotline Geometry & Deployment Rules

- **Line Length Formula:** A trotline with $N$ hooks spans `7.0 + 1.05 * N` metres (`19.60 m` for 12 hooks, `25.90 m` for 18 hooks, `32.20 m` for 24 hooks). Hook $i \in \{0, \dots, N-1\}$ sits at fractional position $(i + 0.5) / N$, and its **own exact $(x, z)$ coordinate** determines its habitat zone and water depth!
- **Surface Buoys:** 12-hook lines place `2` buoys (one at each end); 18- and 24-hook lines add a `3rd` center buoy. When a fish takes a hook, a splash ring spreads and a flagged cork stands upright.
- **Spacing & Clearance:** Your boat must be idling (`|speed| <= 0.5 m/s`), within your hull's deployed-line limit (`2` to `8` lines depending on boat), clear of land/docks, and at least **`16.0 m`** away from any other deployed trotline.
- **Bait Sections (`1`–`3`):** Hooks divide evenly into 1, 2, or 3 bait sections (`section = min(S - 1, i * S // N)`), letting a single line test up to three baits across a depth contour.
- **Reed Beds (`reeds`):** Boats slow to `0.6 m/s` in dense reeds. Deploying a line in `reeds` requires **[Frog Bot's Reed Anchor](../characters/bot.md#bot-tools)** or the **Reed Skiff Dugout** (`reed_dugout`).

---

## 2. The Raw Species Weight & Catch-Pace Equation

For every empty, baited hook over a time span of $\Delta t$ game hours, the engine first evaluates each standard species $s$'s **raw keenness** (`raw_species_rates`):

$$\lambda_s = r_{\text{base}}(s) \times m_{\text{bait}} \times m_{\text{zone}} \times m_{\text{time}} \times m_{\text{weather}} \times m_{\text{depth}} \times m_{\text{lake}} \times m_{\text{tool}} \times m_{\text{lake\_day}}$$

Let $\Lambda_{\text{raw}} = \sum_s \lambda_s$. Rather than allowing deep-game rosters to flood or starve hooks unevenly across waters, `fishing/catchpace.py` normalizes hook pace against a universal **6-in-12-Hours Earthworm Baseline** ($\lambda_0 = \ln(2)/12 \approx 0.0578\text{ bites/hr}$, meaning a 12-hook Nightcrawler line in open water averages `6` fish—typically `4–8`—over `12` game hours on every lake):

- **Spot Pace & Moment Swing:** Comparing the spot's daily power-mean keenness $\bar{\Lambda}_{\text{spot}}$ to the lake's open-water worm reference $\Lambda_{\text{ref}}$ yields a spot ratio $R = \bar{\Lambda}_{\text{spot}} / \Lambda_{\text{ref}}$ (`R^0.8` below `1.0`, `R^0.6` smoothly saturating toward `2.5×` above `1.0`), modulated by the current hour/weather/Lake Day/tool moment $(\Lambda_{\text{raw}} / \bar{\Lambda}_{\text{spot}})^{0.7}$.
- **Soak Scent Ramp (`12h → 30h`):** For the first `12` game hours a hook bites at its plain paced rate; past `12` hours, spreading bait scent adds `+1×` plain rate every `6` hours, and at **`30` hours (`MAX_SOAK_H`)** any untouched baited hook is guaranteed a bite!
- **Prologue Nudge & Species Pick:** Before your save's very first fish (`hooked_total == 0`), total pace receives an **`8.0×` (`FIRST_BITE_BOOST`)** nudge. Once a hook triggers a bite ($P = 1 - e^{-\Lambda_{\text{paced}} \Delta t}$), the specific species $s$ is drawn strictly by its raw share $\lambda_s / \Lambda_{\text{raw}}$.

### Factor Breakdown

| Multiplier | Exact Formula / Values |
| --- | --- |
| **Base Rate $r_{\text{base}}$** | Authored per species (`0.0006` to `0.058` bites/hr). V2 Tier defaults: **Common (`C`)** `0.030` (`4%` trophy), **Uncommon (`U`)** `0.012` (`4%`), **Rare (`R`)** `0.0018` (`5%`), **Very Rare (`V`)** `0.0006` (`5%`). |
| **Bait $m_{\text{bait}}$** | Explicit match from `baits.json` (up to `1.0×`; Recipe Baits take `max(parent_A, parent_B)`), or fallback **`0.05×`** (`0.05×`). |
| **Habitat $m_{\text{zone}}$** | Explicit match from `lakes.json` (`1.0×` primary, `0.55–0.85×` secondary), or fallback **`0.07×`** (`0.07×`). |
| **Time Band $m_{\text{time}}$** | `Dawn` (`05:00–08:00`), `Day` (`08:00–17:00`), `Dusk` (`17:00–20:00`), `Night` (`20:00–05:00`).<br>• Species with `pref_time = "any"`: **`0.80×`** at all hours.<br>• Matching band: **`1.00×`** · Adjacent band: **`0.42×`** · Opposite band (`Dawn ↔ Dusk`, `Day ↔ Night`): **`0.12×`**. |
| **Weather $m_{\text{weather}}$** | • V2 species with `weather_affinities`: authored boost (e.g. **`1.40×`** in `fog` / `snow_mist`; **all 34 Nebula fish get `1.25×` in `aurora`**), else `1.00×`.<br>• Legacy 36 species:<br>  – `drizzle`: Catfish/Bullheads **`1.40×`**, Bass/Crappie **`0.62×`**, others **`0.90×`**.<br>  – `overcast`: Catfish/Bullheads **`1.15×`**, others **`0.95×`**.<br>  – `clear`: Bass/Crappie & Bluegill **`1.12×`**, others **`1.00×`**.<br>  – `fair` / other: **`1.00×`**. |
| **Depth $m_{\text{depth}}$** | Inside preferred $[d_{\min}, d_{\max}]$ (metres): **`1.00×`**.<br>• Shallower ($d < d_{\min}$): $\max(0.20,\; 1 - (d_{\min} - d)/3.5)$.<br>• Deeper ($d > d_{\max}$): $\max(0.20,\; 1 - (d - d_{\max})/5.0)$. |
| **Lake $m_{\text{lake}}$** | `0.0` if absent from the lake; `1.0` on home waters (or Cedar Creek's custom population multiplier, `0.7×` to `2.6×`). |
| **Tools & Hull $m_{\text{tool}}$** | Product of applicable tags:<br>• `cold` on Flathead/Crater: **`1.00×`** inside `[cold_layer, cold_layer + 6.0 m]`, else **`0.35×`**.<br>• `surface` while Wave Chime active: **`1.6×`**.<br>• `current` with Zero-G Winch owned: **`1.2×`**.<br>• `shy` aboard a `silent` boat: **`1.15×`**. |
| **Lake Day $m_{\text{lake\_day}}$** | **`1.15×` to `1.40×`** when an active [Lake Day](calendar-and-weather.md#all-10-weekly-lake-days) matches weekday, time band, zone, and species/food group; else `1.00×`. |

---

## 3. Thermocline Cold Layer & Nebula Drift Equations

- **Thermocline Depth (Flathead Alpine & Crater Caldera):**

$$d_{\text{cold}}(h) = \operatorname{clamp}\!\left(d_{\text{base}} + A \sin\!\left(\frac{2\pi(h - 15)}{24}\right) + \Delta_{\text{weather}},\; 3.0,\; 0.8 \cdot d_{\max}\right)$$

  - **Flathead Alpine:** $d_{\text{base}} = 12.0\text{ m}$, $A = 3.0\text{ m}$, cap $32.0\text{ m}$ ($0.8 \times 40\text{ m}$).
  - **Crater Caldera:** $d_{\text{base}} = 18.0\text{ m}$, $A = 4.0\text{ m}$, cap $48.0\text{ m}$ ($0.8 \times 60\text{ m}$).
  - **Weather Shift $\Delta_{\text{weather}}$:** `+1.5 m` in `fog` or `snow_mist`; `-1.0 m` in `clear`; `0.0 m` otherwise.
  - **Cold Band Thickness:** `6.0 m` (`[d_cold, d_cold + 6.0 m]`). Shallowest around `03:00 AM`, deepest around `09:00 PM`!
- **Starlight Nebula Current Drift:** Without the **Zero-G Winch**, lines in Nebula drift at **`0.5 m` per game minute** along heading $\theta(x, z) = 1.7 \sin(x/190 + 0.6) + 1.1 \cos(z/150 - 0.4)$, capped at **`60.0 m`** from their original set endpoints while keeping at least `16.0 m` between lines.

---

## 4. Weight Distribution, Trophy Rolls, Freshness & Offline Soaking

- **Weight & Trophy Roll:** For uniform random draws $u_1, u_2 \in [0, 1)$:
  - Standard roll: $u = u_1^{1.55}$ (gently skewed toward average sizes so big fish feel special).
  - With probability `species.trophy` (`2%`–`7%`), a **Trophy Roll** overrides $u = 0.84 + 0.16 u_2$ (guaranteeing the top `16%` of the species' weight span!).
  - Final weight: $w = w_{\min} + (w_{\max} - w_{\min}) \cdot u$.
- **Hook Aging, Freshness Quality & Escape (`13.0` Hours):**

| Time on Hook | Quality Tier | Sale Multiplier | Notes |
| --- | --- | ---: | --- |
| `0.0 – 5.0` game hours | **Prime** | **`1.00×`** | Full market price (`price × weight × 1.0`, `× 3` if ✦ Shiny). |
| `5.0 – 9.0` game hours | **Good** | **`0.72×`** | Moderate freshness reduction. |
| `9.0 – 13` game hours | **Tired** | **`0.42×`** | HUD notes *“getting tired”* at `9.0` hours. |
| `≥ 13` game hours | **Escaped** | `0.00×` | Fish slips free, leaving an unbaited empty hook (if shiny, its reserved pity progress is refunded!). |

- **Offline Catch-Up Cap:** While the game is closed, deployed lines continue fishing for up to **`72` real hours in Cozy** (`4,320` game hours) or **`36` real hours in Old Salt** (`2,160` game hours). Because each hook holds one fish and escapes at `13` game hours, a long absence acts as one natural overnight soak rather than an exploit.
- **Bait Refund Rule:** Coiling a trotline (`Pull line`) returns every **unused, paid baited hook** to your bait box in hook order up to your box capacity (`48` / `96` / `180`). Free bait applied by **Ember Hotpot** (`keep_bait`) is not refunded as cash bait.
