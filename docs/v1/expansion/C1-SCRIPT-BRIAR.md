# C1. Script — Little Briar (prologue arc, chapter 1, Briar side quests)

*Approved expansion script. Format and markers: see `C0-SCRIPT-FRAME.md` §0. Greetings and
friend greets for every Briar cat are unchanged (`05 §6.1`) unless a node here says
otherwise. V3 quests q01, q03–q07 keep their shipped dialogue (`narrative_v1.json`).*

---

## 1. `mq_prologue` — *The Old Fish Book* · REVISED (tasks split; every line kept)

`pro_01` · KEPT
**Grandmother Whiskers:** There you are, dear. Mind the third plank; it likes to squeak. And this must be your deckhand.
**Bot:** Deckhand Unit 04. The plate says {BotName}. Hello.
**Grandmother Whiskers:** {BotName}. What a fine, shiny name.

`pro_02` · KEPT
**Grandmother Whiskers:** This was my old boat. She's slow, but she's honest. Let's get you a line in the water before the tea goes cold.
`obj:` Set a trotline (F) anywhere near the landing.  

`pro_03` · KEPT
**Grandmother Whiskers:** Good. Now we wait, which is most of fishing. Bot, would you show {Skipper} how you scout?
**Bot:** Scouting means I go and look. Then I tell you what I saw. I like it very much.
`obj:` Send Bot to scout (B).  

`mq_prologue.t3.brief` · NEW *(after Bot's first scout report)*
**Bot:** That is all I can see from here. The rest is up to the line.
`obj:` Check your line and bring up your first fish.  

`mq_prologue.t3.done` · NEW *(the first fish comes up)*
**Bot:** A fish. Our first one. I would like Grandmother to see it.
`obj:` Show your first fish to Grandmother Whiskers at the landing.  

`pro_04` · KEPT text · REVISED trigger: plays when the Skipper shows the first fish (was: after the first catch)
**Grandmother Whiskers:** Oh, look at that. Your first one. Every fish here has a story, you know. Come inside a moment.

`pro_05` · KEPT, **Aven's edit (#157), word for word, do not change**
**Grandmother Whiskers:** This is the landing's old fish book, the Fishypedia. My grandmother started it, and anyone who tied up here wrote in it.
**Grandmother Whiskers:** It's mostly stories, and not every one happened quite the way it's told. The last pages are empty.
**Grandmother Whiskers:** Would you carry it for a while? Bring back one useful new note from each water. Not the biggest fish. A useful note.
*Choices:* **"I'd love to."** → `pro_06` · **"What kind of note?"** → `pro_05b`

`pro_05b` · KEPT, **Aven's edit (her reading copy), word for word, do not change** (`05-SCRIPT.md` and `quests.json` updated to match; was "when the weed moves")
**Grandmother Whiskers:** The kind that helps the next cat. Where the fish really are, when the weeds move, which way the mist goes. You'll know it when you find it.

`pro_06` · KEPT lines · REVISED `obj:` (was: "Story — *The Book of Five Waters*. Talk to Pip & Pebble on Little Briar.")
**Bot:** There is a pencil in the spine. It is very short.
**Grandmother Whiskers:** Then write small, dear. Pip and Pebble were asking for you out on the flats. They have a map with a hole in it.
`obj:` Find Pip & Pebble on North flats.  

*The prologue completes when the Skipper reaches Pip & Pebble; their greeting below is
the turn-in, and `mq_briar_1.offer` follows straight on.*

---

## 2. `mq_briar_1` — *A Map With a Hole* · NEW (opens with lines kept from `story_c1_s1`)

`mq_briar_1.offer` · REVISED (first two bubbles KEPT from `story_c1_s1`; third NEW)
**Pip:** Skipper! Life jacket? You're wearing one. Good. Look at our map. There's a way through the reeds, we *know* there is, but it isn't on here. ⟨kept⟩
**Pebble:** Frogs live in the reeds. Big ones. *(quietly)* I don't go in there. ⟨kept⟩
**Pip:** First we draw the edges. And Pebble needs her crayons. She dropped them when a frog looked at her.

`mq_briar_1.accept` · NEW
**Pebble:** It was a very big frog.

`mq_briar_1.decline` · §6.0

`obj:` Help Bot fish Pebble's crayon tin out of North flats.  

`mq_briar_1.t1.done` · NEW
**Bot:** Crayon tin recovered. It is full of water and crayons. Mostly crayons.

`mq_briar_1.t2.brief` · NEW
**Pip:** Now the reed edge. Set a line along the flats, and the floats show up on the chart like dots. It's a trick. I invented it yesterday.
`obj:` Set a trotline on North flats so its floats mark the reed edge on Pip's map.  

`mq_briar_1.t2.done` · NEW
**Bot:** [F] The floats make a dotted line. The reeds start just past the last one. · [U] The floats make a dotted line. The reeds are farther off than they look.
*cond:* the line's far end is within 60 m of the reed zone.

`mq_briar_1.t3.brief` · NEW
**Pip:** Can {BotName} draw the reeds? I draw them as a green scribble. Pebble says that isn't fair to the reeds.
`obj:` Sketch the reed wall from North flats for the map.  

`mq_briar_1.t3.done` · NEW
**Bot:** Drawn. Reeds, more reeds, and one place where they look thinner.

`mq_briar_1.t4.brief` · NEW
**Pip:** Grown-ups know things. Ask around? Somebody must remember the old way through.
`obj:` Ask 3 Little Briar neighbors what they know about the reeds.  

`mq_briar_1.t4.ask.elder_moss` · NEW
**Elder Moss:** The reeds? Sit still long enough and you can hear water walking through them. Come and be still with me sometime.

`mq_briar_1.t4.ask.willow` · NEW
**Willow:** A heron stands in the same gap in the reeds every morning. I've painted him there forty times and never asked him why.

`mq_briar_1.t4.ask.silas` · NEW
**Silas:** *(yawning)* Old snags all along there. Herons perch on 'em, heading north at dawn. Wonder where they go. North's just more lake.

`mq_briar_1.t4.ask.old_gus` · NEW
**Old Gus:** Ferried right through those reeds, years back. Never got lost. Ask the herons. I mean, ask me. Same thing.

`mq_briar_1.t4.ask.marigold` · NEW
**Marigold:** I swim along the reeds every day! There's a cold spot where the water comes through. My toes know exactly where.

`mq_briar_1.t4.ask.biscuit` · NEW
**Biscuit:** I keep well away from reeds. Fluff everywhere. Funny, though: crumbs I drop on the flats always drift that way.

`mq_briar_1.progress` · NEW
**Pebble:** Are there frogs where you're going? Don't tell me. Tell Pip.

`mq_briar_1.ready` · NEW
**Pip:** Did you find out? Tell us everything. Pebble, crayons ready!

`mq_briar_1.done` · NEW
**Pebble:** My crayons! *(she counts them)* All here. Even the frog green.
**Pip:** Herons, cold water, crumbs that drift. Three clues! And Master Cinder says he went through once, at night. He won't say more by day.
**Pip:** Every time you find something, we draw the hole smaller. Go on!

`mq_briar_1.return` · NEW
**Pip:** The hole on our map is getting smaller. Pebble drew a frog in it. A friendly frog.

---

## 3. `mq_briar_2` — *The Heron Road* · NEW (Old Gus, Silas, Willow)

`mq_briar_2.offer` · NEW (replaces `wc_old_gus_a` offer; its done line is KEPT below)
**Old Gus:** The reeds, eh? The herons keep the old ferry road over them. They tell the hour by the rocks, too.
**Old Gus:** Have your Bot look at the south rocks and tell me what he sees. Then we'll talk about dawn.
`obj:` Have Bot scout South rocks.  

`mq_briar_2.t1.done` · NEW (Bot) + KEPT (Gus, from `wc_old_gus_a` done)
**Bot:** [F] A heron is standing on the shady side of the rocks. He is not doing anything. On purpose, I think. · [U] No herons here right now. The rocks have a shady side and a sunny side.
*cond:* a heron is within 150 m (ambient).
**Old Gus:** Herons stand there when the shade's just so. That's three o'clock. Told you. ⟨kept⟩

`mq_briar_2.t2.brief` · NEW
**Old Gus:** Dawn's when they go. Sit by the rocks early, quiet as you like, and watch which way.
`obj:` Watch the herons at dawn: stay anchored at South rocks for 20 game minutes (05:00–07:00).  

`mq_briar_2.t2.done` · NEW *(scripted beat: two herons fly north over the reeds while the task is in its window)*
**Bot:** [F] The herons left together. North, low over the reeds. (`fallback: silent`)
*cond:* the `heron_flight_north` beat played.

`mq_briar_2.t3.brief` · NEW (Silas, on hail)
**Silas:** *(yawning)* Birdhouses? Built three. Getting them out there is the hard part. Mostly the staying-awake part.
**Silas:** Wrens like a snag near moving water. Or I like thinking so. One on each snag along the heron road?
`obj:` Pick up Silas's 3 birdhouses at Creek inlet.  
`obj:` Put a birdhouse on each of the 3 marked snags along the heron road.  

`mq_briar_2.t4.done` · NEW
**Bot:** Three birdhouses up. They are level. I checked twice.

`mq_briar_2.t5.brief` · NEW (Willow, on hail)
**Willow:** You're watching the herons too? I paint the same one every day. Could {BotName} draw one flying? Mine only ever stands.
`obj:` Sketch a heron for Willow.  

`mq_briar_2.t5.done` · NEW
**Bot:** Heron, flying. Neck folded, legs trailing. I gave him a nice sky.

`mq_briar_2.t5.after` · NEW (Willow, next hail)
**Willow:** Oh. He's going somewhere. Mine never goes anywhere. I might let him, tomorrow.

`mq_briar_2.progress` · NEW
**Old Gus:** Herons won't hurry for you. Neither will I.

`mq_briar_2.ready` · NEW
**Old Gus:** Well? Which way'd they go?

`mq_briar_2.done` · NEW
**Old Gus:** North over the reeds, low. That's the old ferry road. The herons kept it when we stopped using it.
**Old Gus:** Never lost it myself, mind. Just misplaced it. For thirty years.
**Old Gus:** Go and tell those kittens. They'll want it in crayon.

`mq_briar_2.return` · NEW
**Old Gus:** Herons went over at dawn again. Right on the road.

---

## 4. `mq_briar_3` — *The Still Listener* · NEW (Elder Moss, Marigold, Biscuit)

`mq_briar_3.offer` · NEW (second bubble KEPT from `wc_elder_moss_b`)
**Elder Moss:** The reeds aren't a wall, Skipper. They breathe. Be still enough and you can hear water walking through them.
**Elder Moss:** Start with sleep. A nap in the cypress shade. I'll keep watch. Badly, probably. ⟨kept⟩
`obj:` Take a catnap in Cypress shore while Elder Moss keeps watch.  

`mq_briar_3.t1.done` · KEPT (Moss, from `wc_elder_moss_b` done) + NEW (Bot)
**Elder Moss:** You slept, and the roots grew a little. Neither of you tried.
**Bot:** I dreamed the reeds were breathing. Marigold was swimming through them. I do not know if robots dream. I wrote it down anyway. ⟨new⟩

`mq_briar_3.t2.brief` · NEW (Marigold, on hail)
**Marigold:** The reeds? I swim along them every day. Come along, I'll show you the cold spot. Try to keep up!
`obj:` Follow Marigold as she swims the reed edge.  

`mq_briar_3.t2.wait` · NEW *(C2: when the Skipper falls behind)*
**Marigold:** I'll float here! Floating is half of swimming.

`mq_briar_3.t2.done` · NEW
**Marigold:** Here! Cold water, coming through from the other side. My toes always know.
**Bot:** I cannot feel the water. I am taking Marigold's toes at their word.

`mq_briar_3.t3.brief` · NEW (Biscuit, on hail)
**Biscuit:** You want my crumbs? Oh, Skipper. Take the whole sack. Take two. Please.
`obj:` Collect Biscuit's sack of crumbs from her barge on North flats.  
`obj:` Scatter the crumbs at the cool spot Marigold found, then stay anchored there 20 game minutes and watch.  

`mq_briar_3.t4.done` · NEW *(scripted beat: the crumbs drift slowly into the reeds)*
**Bot:** [F] The crumbs are drifting into the reeds. Slowly. The water is going somewhere. (`fallback: silent`)
*cond:* the `crumb_drift` beat played (off when effects are off).

`mq_briar_3.progress` · NEW
**Elder Moss:** No hurry. The reeds have been breathing for a long time.

`mq_briar_3.ready` · NEW
**Elder Moss:** You've been very still. I could tell from here.

`mq_briar_3.done` · NEW
**Elder Moss:** The water walks through the reeds, and the crumbs go with it. So there's a way. There always was.
**Elder Moss:** Forty summers I sat here and never thought to drop a crumb. *(his tail swats a dragonfly)* Excuse me.
**Elder Moss:** Tell Pip. Quietly at first. Then loudly, if you like.

`mq_briar_3.return` · NEW
**Elder Moss:** The crumbs went through again this morning. Mine, this time.

---

## 5. `mq_briar_4` — *Lantern Light* · NEW (Master Cinder, Grandmother Whiskers; night)

`mq_briar_4.greet` · NEW (Master Cinder, first meeting; he had no first greeting in `05`)
**Master Cinder:** Good evening. The cape is for drama. The lantern is for… also drama.

`mq_briar_4.offer` · NEW
**Master Cinder:** You're asking about the reeds. I went through them once, when I was very small, and it was very dark.
**Master Cinder:** There were lights. I followed them. That's all I remember, and nobody believes the rest.
**Master Cinder:** I'll tell you more if you see me home past the landing. The water under it is very… dark.
`obj:` After 20:00, lead Master Cinder's skiff from Deep hole to the landing edge.  

`mq_briar_4.t1.wait` · NEW *(C2: when the Skipper is too far ahead)*
**Master Cinder:** Slower, please. Not because I'm scared. For the drama.

`mq_briar_4.t1.done` · NEW
**Master Cinder:** There. That was the darkest bit. I'm fine. Ask Grandmother about that night. She remembers it better than I do.

`mq_briar_4.t2.brief` · NEW (Grandmother Whiskers, on hail)
**Grandmother Whiskers:** Little Cinder? He came home soaked, going on about lights in the reeds. We thought he'd dreamed it.
**Grandmother Whiskers:** It was summer, I remember. The fireflies were out. Funny, the things you keep.
`obj:` Ask Grandmother Whiskers what Master Cinder saw as a kitten.  
`obj:` Watch the fireflies over the reed edge: stay anchored on North flats for 20 game minutes (20:00–02:00).  

`mq_briar_4.t3.done` · NEW *(scripted beat: the fireflies gather in a lane over the open water through the reeds)*
**Bot:** [F] The fireflies are thickest in one line over the reeds, where the water is open. (`fallback: silent`)
*cond:* the `firefly_lane` beat played.
**Bot:** [F] It is Firefly Night. There are a great many of them. (`fallback: silent`)
*cond:* it is Friday on Little Briar (Lake Day).
`obj:` Sketch the firefly lane.  

`mq_briar_4.t4.done` · NEW
**Bot:** Drawn. A path of little lights, right through the reeds. I borrowed Pebble's yellow.

`mq_briar_4.progress` · NEW
**Master Cinder:** The fireflies come out after dark. So do I. That's the only thing we have in common.

`mq_briar_4.ready` · NEW
**Master Cinder:** You saw them? Tell me slowly. For the drama.

`mq_briar_4.done` · NEW
**Master Cinder:** A lane of fireflies over open water. That's what I followed. I didn't dream it.
**Master Cinder:** *(quietly)* Thank you for not laughing.
**Master Cinder:** There was something gold under the landing that night, too. But that's another story.

`mq_briar_4.return` · NEW
**Master Cinder:** Fireflies again tonight. I checked the lane. Still there.

---

## 6. `mq_briar_5` — *The Reed Passage* · REVISED (chapter 1; `story_c1_*` lines kept)

`mq_briar_5.offer` · REVISED (first bubble NEW; second KEPT from `story_c1_s1`; third NEW)
**Pip:** Herons fly over it, water goes through it, fireflies light it up. The way through is real. Now we prove it!
**Pip:** Could you and {BotName} find where the reeds open up? Three spots should do it. ⟨kept⟩
**Pebble:** I'll hold the crayons. Someone has to.
`obj:` Send Bot to scout 3 marked points along the reed edge (any order).  

`story_c1_s2` progress · KEPT *(after each point)*
**Bot:** [F] Water opens to {depth_ft} ft here. Soft ground, reeds thinning to the north. · [U] Reeds are thick here. I do not see a way through yet.

`story_c1_s2` completion · KEPT *(third point)*
**Bot:** The three openings line up. There is a passage. I would like to tell Pip.

`story_c1_s3` · KEPT lines · REVISED `obj:` (split into two tasks)
**Pip:** It goes all the way?! Pebble, write it down, write it down!
**Pebble:** You write it, I'm holding the crayons.
**Pip:** Last thing. Grandmother says a passage isn't real until somebody fishes it. Here, take our old reed anchor. It holds in the soft stuff.
`obj:` Set the Reed Anchor in the Reed Passage.  

`mq_briar_5.t2.done` · KEPT (`05 §5.2` Reed Anchor bark)
**Bot:** Anchor's holding in the reeds. Ribbit. I said that on purpose.
`obj:` Catch any fish in the Reed Passage.  

`mq_briar_5.t3.done` · NEW
**Bot:** A fish from the Reed Passage. By Pip's rule, that makes it a real place.
`obj:` Row the whole Reed Passage, end to end.  

`mq_briar_5.t4.done` · NEW
**Bot:** We are through. The lake keeps going on the other side. Of course it does.

`mq_briar_5.ready` · NEW (Pip, if hailed before Grandmother)
**Pip:** Go tell Grandmother first! She'll want to hear it from you. We'll draw while you're gone.

`story_c1_end` · KEPT *(turn in to Grandmother Whiskers)*
**Grandmother Whiskers:** The Reed Passage. My grandmother used to row through there, you know. Then the reeds closed and everyone forgot.
**Grandmother Whiskers:** That's a useful note. Write it in, dear. And {BotName}, come here a moment. Hold still.
*(she ties a small wool collar around Bot's neck)*
**Bot:** It is warm. I do not need to be warm. I like it.
**Grandmother Whiskers:** Pip left you something too. A frog-shaped shell, of all things. Pebble insisted.
`reward:` Frog Bot shell · Reed Passage chart layer · Book page *Little Briar*.
`obj:` Story — Doc Barnaby at Cedar Creek has lost something. *(KEPT)*

`mq_briar_5.return` · NEW (Pip & Pebble; their friend greet stays as in `05 §6.1`)
**Pebble:** I went in the reeds. Just a little way. With the frog-Bot. It was fine.

---

## 7. Briar side quests

### `sq_old_lantern` — *Old Lantern* · REVISED (was `wc_master_cinder_b`)

`sq_old_lantern.offer` · KEPT (from `wc_master_cinder_b`)
**Master Cinder:** When I was small, I saw a fish under the landing glowing like a lamp. Old Lantern. Nobody believes me but Grandmother. Find him?
`obj:` Ask Grandmother Whiskers about the gold fish under the landing.  

`sq_old_lantern.t1.done` · KEPT *(Grandmother's Old Lantern clue, `05 §4.1`, shown as the clue card; the recipe card is the task reward)*
`obj:` Cook Lantern Liver (chicken liver + dough balls + Briar herbs).  
`obj:` Record Old Lantern: 20:00–24:00, a line 50–150 m from the slip, Lantern Liver, Spotlight owned.  

`sq_old_lantern.progress` · NEW
**Master Cinder:** He comes up late. I'll be out anyway. I'm always out anyway.

`sq_old_lantern.done` · KEPT (from `wc_master_cinder_b` done)
**Master Cinder:** Gold. Just as gold as I remembered. Thank you for not laughing.

### `sq_lily_queen` — *The Lily Queen* · REVISED (was `wc_willow_b`)

`sq_lily_queen.offer` · KEPT (from `wc_willow_b`)
**Willow:** Wait with me in the lily cove in the mist? I want to paint the moment before she rises.
`obj:` Wait with Willow in Lily cove for 30 game minutes while it's misty.  

`sq_lily_queen.t1.done` · KEPT (from `wc_willow_b` done) + KEPT clue (`05 §6.1`, Willow's Lily Queen clue; the recipe card is the task reward)
**Willow:** No queen today, and I painted the mist anyway. It's the best one I've done.
`obj:` Cook Queen's Breakfast (live minnows + crawfish + Briar herbs).  
`obj:` Record the Lily Queen: Lily cove or Reed Passage, 05:00–08:00, mist or drizzle, Queen's Breakfast.  

`sq_lily_queen.done` · NEW
**Willow:** You saw her. *(putting the brush down)* I don't need to paint that one. I'll just remember it.

### `sq_biscuit` — *Taste Test* · REVISED (was `wc_biscuit_a` + `wc_biscuit_b`)

`sq_biscuit.offer` · KEPT (from `wc_biscuit_a`)
**Biscuit:** New recipe. Will fish eat it? Take a dozen, put it on a line, tell me honestly.
`obj:` Catch any fish on Biscuit's dough balls (a dozen are provided).  

`sq_biscuit.t1.done` · KEPT (from `wc_biscuit_a` done)
**Biscuit:** They ATE it?! I'm putting it in the shop.

`sq_biscuit.t2.brief` · REVISED (from `wc_biscuit_b` offer; was: "Sunday cookout, I'm bringing bread. Come eat some so I'm not the only one.")
**Biscuit:** Sunday cookout, I'm bringing bread. Bring something too, so I'm not the only one with a basket.
`obj:` Bring a cooked dish to the Sunday cookout at Briar Landing (17:00–20:00).  

`sq_biscuit.done` · KEPT (from `wc_biscuit_b` done)
**Biscuit:** You came! Here, a loaf-shaped buoy. It floats better than my real bread.

### `sq_marigold` — *Rainy-Day Ears* · REVISED (was `wc_marigold_b`)

`sq_marigold.offer` · KEPT (from `wc_marigold_b`)
**Marigold:** Confession: I hate rain on my ears. Could I shelter under your boat next time it rains?
`obj:` Stay anchored anywhere on Little Briar 30 game minutes while it rains, so Marigold can shelter.  

`sq_marigold.t1.done` · NEW
**Marigold:** Dry-ish ears! Nearly. Would you ask Grandmother for a towel? She has the fluffy ones.
`obj:` Fetch a dry towel from Grandmother Whiskers for Marigold.  

`sq_marigold.t2.brief` · NEW (Grandmother Whiskers, on hail)
**Grandmother Whiskers:** For Marigold? Of course. She swims in the lake every day and then runs from a drizzle. Take the blue one.

`sq_marigold.done` · KEPT (from `wc_marigold_b` done)
**Marigold:** Dry ears! You're a hero. Have my old swim cap. It's lucky.

### `sq_old_gus` — *A Loon for Gus* · REVISED (was `wc_old_gus_b`)

`sq_old_gus.offer` · KEPT (from `wc_old_gus_b`)
**Old Gus:** I heard there are loons up north. Haven't heard a loon since I was young. If you ever go, listen for me?
`obj:` Record a loon calling on Flathead Alpine at dawn or dusk.  

`sq_old_gus.t1.done` · NEW
**Bot:** Recorded. One loon, calling across the water. I think it was asking a question.

`sq_old_gus.done` · REVISED (from `wc_old_gus_b` done; was: "You heard one? *(quiet)* Thank you. Take the bell; I don't ring it anymore.")
**Old Gus:** That's him. That's a loon. *(quiet)* Thank you. Take the bell; I don't ring it anymore.

*(Aven's call, D7: `loon` comes out of Briar's ambience. No quest brings loons back to
Briar yet. If a later quest does, the loon calls return to Briar when it completes.)*

---

## 8. Briar befriend lines · NEW

*Each plays once, on the first hail after the cat's last task (`C0 §0.4`). The
Keepsake is the one already in `keepsakes.json`.*

`elder_moss.befriend` · NEW (Keepsake: Floating candle)
**Elder Moss:** Some evenings I float a candle on the water. Take one. Light it when you've forgotten how to sit still.

`silas.befriend` · NEW (Keepsake: Tiny birdhouse)
**Silas:** *(yawning)* Made you a tiny birdhouse. For your boat. Nobody'll live in it, but it'll feel wanted.

`pip_pebble.befriend` · REVISED (from `wc_pip_pebble_b` done, was "I drew a frog in the corner. It's a friendly frog.") (Keepsake: Crayon map)
**Pebble:** We made you a copy of our map. With the passage on it. And a frog in the corner. It's a friendly frog.
