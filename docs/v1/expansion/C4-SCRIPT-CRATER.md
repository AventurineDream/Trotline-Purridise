# C4. Script — Crater Caldera (chapter 4, Crater side quests)

*Approved expansion script. Format and markers: see `C0-SCRIPT-FRAME.md` §0. Greetings and
friend greets for every Crater cat are unchanged (`05 §6.4`) unless a node here says
otherwise.*

**Truth note for this chapter.** On Crater the forecast always has fog from 00:00 to
04:00 and clear sky from 16:00 to 20:00 (`calendar.json` reservations). Friday dawn
is Fog Lift. No new line says *when* fog comes. The clear-night tasks use
20:00–24:00, the only night hours that can be clear. The chapter's own fog
(`story_c4_s2`) is staged as it is today.

---

## 1. `mq_crater_1` — *A Gap in the Chart* · NEW (Sora, Ember)

`mq_crater_1.offer` · REVISED (first two bubbles KEPT from `story_c4_s1`; third NEW)
**Sora:** Skipper. Bot. Welcome. One question first: do you like waiting? ⟨kept⟩
**Sora:** My survey marker is out there. The fog sits on it every morning. My chart has a hole exactly where the marker is. ⟨kept⟩
**Sora:** Before we wait, learn the water. There are safe coves around the rim. You'll want one when the fog comes.

`mq_crater_1.accept` · NEW
**Sora:** Good. The coves are on your chart. Go gently. The water is deeper than it looks.
`obj:` Visit the 3 marked safe coves.  

`mq_crater_1.t1.done` · NEW
**Bot:** All the safe coves are on our chart now. I like knowing where to go if the weather changes its mind.

`mq_crater_1.t2.brief` · NEW (Sora, on hail)
**Sora:** Now draw the marker for me. From the dock, as you see it. I want to know if your eyes find the same hole mine do.
`obj:` Sketch the survey marker from Caldera Rim Dock.  

`mq_crater_1.t2.done` · NEW
**Bot:** [F] Drawn. A post, a ring on top, and a great deal of fog. · [U] Drawn. A post with a ring on top. It is too far away to read.
*cond:* the weather is fog or mist when the sketch is taken.

`mq_crater_1.t3.brief` · NEW (Sora)
**Sora:** Same hole. Good. Ember keeps a lookout log. She'll tell you she's the lookout. She is.
`obj:` Ask Ember what her lookout log says about the fog.  

`mq_crater_1.t3.done` · NEW (Ember; greeting KEPT first)
**Ember:** I'm the lookout. Official. My dad says I'm *a* lookout, but I'm *the* lookout. ⟨kept⟩
**Ember:** My log says the fog comes in from the springs side. And on clear nights the marker winks. Nobody believes the winking part.
**Ember:** Write that down. In ink. Then they'll have to.

`mq_crater_1.t4.brief` · NEW (Bot, after Ember)
**Bot:** Sora asked for her depths too. I will listen to the deep water for her.
`obj:` Have Bot scout Cobalt deep so Sora can check her depths.  

`mq_crater_1.t4.done` · NEW
**Bot:** I have the depths. Sora will want them in her own handwriting, so I will read them out slowly.

`mq_crater_1.progress` · NEW
**Sora:** No hurry. The marker has been out there longer than both of us.

`mq_crater_1.ready` · NEW
**Sora:** Skipper. What did the water say?

`mq_crater_1.done` · NEW
**Sora:** Coves, depths, and a drawing with the same hole as my chart. Good. Then we agree on what we don't know.
**Sora:** The others on the caldera will ask for help. Help them. Everything here touches the fog sooner or later.

`mq_crater_1.return` · NEW
**Sora:** The hole is still there. I've stopped minding it. Mostly.

---

## 2. `mq_crater_2` — *The Bathhouse* · NEW (Nyx, Ashby, Fumi; partly night)

`mq_crater_2.offer` · KEPT (Nyx's greeting, then `wc_nyx_a` offer)
**Nyx:** Welcome to the bathhouse. Do not splash. I'm only half joking.
**Nyx:** Set a line near the warm springs with ember grubs. If the fish come, the guests will too.
`obj:` Set a line with ember grubs in Thermal springs, let it soak 60 active minutes, then check it.  

`mq_crater_2.t1.done` · NEW (first bubble KEPT from `wc_nyx_a` done)
**Nyx:** Warm water, happy fish. I'll put the lanterns up again. ⟨kept⟩
**Nyx:** Guests want a warm cup when they arrive. Ashby has wanted a savory one for ages. Sora's broth, apparently. Bring one over?
`obj:` Cook Cobalt Mineral Broth and bring a cup to Ashby on Pumice shelf.  

`mq_crater_2.t2.brief` · KEPT (Ashby's greeting, on hail before the broth is cooked)
**Ashby:** Cocoa? It's better on foggy mornings. I hate foggy mornings.

`mq_crater_2.t2.done` · KEPT (from `wc_ashby_b` done; this is also Ashby's befriend line, Keepsake: Cocoa mug)
**Ashby:** Savory cocoa. I've made a terrible mistake and I love it. Take the mug.

`mq_crater_2.t3.brief` · NEW (Fumi, on hail; greeting KEPT first)
**Fumi:** Good evening. Welcome. *(sneeze)* Ha! Excuse me. ⟨kept⟩
**Fumi:** Nyx asked me for lanterns for the bathhouse walk. I made them. Hanging them is the part I'm bad at. Too much sneezing.
**Fumi:** After dark, please. Lanterns are shy in daylight.
`obj:` After 20:00, hang Fumi's 3 paper lanterns along the bathhouse walk.  

`mq_crater_2.t3.done` · NEW
**Fumi:** There. Every one straight. Mine are never straight. *(sneeze)* Ha! Now one of them is crooked.

`mq_crater_2.t4.brief` · NEW (Nyx, on hail)
**Nyx:** The walk is lit. One last thing. Come sit in the springs at first light and watch the water. Say nothing. You'll see why.
`obj:` At dawn, stay anchored in Thermal springs for 20 game minutes and watch the water (05:00–07:00).  

`mq_crater_2.t4.done` · NEW
**Bot:** [F] Steam is rising off the springs and drifting out over the caldera. It looks like the start of fog. (`fallback: silent`)
*cond:* the `spring_steam` beat played during the watch (`B5`).
**Bot:** The water here is warmer than the air. I can feel it through the deck.

`mq_crater_2.progress` · NEW
**Nyx:** Quietly, please. The bathhouse has a reputation.

`mq_crater_2.ready` · NEW
**Nyx:** You've been sitting very still. Good. Come in. Carefully.

`mq_crater_2.done` · NEW
**Nyx:** The springs breathe all night, and the breath drifts out over the water. I think Sora's fog starts in my bath.
**Nyx:** Tell her. She'll pretend she knew. *(she almost smiles)* The lanterns stay lit now. For the guests. And for you.

`mq_crater_2.return` · NEW
**Nyx:** Paws in. Don't splash. I see you thinking about splashing.

---

## 3. `mq_crater_3` — *Glass Shore* · NEW (Ignis, Basalt Bea, Tamsin)

`mq_crater_3.offer` · KEPT (Ignis's greeting, then `wc_ignis_a` offer)
**Ignis:** HELLO! Have you seen the cinder isle?! The shore is GLASS!
**Ignis:** Send your Bot along the obsidian cliffs! Tell me what he sees!
`obj:` Have Bot scout Obsidian cliffs.  

`mq_crater_3.t1.done` · NEW (first bubble KEPT from `wc_ignis_a` done)
**Ignis:** SEE?! Glass! ⟨kept⟩
**Ignis:** I dive here every day. Be my buddy? Buddies follow buddies. That's the rule. I made the rule.
`obj:` Be Ignis's dive buddy: follow along the cinder isle shallows.  

`mq_crater_3.t2.wait` · NEW (Ignis, when the Skipper falls behind; Ignis waits)
**Ignis:** *(surfacing)* Buddy check! Still there? Good! *(splash)*

`mq_crater_3.t2.done` · NEW
**Ignis:** Best buddy ever. *(whispering)* Look. The pumice floated off the shelf again. Bea will want that.
`obj:` Help Bot catch the pumice stone floating off Pumice shelf, and trade it to Basalt Bea.  

`mq_crater_3.t3.retrieve` · NEW (Bot)
**Bot:** Got it. It is a stone that floats. I am choosing not to think about that.

`mq_crater_3.t3.done` · NEW (Basalt Bea; first two bubbles KEPT)
**Basalt Bea:** Hold this rock. No, this one. Where did I put the other one? ⟨kept⟩
**Basalt Bea:** Floating stone. Still amazes me. ⟨kept⟩
**Basalt Bea:** Trade you. A glass pebble. I found it under the survey marker once. Don't ask what I was doing there.

`mq_crater_3.t4.brief` · KEPT (Tamsin's greeting, then `wc_tamsin_a` offer)
**Tamsin:** Mind your wake near the shore, please. Clear water is everyone's.
**Tamsin:** If you catch a Lahontan, it goes right back, and you'll see why. They're rare here. Catch one and let it go.
`obj:` Catch a Lahontan cutthroat while Tamsin watches, and see it go back.  

`mq_crater_3.t4.done` · KEPT (`05 §5.4` protected release; then `wc_tamsin_a` done)
**Bot:** This is a {fish}. They are protected here, so back it goes. The book still counts it.
**Tamsin:** Back home it goes. Clear water is a lot of small kindnesses.

`mq_crater_3.progress` · NEW
**Ignis:** *(whispering)* Take your time. *(loudly)* TAKE YOUR TIME!

`mq_crater_3.ready` · NEW
**Ignis:** BUDDY! *(whisper)* Hi. How did it go?

`mq_crater_3.done` · NEW
**Ignis:** Glass shore, floating stones, and a fish that goes home again. This is the BEST lake. *(whisper)* Don't tell the others.
**Ignis:** Bea found glass under the marker. UNDER the marker! Somebody should look. Not me. I'm busy being amazed.

`tamsin.befriend` · REVISED (from `wc_tamsin_b` done, was "Fifteen. The water's in good paws. Wear this pin.") (Keepsake: Clean-water pin)
**Tamsin:** The water's in good paws. Wear this pin. *(she looks down)* Ignore my paws.

---

## 4. `mq_crater_4` — *The Lookout* · NEW (Ember, Juno, Mist)

`mq_crater_4.offer` · KEPT (from `wc_ember_a`)
**Ember:** Do a lookout loop across the open caldera! Report anything big!
`obj:` Do Ember's lookout loop: travel 500 m in Caldera open.  

`mq_crater_4.t1.done` · NEW (first bubble KEPT from `wc_ember_a` done)
**Ember:** Report: everything is big. Good job. ⟨kept⟩
**Ember:** Next. Juno says the water shows the sky. Juno says a lot of things. Check, please. Lookouts check.
`obj:` Wait anchored in Caldera open for 30 game minutes while it's clear.  

`mq_crater_4.t2.brief` · KEPT (Juno's greeting, then `wc_juno_a` offer)
**Juno:** *(yawning)* Is it night yet? I'm an astronomer. I keep missing it.
**Juno:** On a clear day the water's so still it shows the sky. Wait in it with me?

`mq_crater_4.t2.done` · NEW (first bubble KEPT from `wc_juno_a` done)
**Juno:** See? The sky lies down on the water. I *knew* it. ⟨kept⟩
**Juno:** Now stars. Real ones, at night. Draw them for me? I'll be asleep. I'm always asleep for the good part.
`obj:` On a clear night (20:00–24:00), sketch the stars on the water in Caldera open for Juno.  

`mq_crater_4.t3.done` · NEW
**Bot:** Drawn. Every star, twice. Once up, once down. I ran out of dots.

`mq_crater_4.t3.after` · NEW (Juno, next hail; the illustration has one extra star in the reflection, see `B §5`)
**Juno:** Twice! I KNEW it. *(she squints)* Wait. There's one down here that isn't up there. Show Sora. Show everyone.

`mq_crater_4.t4.brief` · KEPT (Mist's greeting, then `wc_mist_a` offer)
**Mist:** *(whisper)* hello… *(enormous sneeze)* …sorry.
**Mist:** *(whisper)* My poem is about the fog. Wait in it with me, among the drowned pines. Then I'll read it.
`obj:` Wait anchored in Drowned pines 30 game minutes in the after-midnight fog (00:00–04:00), then hear Mist's poem.  

`mq_crater_4.t4.done` · KEPT (from `wc_mist_a` done, the poem; it opens the Fire-Lizard gate)
**Mist:** *Something warm walks under the cold, / carrying a lamp it was never told about. / I hear it more than see it, / and I don't mind.*

`mist.befriend` · REVISED (from `wc_mist_b` done, was "*(whisper)* there it is. Take the poem; I know it by heart.") (Keepsake: Poem scroll)
**Mist:** *(whisper)* Take the poem. I know it by heart. *(sneeze)* …sorry.

`mq_crater_4.progress` · NEW
**Ember:** Lookout status: waiting. Waiting is most of lookout. Nobody tells you that.

`mq_crater_4.ready` · NEW
**Ember:** Report, please! Use your lookout voice!

`mq_crater_4.done` · NEW (third bubble KEPT from `wc_ember_b` done; this is Ember's befriend, Keepsake: Lookout binoculars)
**Ember:** The water shows the sky. The stars come twice. Something warm walks in the fog. My log has never been this good.
**Ember:** Official lookout finding: Sora's marker is weird. In a good way. I think.
**Ember:** Take my binoculars, I have, um, a spare pair. My eyes. ⟨kept⟩

`ember.after_ch4` · NEW (Ember's greeting once chapter 4 is done; first words KEPT from `wc_ember_b` done)
**Ember:** ALL CLEAR! The marker's fixed! Sora told me! Well, she nodded. It counts.

`juno.befriend` · KEPT (from `wc_juno_b`; plays on the first hail after both her last task and chapter 5) (Keepsake: Star chart)
**Juno:** You went IN the reflection? Come tell me everything.
**Juno:** I told everyone. I TOLD them. Take my chart, you'll use it more than me.

---

## 5. `mq_crater_5` — *The Fog Marker* · REVISED (chapter 4; `story_c4_*` lines kept)

`mq_crater_5.offer` · NEW (second bubble KEPT from `story_c4_s1`)
**Sora:** Everyone on the caldera has been bringing me pieces. Enough pieces. Let's look at the marker itself.
**Sora:** The forecast says the fog will lift. Choose a safe cove and wait for it. Then we read the marker together. ⟨kept⟩
`obj:` Wait in one of the 3 marked coves until the fog clears. Anchored time adds up; drifting does not reset it.  

`story_c4_s2.progress` · KEPT
**Bot:** [F] Fog is thinning. I can see the rim now. · [U] Still foggy. That is all right. Fog is a kind of weather that likes company.

`story_c4_s2.completion` · KEPT
**Bot:** The marker is visible. It is a brass ring on a post. It is pointing up.
`obj:` Have Bot scout the survey marker.  

`story_c4_knot` · KEPT *(at the marker, after the scout report)*
**Bot:** Skipper. My collar again. Will you help me tie it? I would like to choose the knot.
*Choices (cosmetic, saved):* **Square knot** · **Bow** · **Sailor's hitch**
**Bot:** This one. I can loosen it myself when it is cold, and tighten it when it is windy. It adjusts.

`mq_crater_5.t3.brief` · NEW (Bot, after the knot)
**Bot:** Ember says the marker winks on clear nights. I would like to see it wink. For the log.
`obj:` On a clear night (20:00–24:00), stay anchored by the survey marker for 20 game minutes and watch it.  

`mq_crater_5.t3.done` · NEW
**Bot:** [F] There. The ring caught a star and let it go. Ember was right. (`fallback: silent`)
*cond:* the `marker_glint` beat played during the watch (`B5`).
**Bot:** I have watched a post for a long time. It was more interesting than I expected.

`mq_crater_5.t4.brief` · NEW (Bot)
**Bot:** Now that it is clear, may we draw it again? Sora's chart should have a marker in it, not a hole.
`obj:` Sketch the survey marker again, now that you can see it.  

`mq_crater_5.t4.done` · NEW
**Bot:** Drawn. A post, a brass ring, and no fog at all. The ring is pointing at the sky, not the water.

`story_c4_end` · KEPT *(turn in to Sora)*
**Sora:** The reading is… odd. The marker isn't measuring the water. It's measuring the reflection.
**Sora:** On the clearest nights the caldera holds the whole sky. This says the reflection there is deep enough to sail into. I've checked it eleven times.
**Bot:** I would like to check it a twelfth time. Then go.
**Sora:** Of course you would. Professor Astra-9 lives there. Tell her I said her units are wrong.
`reward:` Star reading · Nebula travel · Book page *Crater Caldera*.

`mq_crater_5.return` · KEPT (Sora's `after_ch4` greeting, `05 §4.4`)
**Sora:** My chart has no gaps now. I keep looking at where the gap was.

---

## 6. Crater side quests

### `sq_fog_names` — *Fog Names* · REVISED (was `host_crater`)

`sq_fog_names.offer` · KEPT (`host_crater` offer)
**Sora:** Every fog here has a name. Wait in one, and tell me how it felt. I'll tell you what it's called.
`obj:` Wait anchored in any Crater fog for 30 game minutes. It comes in after midnight.  

`sq_fog_names.t2.brief` · NEW (Bot, when the wait is done)
**Bot:** Sora asked how the fog felt. I would like to draw it instead. Feelings are hard to say and easier to draw.
`obj:` Sketch the fog for the margin of Sora's chart.  

`sq_fog_names.t2.done` · NEW
**Bot:** Drawn. It is mostly gray, with a soft edge where the boat is. I think the fog was leaning on us. Kindly.

`sq_fog_names.done` · KEPT (`host_crater` turn-in)
**Sora:** That one is Bartholomew. He's shy. He liked you.

`sq_fog_names.repeat_1` · NEW (repeat turn-ins: one of three, never the same twice in a row)
**Sora:** That one is Agnes. She hums when she thinks no one is listening.

`sq_fog_names.repeat_2` · NEW
**Sora:** That one is Little Tom. He only comes in when he's sure you're staying.

`sq_fog_names.repeat_3` · NEW
**Sora:** That one is Odette. She's old. She was here before the chart was.

### `sq_basalt_bea` — *A Stone From Every Lake* · REVISED (was `wc_basalt_bea_b`)

`sq_basalt_bea.offer` · KEPT (from `wc_basalt_bea_b`)
**Basalt Bea:** I want a rock from every lake. Go look at the rocky spots on Briar, Cedar and Flathead for me?
`obj:` Help Bot pick up a stone from the rocky shore on Little Briar, Cedar Creek and Flathead Alpine.  

`sq_basalt_bea.t1.briar` · NEW (Bot, picking up the Briar stone)
**Bot:** A Briar stone. It is round and a little mossy. It smells like the landing.

`sq_basalt_bea.t1.cedar` · NEW
**Bot:** A Cedar stone. It is flat. Very good for skipping. I am not going to skip it.

`sq_basalt_bea.t1.flathead` · NEW
**Bot:** A Flathead stone. It is very cold and has a stripe. I will keep it in the warm pocket.

`sq_basalt_bea.progress` · NEW
**Basalt Bea:** Got my rocks? No? Good, I'd only lose them. Bring them anyway.

`sq_basalt_bea.done` · KEPT (from `wc_basalt_bea_b` done; Bea's befriend)
**Basalt Bea:** You remembered all of them! I won't. Keep this pocket stone.

### `sq_fumi` — *Your Lantern* · REVISED (was `wc_fumi_a` + `wc_fumi_b`)

`sq_fumi.offer` · REVISED (from `wc_fumi_b` offer, was "I make a lantern for each friend. Catch three kinds of night fish here, so I know your colors.")
**Fumi:** I make a lantern for each friend. Show me your favorite fish, so I know your color.
`obj:` Show Fumi your favorite fish, so she knows your color.  

`sq_fumi.t1.done` · NEW
**Fumi:** That one? Then that is your color. I'll start tonight. *(sneeze)* Ha! Excuse me.
`obj:` After 20:00, hang your lantern in Moss gardens.  

`sq_fumi.t2.done` · KEPT (from `wc_fumi_a` done)
**Fumi:** All lit. One for you.

`sq_fumi.done` · KEPT (from `wc_fumi_b` done; Fumi's befriend)
**Fumi:** Your lantern. It suits you. *(sneeze)* Ha!

### `sq_obsidian_gar` — *Black Glass* · REVISED (was `wc_ignis_b`)

`sq_obsidian_gar.offer` · KEPT (Ignis's clue, then `wc_ignis_b` offer)
**Ignis:** *(whispering)* There's a gar by the isle as black as the shore. Late afternoon, clear sky. Mineral shad. Shh.
**Ignis:** *(whisper)* Catch it. Then tell me loudly.
`obj:` Cook Mineral Shad (cut shad + ember grubs + mineral salt).  
`obj:` Record the Obsidian Gar: Obsidian cliffs, 16:00–20:00, clear sky, Mineral Shad.  

`sq_obsidian_gar.done` · KEPT (from `wc_ignis_b` done; Ignis's befriend)
**Ignis:** IT'S SO SHINY!! Take a bead from the shore.

### `sq_fire_lizard` — *The Old Bather* · REVISED (was `wc_nyx_b`)

`nyx.clue` · KEPT (Nyx's clue; heard any time after `mq_crater_2`)
**Nyx:** Some nights in the fog, something big and glowing walks the spring bottom. Not a fish. Mist wrote a poem about it. Ask her first, then bring dumplings.

`sq_fire_lizard.offer` · KEPT (from `wc_nyx_b`; offered once Mist's poem is heard)
**Nyx:** Find the old bather. I want to know it's well.
`obj:` Cook Ember Grub Dumplings (ember grubs + dough balls + mineral salt).  
`obj:` Record the Caldera Fire-Lizard: Thermal springs, 00:00–04:00, fog, Ember Grub Dumpling.  

`sq_fire_lizard.done` · KEPT (from `wc_nyx_b` done; Nyx's befriend)
**Nyx:** A salamander! Of course. Take a token; it can bathe for free.
