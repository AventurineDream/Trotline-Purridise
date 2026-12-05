# Manual QA checklist

Use a **disposable save** for every pass: launch with `--save <scratch>` (for example, a temporary path outside the repository). Never point QA at the normal save. This checklist describes intended play, not implementation internals; leave unclear or unavailable features unmarked and note what build was used.

## Smoke pass (about 60–90 minutes; non-starter boat access may add time)

### Clean start, title, prologue
- [ ] **Precondition:** disposable save path does not exist. On the title, choose **Start the morning**, then pick a pace. **Expect:** title/start flow is legible; Cozy is the default (Old Salt is the other choice), the Skipper creator follows the pace choice, and the prologue introduces the Skipper, Bot, and starter jon boat without requiring prior knowledge.
- [ ] Choose Cozy and begin; follow the opening guidance. **Expect:** reach a fishable spot and set a line promptly; the experience is calm, with no fail state or hurry.
- [ ] With a save present, the title offers **New morning**. Choose it, inspect the confirmation and cancel with Escape. **Expect:** cancellation leaves the current scratch progress intact.

### Boat controls, set / soak / haul / sell
- [ ] Idle the boat, then press **F** at a valid spot; choose the line tier and bait if offered, and observe it on the chart/HUD. **Expect:** the bait menu opens only when the boat is slow enough (otherwise "Idle the boat before you set." appears); the line shows its state; bait and hook information are understandable.
- [ ] **W/S** changes throttle, **A/D** steers, **Shift** returns to idle, **Space** drops or weighs the anchor; try brief taps and held inputs. **Expect:** controls respond and idle/coast is clear. With Auto anchor Off (the default), W/S does not lift the anchor; Space weighs it ("Anchor up.") and thrust returns to the throttle lever you kept. Dropping at speed bleeds speed off over a few seconds, not a dead stop ("Anchor down."), and the engine stays on. Holding **W** while anchored drags the anchor slowly, far slower than powered speed; releasing it lets the boat come to rest.
- [ ] **V** toggles the engine. **Expect:** "Engine on. V stops it." or "Engine off."; with the engine off a fuelled boat makes no thrust and burns no fuel; with it on at zero throttle it burns a small share (about 4% of full-throttle burn in the current mode), not while docked.
- [ ] Let a line soak with no bite, then check with **E**. **Expect:** empty/bait states are understandable; no penalty for an empty haul. Try rebaiting and pulling the line.
- [ ] **Bite pace.** On Little Briar, set a 12-hook worm line in open water, anchor, and let 12 game hours pass (**T** to 12×), then check it. **Expect:** roughly 4 to 8 fish on it (a fish hooked early may already be tired). Leave another worm line soaking 30 game hours without checking. **Expect:** no hook still holds untouched bait; each has a fish, or is bare because its fish got away. Set a line on the flats and one by the landing with the same bait: the flats fill clearly faster. Try liver in the creek inlet after dark: mostly catfish and bullheads.
- [ ] Haul a line with a catch. **Expect:** hook-by-hook progress and catch details are readable; resolve catches by keeping or releasing; book credit is retained either way.
- [ ] At a landing, sell ordinary fish and inspect the result. **Expect:** money updates clearly; no unexpected loss of protected/Treasured fish.
- [ ] **Boundary:** fill the livewell, then haul another eligible catch. **Expect:** any required release is explicitly indicated; nothing is silently discarded.
- [ ] **Boundary:** leave a fish hooked beyond the 13-game-hour spoilage window. **Expect:** it is described as having gotten away; no other possession is lost.
- [ ] **Boundary:** leave lines soaking while the game is closed for a short interval, well under the offline cap (72 real hours in Cozy, 36 in Old Salt, by the save's mode). **Expect:** on return the lines fished for the whole interval; a fish hooked more than 13 game hours before your return has gotten away under the normal hook rule, not because of the cap.

### Menus, book, quests, NPCs
- [ ] Open chart (**Tab**), journal (**J**), livewell (**I**), the Field Guide (**H**, from play; Help is also in the pause menu) and pause (**Esc**). Navigate with **W/S** or the arrows, change tabs with **A/D**, Enter/Space to select, Escape to close, and click or use the mouse wheel where a list is shown. **Expect:** world time pauses in menus and controls are explained.
- [ ] Browse Fish, Book, Ripples & Keepsakes, Story, Watch and Week pages. **Expect:** unknown fish retain rumor/silhouette presentation; recorded catches add found information; long notes can be turned through.
- [ ] Review an available quest and hail a nearby NPC with **C** when slow and within range. **Expect:** offers/objectives and progress are understandable; declining does not permanently remove an offer; showing a fish does not consume it.
- [ ] **Quest places.** Accept Pip & Pebble's first quest (Little Briar), then open the chart (**Tab**). **Expect:** three gold diamonds at the reed openings, listed under QUEST in the key, and the HUD reads "0 of 3 scouted". On the water there is a dense reed bed with three open channels, each with a red-pennant stake at its mouth. Within reach of a stake, **B** sends Bot to it ("Bot shoves off toward …"); each scouted stake turns into a hollow grey diamond, and after the third the quest is ready. Cedar's practice and drift runs and Crater's survey spar and cove buoys stand in the water where the chart marks them.
- [ ] **Objective marker.** With Pip & Pebble's scouting active, look toward the reeds. **Expect:** a gold diamond over each unscouted stake with its distance in feet beneath, a dotted stem down to the water; turn away and the markers pin to the left/right edges with arrows, clear of the HUD panels. Set Settings → Units to Metres: the distances, HUD speed (KM/H) and depth (M) switch. Scout a stake: its marker goes. With the quest ready, the marker sits over Pip & Pebble. Settings → Objective marker Off hides it. On a new morning, accept Grandmother's first quest (set a line near the landing). **Expect:** no diamond anywhere, and none over Grandmother; the chart shows only the dotted ring around the landing. Set the line: the diamond appears over her for the turn-in.
- [ ] Return to a needed NPC or host after completing an objective. **Expect:** sensible turn-in is available and rewards are not duplicated.

### Kitchen and food
- [ ] At a landing, open the shop with **E** and choose its **Kitchen** tab; press **K** from play to open the kitchen/pantry view. **Expect:** ingredients, prices, quantities and available dishes are clear.
- [ ] If eligible ingredients/fish are available, begin cooking, inspect confirmation, choose another eligible fish with Up/Down, then cancel once and confirm once. **Expect:** cancel spends nothing; confirmation previews ingredients/fish; cooking is a gentle skippable scene and does not consume protected, shiny, legendary or Treasured fish.
- [ ] Eat a Kibble Tin if available. **Expect:** it is a snack, not a replacement for an active picnic buff.

### Lake travel, boats, weather, time
- [ ] At a landing, inspect Boats and Lakes tabs; if funds/availability permit, switch boats and visit Cedar. First pull deployed lines before travel. **Expect:** travel is understandable; owned gear, records and catches persist; active boat/fuel differences are clear.
- [ ] Try **T** while anchored or idling; observe the lake clock/weather, then open a menu. **Expect:** time scale cycles as described (1×, 3×, 6×, 12×); under power it says "Idle the boat to change time."; world time pauses in menus.
- [ ] Try a short drive near shore/dock, then approach landing. **Expect:** boundaries/collisions are readable and do not trap the boat.
- [ ] If using daysailer/rowboat, verify sail or oars work as applicable; empty fuel/battery should not make travel impossible where the documented alternative propulsion applies.

### Cats, narrative, legendary stories
- [ ] Meet Bot and a host/neighbor; use **B** to send/recall Bot and **C** to hail a nearby cat. **Expect:** Bot reports useful scouting information and returns; dialogue and journal notes persist.
- [ ] Review chapter objectives, Watch cards and any legendary rumors available in this save. **Expect:** clues and current requirements are distinguishable; do not assume a gated encounter is ready merely from seeing its story.
- [ ] With a valid legendary catch on a line, check its first haul and a repeat. **Expect:** a calm first reveal of about five seconds that cannot be skipped until it completes; later reveals can be skipped or hurried. The book shows a framed photo and a cosmetic trophy; legendaries are always released, including Fire-Lizard and Zero-G Winch variants.

### Animation overhaul and custom Skipper (PR #135)
- [ ] **New game and live creator:** use the disposable save, start a new game, type a distinct name (for example, “Mochi”), and choose a visibly different coat/pattern and attire. Turn the preview and wait for its hello wave. **Expect:** the name is editable and the first key replaces the selected old name; the preview wears the chosen look, turns, and waves; Done keeps the draft and starts the prologue.
- [ ] **Pause editor and persistence:** open Pause → Your Skipper, make a temporary change, and press Escape; reopen and confirm it was discarded. Make a second change, choose Done, save and reload the scratch save. **Expect:** only the confirmed look and name persist.
- [ ] **First-person paws:** choose a tuxedo with an Ink coat and white bib/mitts, then inspect the visible paw(s) for the current hull. **Expect:** coat/pattern and mitt colours match the chosen look; attire colours are not painted onto the paws, so check attire on the preview or chase-camera figure. Use a rowboat with oars if both paws need to be visible.
- [ ] **Generated non-starter boat in chase view:** buy or use a disposable save that owns a generated non-starter hull (for example, River Runner Skiff or Classic Mahogany Runabout); set Camera view to Third Person. Sail and steer. **Expect:** the Skipper stands at the helm with feet on the deck (not floating or below it), wears the saved look, and leans with steering.
- [ ] **Jon in third person, tiller pose:** in the starter jon boat set Camera view to Third Person. Steer with **A/D** through full left and full right, hold a course, then idle near a cat and approach one. Check the GL renderer and a run started with `--software`. **Expect:** the Skipper stays planted to one side ahead of the grip, facing forward and slightly inward, with feet on the deck. Only the left arm reaches back and bends to keep its paw on the grip through the full sweep; the body neither slides nor leans with steer. The right paw waves when a cat is near and the boat is slow, and the head turns toward cats. The first-person paw holds the same shorter-arm tiller extension.
- [ ] **Attention and greeting:** in the chase view, idle near a cat, then move away; if two cats are nearby, pass between them. **Expect:** the Skipper looks toward nearby cats, eases attention when their directions oppose, and waves when close and slow, without a visible snap.
- [ ] **Reduced motion:** enable Reduced motion and watch an NPC, Bot, and the Skipper off the eye. **Expect:** clock-driven idle holds still; distance-driven attention and greeting can still respond.
- [ ] **Old-save migration (optional):** make a copy of a pre-creator v2 save without `v2.skipper` and launch only the copy. **Expect:** the default dusk-brown tabby is added, the one-time Continue hint appears, and the original save remains untouched.
- [ ] **Controller (if available):** use a gamepad to navigate/change a row, open Name with A, enter a distinct name with the d-pad and left stick, use Del/Space, and choose Done. Reopen, change the candidate, and press B. **Expect:** the on-screen keyboard sets the name only on Done; B discards just its candidate and stays in the creator. Creator Done persists the name after reload. An empty confirmed name becomes Fluffers. Keyboard/mouse activation still uses direct typing, with letters unaffected by action bindings; LB/RB still turn the preview outside the keyboard.

### Settings, input, gamepad, accessibility
- [ ] Open Pause → Settings; inspect Cozy/Old Salt, Camera view, Mouse look (default Normal), Auto anchor (default Off) and the available input/accessibility/audio controls. **Expect:** first person is default; third person is a steady, level chase view; authored story staging keeps priority.
- [ ] **Mouse look:** on the water in first person, move the pointer sideways, then up and down, then stop. Compare Off, Gentle, Normal and Quick in Settings. **Expect:** the view turns with the pointer during play, stops about 70 degrees either side, and eases back about 1.2 seconds after the pointer stops. A menu or Pause starts easing back at once. Reduced motion snaps the recentre. Off does not turn the view. Then switch to Third person and keep sweeping one way. **Expect:** the camera orbits all the way round the boat, with no stop at the window edge, and stays where you leave it, through Pause and a story shot; switching camera view puts it back behind the boat.
- [ ] Try keyboard and, if available, controller navigation. **Expect:** mappings match on-screen hints; hints follow the last-used device; releasing a menu direction before driving does not leave steering stuck.
- [ ] **Camera hotkey (#220):** in play, press **P** to switch between first and third person; a toast names the view now in use. Open Settings → Keyboard controls, confirm "Camera: first or third person" is listed, rebind it to another key, and check the new key toggles the view while **P** no longer does. Reload the save. **Expect:** the hotkey, the Camera view row and the saved choice all agree, and rebinding survives a reload.
- [ ] **Pointer confinement (#224):** on a desktop with a second display, or a window that can be dragged toward another monitor, play with the pointer hidden and sweep it toward the window edge and beyond. **Expect:** in play the pointer stays inside the game window and stays hidden, so mouse look cannot carry it to another display. Open Pause, Settings, the journal or the chart: the pointer shows and can leave the window. Alt-tab or click another app during play: the pointer is free again. Whale return shows the pointer but keeps it in the window. Record the SDL version if the grab does not hold.
- [ ] **Control hints (#225):** in play, read the bottom bar. **Expect:** it names Throttle (W/S), Steer (A/D), Idle, Engine (V, only on a motor boat), Set, Check (or Landing under sail), Tow (not under sail), Bot, Nap, Hail, Pause, Camera, Help and Hide hints, and each key matches its binding. Rebind throttle up in Keyboard controls: the bar shows the new key. Press **U**: the bar shrinks to one chip, "U  Show hints"; press **U** again to restore it, and check the state survives a reload. With a pad, the bar lists the pad buttons and a left-stick click toggles it. At 960×540 and 480×270 no hint overlaps another hint or a prompt; the corner panels stack above the bar. At 480×270 the ABOARD card and the ON THE WATER lines already overlapped before this change; record them, but they are not part of this item.
- [ ] Change text size, the dyslexia-friendly font, reduced motion, haul speed, captions and volumes where present. **Expect:** readable differences, reduced-motion presentation, non-color-only markers and relevant captions.
- [ ] **Boundary:** while steering/throttle is held, move focus away and back. **Expect:** pending input/menu repeat clears on focus loss; held controls follow current keyboard state as documented.

### Save, reload, resume
- [ ] Quit normally, relaunch using the same scratch save. **Expect:** money, catches, lines, bait, boats, fuel/battery, journal and quest progress persist; the anchor and engine on/off state are restored as saved; the throttle lever returns to idle and the sail is lowered.
- [ ] **Boundary:** save/reload with an active buff or an incomplete story/quest step if feasible. **Expect:** documented progress persists; timed effects do not advance while offline.

### Visual, audio, presentation boundaries
- [ ] Observe dawn/day/night and any available rain/mist; move and idle. **Expect:** water, lighting, weather and wake feel coherent; no obstructive camera movement while viewing shore.
- [ ] Listen for water, engine/oars, wind, wildlife and strike cues; press **M**. **Expect:** mute works and audio mix remains calm.
- [ ] **Boundary:** resize or use a second screen size/aspect ratio if available; check text, menus, HUD and fish cards. Try low-quality/software rendering if supported. **Expect:** essential information remains usable and presentation degrades gracefully.

## Human pass record — 2026-11-22

- Aven completed minimum-path steps 1–6 except the gamepad steps (she owns no gamepad). She filed 33 findings (items 1–33); item 34 records that steps 1–6 were completed.
- Fixes merged to main `7135e85`. Issue → PR: #138 PR170 · #139 PR171 · #140 PR172 · #141 PR173 · #142 PR174 · #143 PR175 · #144 PR176 · #145 PR177 · #146 PR178 · #147 PR181 · #148 PR179 · #149 PR182 · #150 PR180 · #151 PR183 · #152 PR184 · #153 PR185 · #154 PR186 · #155 PR187 · #156 PR188 · #158 PR189 · #159 PR190 · #160 PR191 · #161 PR193 · #162 PR194 · #163 PR195 · #164 PR197 · #165 PR196 · #166 PR198 · #167 PR200 and PR201 · #168 PR202 · #169 PR199 · #192 PR203. **#157 is still open.**
- No agent ran a human pass. The retest boxes below are for Aven's own run; leave them unchecked until she performs them.

## Retest after the 2026-11-22 human pass (main 7135e85)

Verified against code at `7135e85`. Gamepad is still untested by a human; nothing here is a gamepad pass. Where an item says "use the step above", it points at an existing step rather than repeating it.

### Title, loading and Field Guide

- [ ] **F1 · #138 / PR170 — loading quips.** Launch on a scratch save and read the loading card. **Expect:** the launch card shows the title and one quip, with no "Opening" line. At a landing use **E** → **Lakes** to travel to an unlocked lake. **Expect:** the travel card reads "Opening <lake name>..." with one quip under it; the old "Opening the Lake..." text is gone; a quip does not immediately repeat when another is available.
- [ ] **F13 · #138 / PR170 — per-lake quips.** On two or more visits to different lakes, read each arrival card. **Expect:** the card names the destination lake, and its quip comes from the shared pool or that lake's own pool.
- [ ] **F2 · #139 / PR171 — Field Guide.** In play press **H**. **Expect:** a lined notebook opens with two facing pages; a "More ›" or "Turn the page ›" cue shows where further pages exist; Left/Up and Right/Down (or the mouse wheel) turn spreads; **H** or **Esc** closes it.
- [ ] **F3 · #140 / PR172 — offline soak text.** Pause → **Help** → **TROT LINES**. **Expect:** record the soak text; it should state the offline caps (72 real hours in Cozy, 36 in Old Salt) and the 13-game-hour hook rule. Report any mismatch.
- [ ] **F4 · #141 / PR173 — boat information.** Pause → **Help** → **BOATS AND OTHER WATERS**. **Expect:** "Boats tab: 24 boats in 8 tiers." appears on the page.
- [ ] **F5 · #142 / PR174 — week.** Press **J** → **Week**. **Expect:** the seven days run Sunday through Saturday; a game day changes at 6 AM.
- [ ] **F21 · #157 — OPEN (issue not closed; requested wording is already in main).** Start a new game and follow the prologue to Grandmother Whiskers' book scene after your first fish. Record her words about the book, verbatim, and any choice text you pick ("What kind of note?"). **Expect:** a recorded transcript. The 7135e85 `pro_05` asset already says "the landing's old fish book, the Fishypedia" and "It's mostly stories, and not every one happened quite the way it's told." A matching live transcript is evidence for Aven's closure decision; do not close #157 from this step.

### Saves and menus

- [ ] **F6a · #143 / PR175 — pointer and wheel in menus.** Click rows and tabs and scroll the wheel on the title, pause menu, Settings, Help and the journal. **Expect:** clicks act on the controls drawn on screen; the wheel scrolls or turns pages on those screens.
- [ ] **F6b · #144 / PR176 — named saves.** Title → **Saves** → **New save**; name the Skipper in the creator, then create a second save with the same Player Name. Select a save → **Rename** → type → Enter or **Save name**. **Expect:** the browser heading reads **SAVES**; the duplicate gets a " 2" suffix (for example "Mochi 2"); rename mode reads **RENAME SAVE**; slots live in `slots/<slug>/save.json` beside the `--save` path.
- [ ] **F6c · #205 — delete a save.** With at least two saves, Title → **Saves**; the action row reads **Continue · Rename · New save · Delete · Make main · Back**. Select a save → **Delete**; cancel once with Escape, then delete it with Enter or the confirmation's **Delete**. **Expect:** the heading reads **DELETE SAVE** and names the save before anything is removed; Escape keeps it; after confirming, the slot is gone from the list and the remaining saves still load. Deleting the save you were playing leaves the title on **Start the morning** and nothing writes it back.
- [ ] **F6d — change the main save.** With a main save and a named save, Title → **Saves**, select the named save → **Make main**. **Expect:** the note reads "<name> is now the main save."; that save moves to the top of the list marked **· main save**, and the old main save is listed under the name it showed. Quit and relaunch: the game opens the new main save. Do it again while playing either of the two saves: keep playing a minute, quit, and that save (not the other) has the new progress.

### Skipper creator and cats

- [ ] **F7 · #145 / PR177 — folded ears.** Pause → **Your Skipper** → **Ears**; cycle to **Folded back**, **Folded left** and **Folded right**; Done after each. **Expect:** the preview shows the ears folded as labelled; record whether Folded back lays them backward and whether left and right fold to their own sides.
- [ ] **F8 · #146 / PR178 — tails.** Pause → **Your Skipper** → **Tail**; pick a tail, Done, then view from Third person. **Expect:** the tail root joins the body; record any visible gap at the rump.
- [ ] **F9 · #147 / PR181, #212 — coats.** Pause → **Your Skipper** → **FUR**; compare **Short**, **Long** and **Hairless** (Curly was removed in #212; a save that used it shows Short). **Expect:** record how Hairless compares with Short and Long in the preview and the chase view.
- [ ] **F9b · #211 — tails.** **TAIL** cycles **Long**, **Plume**, **Bobbed**, **Short** and **None**. **Expect:** None shows no tail at all; Short is the stub the old "None (Manx)" drew, and a save made before #211 with that tail still shows the stub.
- [ ] **F10 · #148 / PR179 — specs and goggles finishes.** Pause → **Your Skipper** → **HAT & SPECS** → Spectacles, then cycle **HAT COLOR**; repeat with Goggles. **Expect:** Brass, Silver, Gold and Rose gold are selectable for both, and the choice survives Done and reload.
- [ ] **F11 · #149 / PR182, #216 — jackets.** Pause → **Your Skipper** → **JACKET**; compare the kinds, then choose different **JACKET COLOR** and **TRIM COLOR** swatches. **Expect:** both pickers offer the same expanded cloth palette, including Pink; shell and pocket/button/edge colours change independently in the preview. Changing the main colour or garment keeps the trim. Done and reload preserve both. A save without a chosen trim keeps its previous contrasting colour.
- [ ] **F12 · #150 / PR180 — colours.** Cycle **Coat** and **Eyes** through their swatches. **Expect:** Coat offers 17 swatches and Eyes offers 11 in code; record the colours you see.

### Boat handling

- [ ] **F14 · #151 / PR183 — manual anchor.** Settings → **Auto anchor** (default Off). With it Off: anchor with **Space**, then hold **W**. Turn Auto anchor On and repeat. **Expect:** Off: W does not lift the anchor; Space weighs it ("Anchor up."). On: a throttle input lifts the anchor ("Anchor up.").
- [ ] **F16 · #151 / PR183 — drop at speed.** Drive forward with **W** until the boat is clearly moving, release **W**, then press **Space**. (The internal threshold is 0.4 m/s; no speed readout is shown.) **Expect:** the boat keeps moving and slows over about 2 to 5 seconds, not at once; the engine stays on and the lever keeps its setting. **#226:** with the anchor down, hold **W** to drag it slowly; the boat creeps at a fraction of powered speed and does not sail on the wind. An idle anchored boat stays put.
- [ ] **F15 · #152 / PR184 — restricted water.** Hold a line and press **F** on a no-line spot (for example, at the landing). **Expect:** the warning "The landing is a no-line zone." shows for its reading time and no bait menu opens. In permitted water the bait menu still opens.
- [ ] **F17 · #153 / PR185 — ignition.** On a fuelled hull press **V**, then idle away from the landing for a few game minutes. **Expect:** "Engine on. V stops it." or "Engine off."; engine off means no thrust and no fuel burn; engine on at zero throttle burns about 4% of the full-throttle burn in the current mode, not while docked. The engine state survives save and Continue.
- [ ] **F24 · #160 and #192 / PR191, PR203 — starter jon boat in third person.** Use the jon tiller step in the Skipper section above. Also check the transom and outboard. **Expect:** record whether the transom is closed and the tiller outboard is mounted on it.
- [ ] **F25 · #161 / PR193 — reverse wake.** In open water, drive forward, then reverse with **S** while watching the wake. **Expect:** record where the wake and bow wave sit while reversing.
- [ ] **F27 · #163 / PR195 — bait returns on pull.** Set a baited line with **F**; before any hook takes a fish, pull it with **E**. Note bait before and after. **Expect:** unused hooks' bait returns to the box, up to its capacity; the coil toast reports the returned bait (record its wording).
- [ ] **F28 · #164 / PR197 — lake transition responsiveness.** Pull all lines at a landing, then **E** → **Lakes** → an unlocked lake. **Expect:** the window keeps responding while the loading card shows; the arrival happens after the lake is built.

### Bot and dialogue

- [ ] **F18 · #154 / PR186 — Bot's name and portrait.** Send Bot with **B**, then read his lines in a Bot conversation and in Grandmother Whiskers' chat. **Expect:** record whether Bot's lines show his own name and portrait, including in the chat box.
- [ ] **F19 · #155 / PR187 — Bot's toasts.** Send Bot with **B** and read his toast; then open Pause while a Bot toast is up and return. **Expect:** Bot's toasts stay up for their reading time plus 3 seconds, capped at 9 seconds; the timer pauses while a menu is open.
- [ ] **F20 · #156 / PR188 — time tip.** Close Grandmother Whiskers' first conversation. **Expect:** once, the toast "Bot: Anchor, then press T to let time run faster." (the key shown is your bound time key).
- [ ] **F26 · #162 / PR194 — reboard.** Send Bot with **B** toward a deployed line, then pull that line. **Expect:** Bot's target clears and he comes aboard with "Bot: Line's in. Coming aboard."

### HUD and chart

- [ ] **F22 · #158 / PR189 — HUD.** In play with an active quest. **Expect:** the weather text and the quest tracker each show in their own HUD panel without overlap; record where each sits.
- [ ] **F23 · #159 / PR190 — chart colours.** Press **Tab** and compare resident pins with their places. **Expect:** residents use distinct chart-only colours; cats are round pins, Bot is a triangle, your boat is a round dot with a heading mark, and Trinidad Cove is a ringed diamond.
- [ ] **F29 · #165 / PR196 — corner zoom.** In play press **X** repeatedly. **Expect:** the corner chart cycles 1× → 2× → 4× → 1×, centred on the boat and clamped to the lake bounds.

### Visuals and audio

- [ ] **F30 · #166 / PR198 — mouse look.** Use the Mouse look step in the smoke pass. **Expect:** as written there; Off does not turn the view.
- [ ] **F31 · #167 / PR200, PR201 — foliage.** Visit the shorelines of Briar, Cedar, Flathead, Crater and Nebula. **Expect:** each shore's trees and leaf tint differ by lake; record what you see on each shore, including any density difference.
- [ ] **F32 · #168 / PR202 — soundtrack and nature audio.** Listen on each lake through several rests. **Expect:** each lake cycles its own five-or-six-piece playlist, each piece plays once per rotation before the seeded shuffle repeats and does not immediately repeat after a return; rests are 60–120 seconds and pieces are 60–150 seconds. The nature layer is trimmed to 25% of its authored level. "Gentle" is your judgment; record the titles/count and whether the mix works for you.

### Devmode

- [ ] **F33 · #169 / PR199 — Devmode key on the badge.** Use the opt-in step in Devmode checks above. **Expect:** as written there.

## Optional deeper pass (time permitting)

- [ ] Start a separate scratch save in Old Salt. Observe needs prompts and snooze; eat, navigate and nap as appropriate. **Expect:** penalties remain mild, never remove possessions or prevent steering/hauling/tow; Cozy switching clears needs.
- [ ] Check an eligible shiny, protected fish or legendary only when encountered naturally. **Expect:** special disposition/protection is explicit; shiny identification uses more than color alone; legendary release is not confused with ordinary sale.
- [ ] Visit later waters as unlocked; compare shoreline, weather, fishing areas, chart and travel. **Expect:** lake identity is apparent and chapter unlocks follow the documented sequence.
- [ ] Try optional Sunday cookout, recipes, Bot tools, catnap and additional boat traits when available. **Expect:** prompts and confirmations communicate costs/effects; skipped optional content does not block the cozy fishing loop.

## Devmode checks

- [ ] **Opt-in / inert when off:** launch a disposable save with `--dev`. Expect a persistent DEV marker that names the toggle key (``[`] tools`` on a US layout; after switching the compositor's layout to German (Hyprland `input:kb_layout = "de"`; `setxkbmap de` only reaches an X11/XWayland window), within a second, ``[Grave] tools``, never the US glyph; as the window narrows the fps readout drops first, then the word, and the key stays until the badge is a bare DEV). Verify opening/closing the panel and using cheats do not write to that save. With an existing scratch save, apply a cheat on the title and choose Continue; expect the in-memory effect to remain and the save bytes to stay unchanged. Grave opens the panel on title, gameplay, and menus; Esc and grave close it. Repeat without `--dev`; expect no marker or panel, and grave to leave game state unchanged.
- [ ] **Settings toggle (#229):** launch a disposable save without `--dev`, open Settings from the pause menu, and confirm the **Dev mode** row reads Off with no DEV badge. Choose On (Enter or Right): expect the DEV badge and grave panel, and the toast "saves pause". Apply +$1,000, then turn Dev mode Off: expect the badge and panel gone, the $1,000 kept, and the toast "Saves resume and keep dev changes". Quit and relaunch without `--dev`: expect no badge and the cheat's money in the save. Then run **Reset in-memory session**, turn Dev mode Off, and use Main menu, then Continue: expect the save file's pre-reset progress back, never the reset session. Check the Dev mode row fits at 480x270 and 960x540.
- [ ] **Input ownership:** open the panel over the title and a gameplay/menu screen. Use Up/Down or W/S to choose and Left/Right or A/D to change a fish/lake choice; Enter/Space activates. Also click and scroll over the underlying screen. Expect keyboard, mouse and gamepad input not to reach the underlying screen or boat while the panel is open.
- [ ] **+$1,000:** record the current balance, select **+$1,000**, and activate. Expect the balance to increase by exactly $1,000.
- [ ] **Refill bait:** use a save with a partially full bait box, select **Refill bait**, and activate. Expect worms to fill only the remaining capacity; bait total never exceeds the displayed box capacity.
- [ ] **Starter kit:** record money and bait, select **Starter kit**, and activate. Expect $1,000 added and the bait box filled to capacity.
- [ ] **Advance 1 game hour:** set a line first, record the lake clock, then activate this command from play. Expect exactly 60 game minutes to pass through the normal simulation and any resulting catches to use normal rules.
- [ ] **Catch standard fish:** deploy a line with an empty hook, choose an authored standard fish with Left/Right, then activate. Expect that fish on the next open hook; no legendary species are selectable.
- [ ] **Fill first line:** deploy a line with multiple open hooks, activate this command, and inspect the catch list. Expect every available open hook on the first line filled with distinct authored standard species; existing catches remain unchanged.
- [ ] **Change lake:** at a landing with no deployed lines, select any authored lake and activate. **Expect:** that route unlocks only in memory, then uses the ordinary safe-travel transition; if underway or lines are deployed, the cheat explains why and leaves the location unchanged.
- [ ] **Set up Old Lantern encounter:** in Little Briar, bring deployed lines aboard, retain a held line, and make room for 12 bait pieces; activate the command. Expect the authored Old Lantern line at its required site/time with spotlight and the real legendary hook evaluator, not a fabricated catch. If fixture setup cannot meet an invariant, it must explain why without corrupting the save state.
- [ ] **Reset in-memory session:** activate **Reset in-memory session**. Choose Cancel and verify current money/progress remain. Open the prompt again, explicitly choose Reset. Expect the confirmation to close into a fresh Little Briar session. Close/relaunch using the same scratch save; expect no file deletion or reset from Devmode.

## Historical verification — 2026-11-13

The checklist remains reusable; unchecked boxes are not claims of a complete
manual playthrough. The real-window replay below was captured on the pass2
worktree before its rebase, based at `6ae08f3`. The final PR integrates with
`main` at `797c317`; no post-rebase live-window replay was performed.

- **Headless gameplay/input:** new-game flow, set/soak/haul, keep/release/rebait/pull,
  kitchen confirmation/cancellation/skipping, quest turn-in, boat purchase/switching,
  empty-tank sailing, empty-battery oars, line-deployed travel refusal, time-scale
  cycling, offline soak, buff reload, Cozy switching, start-over cancellation, and
  alternate window sizes. Disposable saves/in-memory state only; not the normal save.
- **Pre-rebase live replay:** title, Cozy prompt, dialogue, chart and all five lakes at
  1200×675 on HDMI-A-1. The DEV panel title and performance badge were separated;
  the chart and lagoon transition were captured. Earlier QA notes also record
  a camera-view toggle and hull framing; these were not repeated after integrating
  upstream V1-42–V1-44.
- **Current local verification:** the focused review-fix suite ran 89 tests
  successfully. Native and software `python -m fishing --selftest` both
  reported `selftest ok`. A full suite on the earlier rebased head ran 865
  tests successfully (1 skipped); the latest full-suite rerun exceeded the
  600-second command timeout while the long playthrough test was running, with
  no assertion failure reported before timeout. Local Python was 3.15.2;
  GitHub validation targets Python 3.12, and its exact-head push check remains
  the merge gate.
- **Final 1,200-frame benchmarks:** all four tiers reported complete five-lake
  coverage after restoring the HDR shader setup and copy-on-ingest audio samples.
  The primary renderer is closed before the separate play-loop measurement so
  the peak does not count two renderers at once. Combined process RSS plus
  DRM-reported GPU allocation is checked against 3,000,000,000 bytes on every
  frame:

  | Detail | 3D target at 1440×810 | Play-loop p50 / p95 at 1200×675 | Peak combined MiB |
  | --- | ---: | ---: | ---: |
  | Low | 792×445 | 17.39 / 21.23 ms | 603 |
  | Standard | 864×486 | 19.23 / 27.99 ms | 1,202 |
  | High | 1296×729 | 30.35 / 48.24 ms | 1,588 |
  | Ultra | 1440×810 | 34.77 / 40.30 ms | 2,643 |

- **Performance tradeoff:** Standard at 60% of window resolution missed the
  earlier ~17 ms p50 target by about 2.2 ms on this loaded host. I kept 60%
  rather than lowering the default scene resolution further; the cost is a
  softer image.
- **Memory details:** Ultra peaked at 2,049 MiB DRM GPU allocation and 2,643 MiB
  combined. Its audio bank used 117.87 MiB of the 150 MiB budget. That is
  19 MiB below the soft 2.6 GiB tier target and 218 MiB under the 3 GB hard
  ceiling; the 4x MSAA setting is retained for image quality.
- **CI gate:** GitHub run status is tracked on the PR. Per
  `docs/PR-REVIEW-POLICY.md`, the exact-head push `gameplay-tests` job must pass
  before merge.
- **Not established:** the final rebased window was not replayed; audio was not
  auditioned by ear, physical-controller operation was not tested, and a natural
  unlock/story playthrough was not completed.

## PR #135 review record — code head `f544b7e`, 2026-11-21

**Human play pass: pending.** The PR review asks for a human pass of the new-game flow, typed Skipper name, and a non-starter boat in chase camera. No human play session has been performed by the agent; leave all boxes in the feature section unchecked until Aven records the pass.

- **Code head validated:** `f544b7e` is a formatting-only follow-up to behavior head `0f0f67c`. On `0f0f67c`, `python -m unittest discover` passed 935 tests (1 skipped), `fishing.test_narrative` passed 37, `python -m fishing --selftest --software` passed, and native/software `--cats` shots passed. After spacing cleanup at `f544b7e`, `py_compile` and `unittest fishing.test_cats.Skipper fishing.test_skipper_creator` passed (29 tests).
- **GitHub validation:** the applicable `gameplay-tests`, `windows-tests`, package, smoke, and `second-review-pass` jobs passed on code head `f544b7e` at the time recorded. Conditional macOS/Windows package jobs were skipped.
- **Review scope:** the remaining required verification is the human play pass above. Merge remains Aven's decision.
