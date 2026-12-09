[Wiki Home](../README.md) · [Getting Started](../guides/getting-started.md) · [Five Waters](../lakes/README.md) · [Pescapedia (144 Fish)](../fish/README.md) · [Shiny Dex](../fish/shinies.md) · [Legendaries (12)](../legendaries/README.md) · [Quests & Story (111)](../quests/README.md) · [Cat Neighbors (52)](../characters/README.md) · [Bot & Tools](../characters/bot.md) · [Boats & Gear](../equipment/boats-and-gear.md) · [Baits & Kitchen](../equipment/baits-and-kitchen.md)

# Cozy vs. Old Salt, Catnaps & Bot's Dreams

*Trotline Purridise* lets you choose between two paces at **New morning**—**Cozy** (the default) and **Old Salt**—and lets you switch freely between them at any time in **Pause → Settings** (switching modes cleanly resets routine counters to zero).

---

## 1. Cozy vs. Old Salt Comparison

| System | Cozy Mode (Default) | Old Salt Mode (Opt-In Routine) |
| --- | --- | --- |
| **Energy & Awake Routine** | No penalties ever | **16 awake game hours:** **Drowsy** (line hauling `25%` slower + soft vignette).<br>**> 20 awake hours:** Boat drops anchor safely for an automatic `2`-hour catnap. |
| **Hunger & Meals** | Meals grant positive buffs only | **> 24 game hours** since last meal (`> 48h` after **Starlight Soup**): **Peckish** (boat top speed `-20%`, i.e. `0.8×`). Any cooked dish or `$3` Kibble Tin resets hunger! |
| **Routine Invitations** | None | Gentle reminder at most once per **`10` active real minutes**; choosing **Later** (`F` / `Esc`) snoozes that need for **`30` active real minutes**. |
| **Menus & Offline Clocks** | Paused | Needs & Rested timers **freeze completely** in menus, dialogue, lost window focus, and while the game is closed. |
| **Fuel Economy** | **`2×` economy** (`0.5×` table burn rate) | **`1.5×` economy** (`2/3×` table burn rate) |
| **Tow Back to Landing (`R`)** | **Free (`$0`)** | `min(your cash, $25 + 2% of active boat price)` — shortfall waived, works even at `$0`! |
| **Snow-Mist Gust Drift** | **`0.5×` gentle drift** (when not under sail) | **`1.0×` full mountain gust drift** (negated by `wind_steady` hulls or **Glacial Smoked Trout**) |
| **Offline Line Soaking** | Up to **`72` real hours** | Up to **`36` real hours** |
| **Story / Content Gating** | 100% of fish, shinies, quests & endings | Identical content — zero achievements or items require Old Salt |

---

## 2. Catnaps (`Z`), Rested & Bot's Dream Leads

Press **`Z`** on the water (gamepad **hold `Y`**, or **Pause → `Z` / `F` / gamepad `X`**) to curl up for a **`2`-game-hour (`120`-minute) Catnap**:

- **Where You Can Nap:** Anywhere while **anchored** or **docked at a landing**. Boats with the **`hammock`** trait (*Log Raft*, *Classic Pontoon*, *Triple-Hull Party Barge*, *Lake Houseboat*, *Celestial Flagship*) can also nap while idling (`< 0.25 m/s`) with the sail lowered!
- **Lines Keep Fishing:** All deployed trotlines soak normally across the two hours, weather advances smoothly (counting toward `wait_weather` quests!), and tapping any key or mouse button finishes the fade early while advancing the full two hours once.
- **Rested (`6` Active Game Hours) & Bot's Dream Leads:**
  - Your **first catnap** outside an active Rested window grants **Rested** for `6` active game hours (`360` active play minutes) and—if there is an uncaught local standard species on your current water that hasn't already had a dream offered there—inspires a **Bot's Dream** clue!
  - Example dream note: *“I dreamed of Sunny near north flats.”* It names the species' folk/true name and its **highest-affinity habitat zone** on that water, saving permanently under *What we heard* on that species' Book spread.
  - One unread dream waits in the primary slot at a time (opening `J` jumps straight to that spread!). Cooking **[Huckleberry Fish Pie](../equipment/baits-and-kitchen.md#cooked-picnic-dishes)** queues an **extra dream lead** on your next catnap even if an unread dream is already waiting or Rested is still active.
