# C0. Script frame — format, shared lines, travellers, system copy

*Approved expansion script. It replaces the matching parts of `05-SCRIPT.md` when the
expansion is implemented. This file explains how C1–C5 are marked and holds the lines that belong to no single lake.*

---

## 0. How to read the script files

**0.1 Files.** `C1` Little Briar (prologue, chapter 1, Briar side quests) · `C2` Cedar
Creek · `C3` Flathead Alpine · `C4` Crater Caldera · `C5` Starlight Nebula Lagoon and
the Homecoming. This file (`C0`) holds the shared barks, the travellers and the UI copy.
V3 quests q01–q12 keep their lines exactly as they are in `narrative_v1.json`, so
none of them appear here.

**0.2 Node headers.** Each node is `` `node_id` · STATUS (notes) ``:
- **KEPT:** the exact words already in `05-SCRIPT.md` or the content files. The note
  names the source (`story_c3_s1`, `wc_nyx_a` done, `05 §5.2`). Aven's `pro_05` edit
  is KEPT word for word.
- **REVISED:** an existing line with changed words. The note quotes the old text after
  "was".
- **NEW:** written for this expansion.
- A node that mixes old and new lines marks single bubbles: ⟨kept⟩ or ⟨new⟩ at the end
  of a bubble overrides the node's status for that bubble.

**0.3 Truth lines (05 §0 rule 4).** `[F] … · [U] …` is a live fact with its true-
fallback twin. `(` `fallback: silent` `)` means the line is skipped when the condition
is false. `(` `fallback: report` `)` means Bot gives the standard scout report instead.
An *cond:* line under a node names the live check. "Beats" (`heron_flight_north`,
`spring_steam`, `marker_glint`, `reflection_wobble` …) are short scripted ambient
moments that the observe task plays itself (`B5`); the line still carries
`fallback: silent` so a missed beat costs nothing.

**0.4 Friendship (Ripples and Keepsakes).** A cat's Ripple is granted when the first
task done for that cat completes. Their Keepsake is handed over in a one-bubble
`<cat>.befriend` node that plays once, on the first hail after their last task. Where
a cat's last task already ends with them giving something, that line is the
befriend and there is no separate node. This covers every side-quest giver (their
quest's done line) and a few main-quest gifts: Maeve's whistle, Belle's charm, Eli's
feather, Ashby's mug, Ember's binoculars, Comet's ribbon and Lyra's string. Quest order
makes sure such a gift line is always the cat's last favor: its quest requires the cat's
other quests (Aven's call, D13). The ten V3 cats keep Ripples 01–10 on their V3 quests.

**0.5 Node kinds.** The 05 §0 rule-5 set is `greeting`, `offer`, `accept`, `decline`,
`progress`, `ready`, `ready_wait`, `done` (completion) and `return`. Greetings are
unchanged unless a node says so. Task nodes are `tN.brief` (the next step, given on
hail), `tN.done`, `tN.wait` (a moving cat waiting), `tN.retrieve` (Bot brings something
up), `tN.hintK` (hint ladder), `tN.found` and `tN.after` (the next hail). An omitted
rule-5 node uses the 05 §6.0 fills plus §2 below.

**0.6 Journal lines.** `obj:` lines are generated from `quest-map.json` and are the only
place for numbers, hours, tiers and zone names used as rules. A quest's `obj:` line
appears at the moment the task becomes active, which is where it sits in the script.

**0.7 String ids.** Dialogue: `dlg.<node_id>.<n>`, with `.f` / `.u` on the two halves of
an `[F] · [U]` bubble. Journal: `obj.<quest>.t<k>`. UI: `ui.<area>.<name>`. KEPT strings
keep the content keys they already have; the implementation maps old keys to node ids.
Every NEW and REVISED string, and every `obj:` line, is listed in
`dialogue-strings.tsv` with its id, character count and placeholders.

---

## 1. Bot barks for the new mechanics · NEW

*Generic lines, used only when a task has no line of its own. Bot speaks at most once
per 20 real seconds except in direct response (05 §5).*

`bark.sketch.ready` · NEW (the pencil icon first appears for a subject that day; optional)
**Bot:** I could draw that. If you like.

`bark.sketch.done` · NEW (a sight with no line of its own)
**Bot:** Drawn. It is in the back of the book now, with the other notes.

`bark.sketch.sound` · NEW (a sound with no line of its own)
**Bot:** Drawn. You cannot draw a sound, so I drew whoever was making it.

`bark.sketch.finish` · NEW (once, after a witness-scene sketch prompt was skipped; `C1`)
**Bot:** Shall I finish the drawing? I left a gap where the good part goes.

`bark.retrieve.done` · NEW (a retrieve with no line of its own)
**Bot:** Got it. It is wet. Most things out here are.

`bark.place.done` · NEW (a placement with no line of its own)
**Bot:** There. It looks like it has always been there.

`bark.place.window` · NEW (at a mark with the item, outside its window)
**Bot:** This one wants the dark. We can come back after sunset.

`bark.follow.behind` · NEW (follow: the cat has stopped to wait)
**Bot:** Our friend has stopped to wait for us. Shall we catch up?

`bark.lead.behind` · NEW (lead: the cat is far behind)
**Bot:** Our friend is falling behind. A little slower, maybe.

`bark.follow.restart` · NEW (the first hail after a follow or lead restarted)
**Bot:** We lost our friend earlier, so they went back to start again. That is all right.

`bark.race.start` · NEW
**Bot:** Ready? I am. I was built ready.

`bark.hint.offer` · NEW (once, after the quiet stretch on a riddle; `C3`)
**Bot:** Would you like a hint? I have small ones and bigger ones.

`bark.hint.found` · NEW (a riddle spot with no line of its own)
**Bot:** There is something here. I think this is the place.

`bark.show.none` · NEW (a "show" task with nothing suitable aboard)
**Bot:** We have nothing to show yet. The livewell is very empty and very clean.

`bark.release.done` · NEW
**Bot:** Back it goes. Swim well.

`bark.lines_out.remaining` · NEW (a "lines up" task while lines are still set)
**Bot:** There are still lines in the water. I can hear them tugging.

`bark.slow.over` · NEW (a slow-sail task while over the slow speed; progress pauses)
**Bot:** A little slower, please. We are being slow on purpose today.

`bark.observe.start` · NEW
**Bot:** I will be quiet now. Mostly.

`bark.observe.drift` · NEW (the boat drifted out of the watch spot; progress pauses, never resets)
**Bot:** We drifted out a little. That is all right. The watching keeps.

`bark.cook_bait.done` · NEW
**Bot:** Bait is ready. It smells like a plan.

`bark.soak.short` · NEW (a soak-length catch task, line checked too early)
**Bot:** That line was not in long enough for this one. The patient fish are still thinking.

`bark.gathering.early` · NEW (at a gathering spot before its window)
**Bot:** We are early. Everyone will come at the right time. We can wait here, or come back.

---

## 2. Additions to the 05 §6.0 generic fills · NEW

`fill.wait` · NEW (a moving cat with no wait line of their own)
**Neighbor:** I'll wait here! Take your time.

`fill.ready` · NEW (back at the giver, with every task done)
**Neighbor:** Oh, you're back! Tell me everything.

`fill.return` · NEW (after the quest is done, if the cat's friend greet doesn't fit)
**Neighbor:** Good to see you, Skipper. Come by any time.

`fill.show.none` · NEW (a cat asked to look at a fish that isn't aboard)
**Neighbor:** Bring one by when you have it. I'm not going anywhere.

---

## 3. Travellers

### `sq_thistle` — *The Worst Joke on the Lake* · NEW (Tinker Thistle)

`sq_thistle.offer` · NEW (Tinker Thistle, at the barge on a Saturday)
**Tinker Thistle:** Tinker Thistle! Paints, trims and jokes. The jokes are free, which tells you what they're worth.
**Tinker Thistle:** I'm collecting the worst joke on the water. Ask around for me? Bring them next time my barge is in. Saturdays.
`obj:` Ask 3 cats, on any lakes, for their worst joke. Then find Tinker Thistle on a Saturday.  

*Asked "Got a bad joke?" while the quest is open, a cat answers with their own line if
they have one, or one of the three generic lines.*

`sq_thistle.joke.biscuit` · NEW
**Biscuit:** Why did the dough ball cross the lake? It didn't. It sank. Please don't drop crumbs.

`sq_thistle.joke.hank_mudpaw` · NEW
**Hank Mudpaw:** A fish walks into a bait shop. Doesn't. Fish can't walk. That's the joke. I don't tell it well.

`sq_thistle.joke.kit` · NEW
**Kit:** Knock knock! …Who's there? Me! Kit! ALL CLEAR! *(beat)* That's how it goes at the ranger station.

`sq_thistle.joke.bjorn` · NEW
**Bjorn:** Uncle's best joke is the boot. It isn't a joke. He thinks it is. Write that one down.

`sq_thistle.joke.bramble` · NEW
**Bramble:** Why did the cat nap in the snow? For science. *(shivering)* That isn't a joke. That's my week.

`sq_thistle.joke.ignis` · NEW
**Ignis:** *(whispering)* What's the quietest fish? *(loudly)* I DON'T KNOW. I was hoping you did.

`sq_thistle.joke.mist` · NEW
**Mist:** *(whisper)* A fog walks into a room… and nobody sees it. *(enormous sneeze)* …That's the joke.

`sq_thistle.joke.comet` · NEW
**Comet:** Knock knock! …I forgot the rest. That's the joke now!

`sq_thistle.joke.twinkle` · NEW
**Twinkle:** What's three and three? Lots! *(giggling)* It's always lots.

`sq_thistle.joke.orion_cat` · NEW
**Orion-Cat:** A rope asked me if I was a knot. I said I wasn't sure. I'm still not. Engineering humor.

`sq_thistle.joke.generic_1` · NEW
**Neighbor:** A joke? *(thinking very hard)* Fish. …That's all I've got. Sorry.

`sq_thistle.joke.generic_2` · NEW
**Neighbor:** Why did the boat cross the lake? To get to the other dock. I'm told it's a classic.

`sq_thistle.joke.generic_3` · NEW
**Neighbor:** I only know one, and I heard it from Thistle. Don't tell.

`sq_thistle.not_today` · NEW (Bot, once the jokes are gathered, on any day but Saturday)
**Bot:** Tinker Thistle only comes out on Saturdays. We will keep the jokes until then. They will not get any better.

`sq_thistle.done` · NEW (Tinker Thistle, on a Saturday)
**Tinker Thistle:** *(reading)* Oh, these are terrible. Truly awful. My collection is complete.
**Tinker Thistle:** Pick a shell paint. Any color you like. On the house. The jokes paid for it.

### `sq_pounce` — *Return to Sender* · NEW (Postmaster Pounce, Andi)

`sq_pounce.offer` · NEW (Postmaster Pounce)
**Postmaster Pounce:** Postmaster Pounce, at your service! Well. Mostly. I've a letter with the name smudged off. Rain. Rain hates me.
**Postmaster Pounce:** A frog stamp, a smell of pecans, and very careful handwriting. You know everyone. Who's it for?
`obj:` Work out who the smudged letter is for: a frog stamp, a pecan smell, and very careful handwriting.  

`sq_pounce.t1.hint1` · NEW (Bot hint ladder, `C3`)
**Bot:** The stamp has a frog on it. People pick a stamp for whoever opens the letter.

`sq_pounce.t1.hint2` · NEW
**Bot:** Someone who has never met a frog would love a frog stamp most of all.

`sq_pounce.t1.hint3` · NEW (the right name is circled in the picker)
**Bot:** I have circled one name. I think it is the right one. I am fairly sure.

`sq_pounce.t1.wrong_belle` · NEW (Belle Pecan picked; nothing else happens)
**Bot:** It smells of her pecans, but it isn't her writing. I think it was written near her stand, not by her.

`sq_pounce.t1.wrong_pip` · NEW (Pip & Pebble picked; nothing else happens)
**Bot:** The handwriting looks like theirs. I think they wrote it. Nobody sends themselves a frog, though.

`sq_pounce.t1.done` · NEW (Andi picked)
**Bot:** Andi. It has to be Andi. Nobody else would want a frog stamp that much.
`obj:` Deliver the letter to Andi at Cosmic Drift Station.  

`sq_pounce.t2.done` · NEW (Andi)
**Andi:** A LETTER? For me? *(reading)* It's from Pip and Pebble! On the lakes below! They drew a frog. A FRIENDLY frog!

`sq_pounce.done` · NEW (Postmaster Pounce)
**Postmaster Pounce:** Delivered! You've a postmaster's nose, Skipper. Here, a stamp for your book. Inside cover, top left. That's where they go.

---

## 4. System and UI copy · NEW

*These are UI strings, not dialogue. They join the localized UI set. None has a
placeholder; a toast shows an item's icon and name beside the text, never inside it.*

`ui.satchel.title` · NEW — Satchel  
`ui.satchel.empty` · NEW — Nothing in the satchel.  
`ui.satchel.added` · NEW — Added to the satchel  
`ui.satchel.given` · NEW — Handed over  
`ui.controls.sketch` · NEW — Sketch  
`ui.sketch.prompt` · NEW — Sketch this  
`ui.book.field_notes` · NEW — Field Notes  
`ui.book.field_notes.empty` · NEW — Nothing drawn here yet.  
`ui.book.solved_alone` · NEW — Solved without help  
`ui.journal.ask_bot` · NEW — Ask Bot  
`ui.journal.favors` · NEW — Favors  
`ui.hail.show_fish` · NEW — Show fish  
`ui.hail.joke` · NEW — Got a bad joke?  
`ui.hail.ask_reeds` · NEW — Ask about the reeds  
`ui.livewell.release_here` · NEW — Release here  
`ui.throttle.slow` · NEW — Going slowly on purpose  
`ui.follow.keep_up` · NEW — Keep up  
`ui.place.after_dark` · NEW — After dark  
`ui.place.hang_birdhouse` · NEW — Hang the birdhouse  
`ui.place.hang_lantern` · NEW — Hang the lantern  
`ui.place.set_buoy` · NEW — Set the buoy  
`ui.place.refill_lamp` · NEW — Refill the lamp  
`ui.place.set_jug` · NEW — Set the jug  
`ui.place.scatter_crumbs` · NEW — Scatter the crumbs  
`ui.place.tie_mooring` · NEW — Tie the mooring  
`ui.deduce.title` · NEW — Who is it for?  
`ui.deduce.choose` · NEW — Choose  
`ui.sound.drum` · NEW — A drum grunts under the boat.  
`ui.save.older_story` · NEW — This save is from an earlier version of the story. Start a new game?  


**Quest items (`B2`, `quest_items.json`): 25 items, a name and a description each.**

`ui.item.crayon_tin.name` · NEW — Crayon tin  
`ui.item.crayon_tin.desc` · NEW — Pebble's crayons. Damp. All the greens are short.  
`ui.item.birdhouse.name` · NEW — Birdhouse  
`ui.item.birdhouse.desc` · NEW — One of Silas's. Built for wrens, or anyone polite.  
`ui.item.crumb_sack.name` · NEW — Crumb sack  
`ui.item.crumb_sack.desc` · NEW — Biscuit's crumbs. For watching, not for eating.  
`ui.item.blue_cork.name` · NEW — Blue cork  
`ui.item.blue_cork.desc` · NEW — From Patch's box of lost things. It smells of Doc's jug.  
`ui.item.practice_buoy.name` · NEW — Practice buoy  
`ui.item.practice_buoy.desc` · NEW — Captain Maeve's. The shackle squeaks.  
`ui.item.mended_buoy.name` · NEW — Mended buoy  
`ui.item.mended_buoy.desc` · NEW — Sparky's new shackle. It squeaks less. Mostly.  
`ui.item.lamp_oil.name` · NEW — Lamp oil  
`ui.item.lamp_oil.desc` · NEW — Doc's good can, for Señora Luz's lamp.  
`ui.item.blue_jug.name` · NEW — Blue jug  
`ui.item.blue_jug.desc` · NEW — Doc's old marker jug. Full of lake.  
`ui.item.pie_slice.name` · NEW — Slice of pie  
`ui.item.pie_slice.desc` · NEW — Huckleberry pie, still warm. For Bramble.  
`ui.item.old_basket.name` · NEW — Old basket  
`ui.item.old_basket.desc` · NEW — Willa's basket. The lid has the Captain's writing in it.  
`ui.item.lens_cap.name` · NEW — Lens cap  
`ui.item.lens_cap.desc` · NEW — Freya's. Very cold.  
`ui.item.pumice_stone.name` · NEW — Pumice stone  
`ui.item.pumice_stone.desc` · NEW — A stone that floats. Bea will want it.  
`ui.item.glass_pebble.name` · NEW — Glass pebble  
`ui.item.glass_pebble.desc` · NEW — Black glass from under the survey marker.  
`ui.item.moon_spoon.name` · NEW — Moon-milk spoon  
`ui.item.moon_spoon.desc` · NEW — From the pudding. Selene can grow things from it.  
`ui.item.survey_buoys.name` · NEW — Survey buoys  
`ui.item.survey_buoys.desc` · NEW — Professor Astra-9's. They hum a little.  
`ui.item.good_thread.name` · NEW — Good thread  
`ui.item.good_thread.desc` · NEW — Grandmother's. It held a pie crust together once.  
`ui.item.towel.name` · NEW — Dry towel  
`ui.item.towel.desc` · NEW — From Grandmother's porch, for Marigold.  
`ui.item.cocoa_thermos.name` · NEW — Cocoa thermos  
`ui.item.cocoa_thermos.desc` · NEW — Ashby's fog cocoa. Keeps hot for a week.  
`ui.item.lake_stone.name` · NEW — Lake stone  
`ui.item.lake_stone.desc` · NEW — A stone for Basalt Bea's collection.  
`ui.item.your_lantern.name` · NEW — Your lantern  
`ui.item.your_lantern.desc` · NEW — Fumi made it in your color.  
`ui.item.light_reed.name` · NEW — Light-reed  
`ui.item.light_reed.desc` · NEW — It hums. Lyra wants it for a harp string.  
`ui.item.smudged_letter.name` · NEW — Smudged letter  
`ui.item.smudged_letter.desc` · NEW — A frog stamp, a smell of pecans, no name.  
`ui.item.paper_lantern.name` · NEW — Paper lantern  
`ui.item.paper_lantern.desc` · NEW — Fumi's, for the bathhouse walk.  
`ui.item.dock_lantern.name` · NEW — Dock lantern  
`ui.item.dock_lantern.desc` · NEW — For the reading at Briar Landing.  
`ui.item.mooring_line.name` · NEW — Mooring line  
`ui.item.mooring_line.desc` · NEW — For Selene's garden raft. Orion-Cat's knot goes on it.  

*Journal "favors" counter (`B11`): the card shows the Favors label and two numbers
drawn by the UI ("2 / 3"), so no sentence is built around a number.*
