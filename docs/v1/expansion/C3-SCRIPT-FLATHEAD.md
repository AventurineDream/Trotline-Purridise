# C3. Script — Flathead Alpine (chapter 3, Flathead side quests)

*Approved expansion script. Format and markers: see `C0-SCRIPT-FRAME.md` §0. Greetings and
friend greets for every Flathead cat are unchanged (`05 §6.3`) unless a node here says
otherwise.*

**Truth note for this chapter.** The cold layer in the simulation is shallowest around
09:00 and deepest around 21:00 (`bottools.cold_layer_m`). Every line below that says
where the cold is agrees with that. Huckleberry's old "forty feet" note fails in the
late afternoon, so his test (`mq_flathead_1.t1`) is set for after his nap.

---

## 1. `mq_flathead_1` — *Warm Your Paws* · NEW (Captain Huckleberry, Bramble)

`mq_flathead_1.offer` · KEPT (`story_c3_s1`, first three bubbles)
**Captain Huckleberry:** Ho-ho! The Skipper! Doc said you'd come. Warm your paws by the stove, I've got a story—
**Captain Huckleberry:** —it's about my note. *"Lake trout, forty feet, every day, guaranteed."* Thirty winters it worked. This summer? Nothing!
**Captain Huckleberry:** Either the fish have moved or I've got old. Bet you a pie it's the fish.

`mq_flathead_1.accept` · NEW
**Captain Huckleberry:** Try it my way first. Forty feet, right after my afternoon nap. If it works for you, I'll eat my hat.
`obj:` Try Huckleberry's old note: set a line at 35–45 ft in Glacial trench between 16:00 and 20:00, and check it after 30 active minutes.  

`mq_flathead_1.t1.done` · NEW
**Bot:** [F] No cold-water fish at forty feet this afternoon. The note did not work for us either. · [U] One cold-water fish at forty feet. Just one. I do not think that is "every day".
*cond:* the haul held no fish tagged `cold`.

`mq_flathead_1.t2.brief` · NEW (Captain Huckleberry, on hail)
**Captain Huckleberry:** Nothing? Ho! Told you. Come in, the stove's yours. Cook whatever you like and I'll tell you a story while it bubbles.
`obj:` Warm up: cook any dish at the outpost stove.  

`mq_flathead_1.t2.done` · NEW
**Captain Huckleberry:** Now that's a supper. Bramble's out on the flats freezing again. Run a slice of pie out there, would you?
`obj:` Carry a warm huckleberry pie to Bramble on Gravel flats.  

`mq_flathead_1.t3.done` · NEW (Bramble)
**Bramble:** Pie! Warm pie! *(muffled)* Data: pie works. Tell the Captain thank you.

`mq_flathead_1.t4.brief` · NEW (Captain Huckleberry, next hail)
**Captain Huckleberry:** Every newcomer signs my guestbook. You draw? Even better! Draw the wind in the larches. Nobody's managed it.
`obj:` Sketch the wind in the larches for the outpost guestbook.  

`mq_flathead_1.t4.done` · NEW
**Bot:** Drawn. Wind is hard to draw. I drew the larches leaning and the needles going sideways.

`mq_flathead_1.progress` · NEW
**Captain Huckleberry:** Take your time! I've got stories enough to fill it. Have I told you the one about the boot?

`mq_flathead_1.ready` · NEW
**Captain Huckleberry:** Ho! You're back! Sit, sit. Where was I?

`mq_flathead_1.done` · NEW
**Captain Huckleberry:** Pie delivered, guestbook signed, and my note's no good. Ho-ho! Best day in weeks!
**Captain Huckleberry:** Ask around. Dakota knows the wind, Freya knows the light, and my nephew knows every story I ever told.
**Captain Huckleberry:** Somebody out there knows where my trout went.

---

## 2. `mq_flathead_2` — *One Wind* · NEW (Dakota, Mitzi, Torvald)

`mq_flathead_2.offer` · REVISED (first bubble KEPT from `wc_dakota_a`; second NEW)
**Dakota:** Ride the big open water with me. Let the wind do the work. ⟨kept⟩
**Dakota:** Huck's trout? Wind's been pushing everything around this summer. Come see.
`obj:` Follow Dakota's canoe across Big open water.  

`mq_flathead_2.t1.wait` · NEW
**Dakota:** Take your time, partner. Wind'll wait. Mostly.

`mq_flathead_2.t1.done` · NEW (first bubble KEPT from `wc_dakota_a` done)
**Dakota:** Yeehaw. Quietly. ⟨kept⟩
**Dakota:** Mitzi studies this stuff. Wind and cold and such. Look for the cat in three sweaters.

`mq_flathead_2.t2.brief` · NEW (Mitzi, on hail)
**Mitzi:** Wind and sun stir the warm top water. The cold sits underneath, higher or lower, depending.
**Mitzi:** Here, borrow my scanner. Your Bot can listen for where the cold starts. Keep it as long as you like. I have three.
`obj:` Ask Mitzi about wind and cold water.  
`obj:` Use the Thermocline Scanner on Flathead.  

`mq_flathead_2.t3.done` · KEPT (`05 §5.1` scanner bark; then Mitzi, from `wc_mitzi_a` done)
**Bot:** [F] Cold water begins near {depth_ft} ft. · [U] I cannot find a cold layer here. It may be deeper.
**Mitzi:** There's the floor you can't see. Perfect.

`mq_flathead_2.t4.brief` · REVISED (Torvald; greeting KEPT; offer REVISED from `wc_torvald_a`, was "…Your little sub can find it.")
**Torvald:** Evening. I'm retired. Don't tell anyone you saw me out here. ⟨kept⟩
**Torvald:** Old Silverhead lives where the cold is. Set a line down in it in the trench. Your little deckhand can find it.
`obj:` After 20:00, set a line inside the cold layer in Glacial trench and check it.  

`mq_flathead_2.t4.done` · NEW (first bubble KEPT from `wc_torvald_a` done)
**Torvald:** Good. The cold remembers. Here's how to make Huckleberry's mash; Silverhead likes it. ⟨kept⟩
**Torvald:** Shallowest in the morning, deepest after supper. Fish follow it. Always have. Huck just fishes after his nap.

`mq_flathead_2.progress` · NEW
**Dakota:** Easy does it. Wind's in no hurry, and neither am I.

`mq_flathead_2.ready` · NEW
**Dakota:** Howdy. Find what you were after?

`mq_flathead_2.done` · NEW
**Dakota:** So the wind stirs the top, the cold sits under, and it rides up and down all day. Huck's been fishing the wrong hour.
**Dakota:** Tell him gentle. He's proud of that note. Tied it down twice, same as me.

`dakota.befriend` · REVISED (from `wc_dakota_b` done, was "Now that's a trail. Wear this pennant on your boat.")
**Dakota:** Now that's a crossing. Wear this pennant on your boat.

`torvald.return` · NEW (`mq_flathead_2` return, Torvald)
**Torvald:** Out again. The cold's where it should be. So am I.

---

## 3. `mq_flathead_3` — *Snow Light* · NEW (Freya, Bramble, Ingrid)

`mq_flathead_3.offer` · REVISED (first bubble KEPT from `wc_freya_a`; second NEW)
**Freya:** Wait with me in the snowmelt inlet next time the snow mist comes. Mist makes the best light. ⟨kept⟩
**Freya:** I've photographed trout rising there every summer. This summer, not one. I'd like to know why.
`obj:` Wait anchored in Snowmelt inlet for 30 game minutes during snow mist.  

`mq_flathead_3.t1.done` · NEW (first bubble KEPT from `wc_freya_a` done)
**Freya:** Look at that. I forgot my lens cap, and it's still the best photo I've taken. ⟨kept⟩
**Freya:** Oh no. I didn't forget it. I dropped it. It's in the inlet.
`obj:` Help Bot find Freya's lens cap in Snowmelt inlet.  

`mq_flathead_3.t2.done` · NEW
**Bot:** Lens cap recovered. It was under a stone. It is very cold.

`mq_flathead_3.t3.brief` · KEPT (Bramble's greeting, then `wc_bramble_a` offer)
**Bramble:** *(shivering)* This sleeping sack is rated for very cold. I am testing whether I am.
**Bramble:** Nap on the gravel flats and tell me if you were cozy. Science!
`obj:` Test Bramble's sleeping sack: take a catnap on Gravel flats.  

`mq_flathead_3.t3.done` · NEW (first bubble KEPT from `wc_bramble_a` done)
**Bramble:** Cozy? I knew it. It's me that's the problem. ⟨kept⟩
**Bot:** I dreamed the cold water was a blanket and the trout were under it. It was a very orderly dream.

`mq_flathead_3.t4.brief` · REVISED (Ingrid; greeting KEPT; offer REVISED from `wc_ingrid_a`, was "Bring eight Flathead fish into your book. I carve from what you've seen, not from stories.")
**Ingrid:** I carve fish. Show me fish. ⟨kept⟩
**Ingrid:** Bring me a live trout. I carve from what I see, not from stories.
`obj:` Bring Ingrid a live trout from Flathead to carve from life.  

`mq_flathead_3.t4.done` · NEW (Ingrid)
**Ingrid:** Good shape. Very good shape. *(she turns it to the light)* Look at that jaw. This one goes down when the top gets warm.
**Ingrid:** Tell the Captain his trout didn't leave. They went down. Let it go now, please. I have what I need.

`ingrid.befriend` · REVISED (from `wc_ingrid_b` done, was "Ah. It's all chin. Lovely. Here's a trout I made you.")
**Ingrid:** Here. A trout I made you. From life. That is a big talk for me.

`mq_flathead_3.progress` · NEW
**Freya:** Hold still! …No, not you. The light. Carry on.

`mq_flathead_3.ready` · NEW
**Freya:** Hi! Did you find out about my trout?

`mq_flathead_3.done` · NEW
**Freya:** Bramble's coldest by the inlet, Ingrid says the trout go down, and my lens cap was freezing. The cold's moving!
**Freya:** I want a photo of the Captain's face when you tell him. Here, for your trouble. And my cap. Thank you for my cap.

`mq_flathead_3.return` · NEW
**Freya:** The light's nearly right. I'll wait. I'm good at waiting and bad at caps.

---

## 4. `mq_flathead_4` — *Uncle's Stories* · NEW (Bjorn, Willa Larch, Elk-Ears Eli)

`mq_flathead_4.offer` · REVISED (first bubble KEPT from `wc_bjorn_a`; second NEW)
**Bjorn:** Listen to the whole Whopper story. All three parts, on three days. I'll know if you skip. ⟨kept⟩
**Bjorn:** Uncle's stories always have the answer in them somewhere. He just tells it in the wrong order.
`obj:` Hear Captain Huckleberry's Whopper story on 3 different days.  

*The three parts of the Whopper story are KEPT exactly (`05 §4.3`).*

`mq_flathead_4.t1.done` · NEW (first bubble KEPT from `wc_bjorn_a` done)
**Bjorn:** You heard it all. The boot part's true, you know. I was there. ⟨kept⟩
**Bjorn:** Willa wove his oldest notes into a basket lid, years ago. For safekeeping. Ask Willa about the basket?
`obj:` Ask Willa Larch for the old basket with a note woven in its lid.  

`mq_flathead_4.t2.done` · NEW (Willa Larch, on hail; greeting KEPT first)
**Willa Larch:** Hello-hello! The larches are going gold, it's my favorite week, have you got a minute, I've got many. ⟨kept⟩
**Willa Larch:** The old basket? Here, careful, the lid's the important part, it says "Forty feet in summer. Deeper when Old Bull goes deeper."
**Willa Larch:** That's the Captain's writing, it's terrible, and Old Bull's a bull trout, Eli knows them, go, go!

`willa_larch.befriend` · REVISED (from `wc_willa_larch_b` done, was "There! A needle basket, I made it while you ate, I'm slow but I'm chatty.")
**Willa Larch:** There! A needle basket. I made it while you were out, I'm slow but I'm chatty.

`mq_flathead_4.t3.brief` · KEPT (Eli's greeting, then `wc_elk_ears_eli_a` offer)
**Elk-Ears Eli:** Evening, angler. Counting owls. Seven. Eight. Hello.
**Elk-Ears Eli:** If you catch a bull trout, you'll see it go right back. That's the rule here, and it's a good one. Catch one, and watch it swim off.
`obj:` Catch a bull trout and watch it go back. Bot notes how deep it was.  

`mq_flathead_4.t3.done` · NEW (Bot) + KEPT (Eli, from `wc_elk_ears_eli_a` done)
**Bot:** [F] That bull trout was at {depth_ft} ft. (`fallback: report`)
**Elk-Ears Eli:** There it goes. Letting it go is how we keep it. ⟨kept⟩

`mq_flathead_4.t4.brief` · KEPT (from `wc_elk_ears_eli_b` offer)
**Elk-Ears Eli:** Sit with me on the gravel reefs a while. I lose count when I'm alone.
`obj:` Count owls with Elk-Ears Eli: stay anchored on Gravel reefs 30 game minutes after 20:00.  

`mq_flathead_4.t4.done` · KEPT (from `wc_elk_ears_eli_b` done; it is also Eli's befriend line)
**Elk-Ears Eli:** Fourteen owls. Best count all year. Take a feather. I found it, I didn't take it.

`mq_flathead_4.progress` · NEW
**Bjorn:** Uncle's telling the boot part again. You've got time.

`mq_flathead_4.ready` · NEW
**Bjorn:** Well? Was he right?

`mq_flathead_4.done` · NEW
**Bjorn:** "Deeper when Old Bull goes deeper." He wrote it down thirty years ago and forgot.
**Bjorn:** So he was right. And wrong. He's going to love that. Don't tell him I said so.

`mq_flathead_4.return` · NEW
**Bjorn:** Uncle's telling the basket story now. It's already longer than the basket.

---

## 5. `mq_flathead_5` — *Two Readings* · REVISED (chapter 3; `story_c3_*` lines kept)

`mq_flathead_5.offer` · NEW (second bubble KEPT from `story_c3_s1`)
**Captain Huckleberry:** Ho-ho! Everyone's been in here telling me things! The cold moves, trout go down, Old Bull goes deeper. In MY handwriting!
**Bot:** I can listen to the water's temperature with this borrowed scanner. Two readings would tell us more than one. ⟨kept⟩
**Captain Huckleberry:** Two readings, then! Mitzi left a spare scanner here in case you need one.
`obj:` Have Bot report in Glacial trench in the morning (06:00–10:00).  

`story_c3_s2` reports · KEPT
**Bot:** [F] Cold water begins near {depth_ft} ft this morning. · [U] I could not find the cold layer here. Try the deeper middle.
`obj:` Have Bot report in Glacial trench again in the afternoon (14:00–18:00).  

`story_c3_s2` afternoon · KEPT
**Bot:** [F] Now the cold water starts near {depth_ft} ft. It moved. · [U] The reading is unclear. The trench is deeper toward the center.

`story_c3_s2` completion · KEPT
**Bot:** The fish are not at forty feet. They are wherever the cold is. The cold moves.
`obj:` Catch any cold-water fish from a line set inside the cold layer.  

`mq_flathead_5.t4.brief` · NEW (Captain Huckleberry, on hail)
**Captain Huckleberry:** A cold-water fish! Into the smoker with a trout, and I'll show you Glacial Smoked Trout. Then we write the note.
`obj:` Cook Glacial Smoked Trout at the outpost stove.  

`mq_flathead_5.t4.done` · NEW
**Captain Huckleberry:** Smells like thirty winters. Ho-ho! Now. Sit. The note.

`story_c3_end` · KEPT *(turn in to Captain Huckleberry)*
**Captain Huckleberry:** You — it — the *cold moves*?! Ho-ho-HO! Thirty years! I was right *and* wrong! That's the best kind of story!
**Captain Huckleberry:** Here, write it beside mine. Don't cross mine out. Let folks see how we learned it.
*(a gust; Bot's collar slips loose and flaps)*
**Bot:** My collar. The wind is very strong here. It is holding on by one loop.
**Captain Huckleberry:** Keep the scanner, it's yours. Sora at the Caldera's been asking about cold water too. She's quiet, but she'll like you.
`reward:` Clockwork Copper Sub shell · Thermocline Scanner · Crater travel · Book page *Flathead Alpine*.

`mq_flathead_5.return` · KEPT (Huckleberry's `after_ch3` greeting, `05 §4.3`)
**Captain Huckleberry:** Used your note this morning. You saved me a very long story!

---

## 6. Flathead side quests

### `sq_glacial_phantom` — *One Picture* · REVISED (was `wc_freya_b`)

`sq_glacial_phantom.offer` · KEPT (Freya's Phantom clue, `05 §6.3`; then `wc_freya_b` offer)
**Freya:** Find the Phantom. I want one picture. Just one.
`obj:` At dawn (05:00–09:00), find the cold band in Snowmelt inlet with the Thermocline Scanner.  
`obj:` Cook Phantom Roe (trout roe + live minnows + huckleberries).  
`obj:` Record the Glacial Phantom: Snowmelt inlet, 05:00–09:00, snow mist, Phantom Roe, a line in the cold band. It is always released.  

`sq_glacial_phantom.progress` · NEW
**Freya:** Dawn, snow mist, and the cold just right. It's a lot to ask of a morning. Mornings manage.

`sq_glacial_phantom.done` · KEPT (from `wc_freya_b` done)
**Freya:** Got it. And look, I got you in the frame too. Keep this one.

### `sq_old_silverhead` — *Before I Really Retire* · REVISED (was `wc_torvald_b`)

`sq_old_silverhead.offer` · KEPT (from `wc_torvald_b`)
**Torvald:** Show me Silverhead before I really retire.
`obj:` Cook Huckleberry Minnow Mash (live minnows + dough balls + huckleberries).  
`obj:` Record Old Silverhead: Glacial trench, 03:00–07:00, clear sky, Huckleberry Minnow Mash, a line in the cold band.  

`sq_old_silverhead.done` · KEPT (from `wc_torvald_b` done)
**Torvald:** Still there. Still silver. Take my old depth weight; I'll fish shallower now.

### `sq_whopper` — *Prove Him Right* · REVISED (was `wc_bjorn_b`)

`sq_whopper.offer` · KEPT (from `wc_bjorn_b`)
**Bjorn:** Catch the Whopper. Prove him right. Please.
`obj:` Record Huckleberry's Whopper: Gravel reefs, 22:00–02:00, snow mist, trout roe.  

`sq_whopper.t2.brief` · NEW (Bjorn, on hail after the catch)
**Bjorn:** You got it?! Outpost. Now. I want to see his face.
`obj:` Tell Captain Huckleberry, with Bjorn there to hear it.  

`sq_whopper.t2.done` · NEW (Captain Huckleberry)
**Captain Huckleberry:** HO-HO-HO! The Whopper! Did it wink? It winked, didn't it!

`sq_whopper.done` · KEPT (from `wc_bjorn_b` done)
**Bjorn:** IT'S REAL! *(composes himself)* I mean. Obviously. Take the tin cup; he drinks from it when he tells it.

### `sq_mitzi` — *Two Lakes, One Layer* · REVISED (was `wc_mitzi_b`)

`sq_mitzi.offer` · KEPT (from `wc_mitzi_b`)
**Mitzi:** Sora says the caldera has a cold layer too. Same physics, different lake. Measure it?
`obj:` Use the Thermocline Scanner on Crater Caldera.  

`sq_mitzi.t2.brief` · NEW (Sora, on hail)
**Sora:** The caldera's cold layer? It moves, yes. Higher in the morning, lower at night. I've charted it eleven times.
`obj:` Ask Sora whether the caldera's cold layer moves too.  

`sq_mitzi.done` · KEPT (from `wc_mitzi_b` done)
**Mitzi:** Two lakes, one law. Here's my rock hammer; I have a spare in sweater two.

### `sq_bramble` — *Cocoa Science* · REVISED (was `wc_bramble_b`)

`sq_bramble.offer` · REVISED (was: "Cook something warm and tell me about it. That's also science.")
**Bramble:** I've heard of a cocoa on the caldera that's best on foggy mornings. Bring me a cup? For science. Warm science.
`obj:` Fetch a thermos of fog cocoa from Ashby on Crater Caldera.  

`sq_bramble.t1.brief` · NEW (Ashby, on hail)
**Ashby:** Cocoa for a cold friend? Say no more. This thermos keeps it hot for a week. I've tested it on fog.

`sq_bramble.done` · REVISED (from `wc_bramble_b` done, was "Data recorded: soup works. Take a mitten. I have nine.")
**Bramble:** Data recorded: cocoa works. Take a mitten. I have nine.
