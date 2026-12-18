# C5. Script — Starlight Nebula Lagoon (chapter 5, Nebula side quests, Homecoming)

*Approved expansion script. Format and markers: see `C0-SCRIPT-FRAME.md` §0. Greetings and
friend greets for every Nebula cat are unchanged (`05 §6.5`) unless a node here says
otherwise.*

**Truth note for this chapter.** On the Lagoon the forecast always has aurora from
20:00 to 24:00 and clear sky from 00:00 to 04:00 (`calendar.json` reservations).
"On aurora nights" (the Weaver) is always true after 20:00. The Star-Whale scene is
staged, as it is today. The survey buoys that wobble the calm reflection are new
props (`B §5`). Bot only describes them after he has scouted them.

---

## 1. `mq_nebula_1` — *Salutations!* · NEW (Professor Astra-9)

`story_c5_arrive` · KEPT *(first travel: the reflection deepens and the boat tips gently into starlight)*
**Bot:** We are on the sky. I do not have a word for this. I will keep looking for one.

`mq_nebula_1.arrive` · NEW (Bot, a moment later, on Stardust shoals)
**Bot:** There is a cat on the shoals waving a chart at us. I think she is lost.

`mq_nebula_1.offer` · REVISED (first two bubbles KEPT from `story_c5_s1`; third NEW, opening words KEPT)
**Professor Astra-9:** Salutations, Skipper and {BotName}! Welcome to Cosmic Drift Station, three point one parsecs above sea level! ⟨kept⟩
**Bot:** That is not how parsecs work. ⟨kept⟩
**Professor Astra-9:** Splendid, a colleague! Would you lead me home? I went out to survey, and my station has moved.
`obj:` Lead Professor Astra-9 home from Stardust shoals to Cosmic Drift Station.  

`mq_nebula_1.t1.wait` · NEW (Astra-9, when the Skipper pulls ahead; she follows at her own pace)
**Professor Astra-9:** Wait for me! I'm measuring the gap between us. It's growing!

`mq_nebula_1.t1.done` · NEW
**Bot:** We are here. The station is exactly where the chart says it is.
**Professor Astra-9:** Then the chart moved! Fascinating. Now. You measure fish in something called "feet". Show me?
`obj:` Show Professor Astra-9 a fish from the Lagoon, and tell her its size in feet.  

`mq_nebula_1.t2.done` · REVISED (Bot NEW; then the `host_nebula` turn-in KEPT)
**Bot:** I have told her the size in feet. She has written it down in something else. ⟨new⟩
**Professor Astra-9:** Feet! Fish have no feet! I love it. ⟨kept⟩

`mq_nebula_1.t3.brief` · KEPT (third bubble of `story_c5_s1` without its first two words, split at the sentence break; no wording change)
**Professor Astra-9:** Listen: there's a visitor here, a whale made of light. It rises where the reflection is calmest.
**Professor Astra-9:** But every time I survey the spot, the water ripples and it won't come.
`obj:` Stay anchored near the calm reflection in Nebula open for 20 game minutes.  

`mq_nebula_1.t3.done` · NEW
**Bot:** [F] The water keeps wobbling. Something is bumping it. (`fallback: silent`)
*cond:* the `reflection_wobble` beat played during the watch (`B5`).
**Bot:** Nothing came up. I sat very still. I do not think it was me.

`mq_nebula_1.t4.brief` · NEW (Bot)
**Bot:** May I look around the edge of the calm part? I would like to know what keeps bumping it.
`obj:` Have Bot count the survey buoys around the calm reflection.  

`mq_nebula_1.t4.done` · NEW
**Bot:** There are survey buoys all around the calm reflection. Rings and rings of them. Every time one bobs, the water wobbles.

`mq_nebula_1.progress` · NEW
**Professor Astra-9:** Take your time! I'm timing how long you take. For science. Ignore me.

`mq_nebula_1.ready` · NEW
**Professor Astra-9:** Salutations again! Data? Tell me everything. Use any units.

`mq_nebula_1.done` · NEW (second bubble KEPT from `story_c5_s1`)
**Professor Astra-9:** My buoys? Bumping the water? But I put them there to watch for the whale! *(a long pause)* Oh.
**Professor Astra-9:** I have measured everything. Perhaps the answer is to measure nothing? ⟨kept⟩
**Professor Astra-9:** Not yet. I'm not ready. Meet my neighbors first. They're very good at the things I'm bad at.

`mq_nebula_1.return` · NEW
**Professor Astra-9:** I tried measuring nothing this morning. I lasted until breakfast. It was an early breakfast.

---

## 2. `mq_nebula_2` — *Slow Is a Speed* · NEW (Rigel, Comet, Vega)

`mq_nebula_2.offer` · NEW (first bubble KEPT, Rigel's greeting)
**Rigel:** Fastest sail in the sky. Hello. I'd like to stop being that. ⟨kept⟩
**Rigel:** I don't know how to go slow. Comet goes fast, then naps. Maybe that's a start? Race Comet for me. I'll watch the stopping part.
`obj:` Race Comet up the comet stream.  

`mq_nebula_2.t1.brief` · KEPT (Comet's greeting, then `wc_comet_a` offer)
**Comet:** ZOOM! Hi! Bye! Hi!
**Comet:** Race me up the comet stream! Well, travel. Travel me!

`mq_nebula_2.t1.wait` · NEW (Comet, when far ahead; Comet circles back and waits)
**Comet:** Come ON! *(circles back)* Okay, I'll wait. I'm waiting fast.

`mq_nebula_2.t1.done` · KEPT (from `wc_comet_a` done)
**Comet:** You WIN. Or I won. Everyone wins!

`mq_nebula_2.t2.brief` · KEPT (from `wc_comet_b` offer)
**Comet:** Nap with me by the stream. I nap the hardest.
`obj:` Take a catnap by the comet stream.  

`mq_nebula_2.t2.done` · KEPT (from `wc_comet_b` done; Comet's befriend, Keepsake: Tail ribbon)
**Comet:** *(waking)* …I won the nap. Take a ribbon.

`mq_nebula_2.t3.brief` · KEPT (from `wc_rigel_a` offer)
**Rigel:** Sail the astral current with me, slowly. Teach me.
`obj:` Sail 300 m in Astral current with Rigel, at half throttle or slower.  

`mq_nebula_2.t3.wait` · NEW (Rigel, while the Skipper is over the slow speed; progress pauses, never resets)
**Rigel:** Oh no, you're fast too. Slower. Slower. There. I'm learning from both of us.

`mq_nebula_2.t3.done` · KEPT (from `wc_rigel_a` done)
**Rigel:** I saw a star I've passed a thousand times. Today it waved.

`mq_nebula_2.t4.brief` · NEW (Vega, on hail; greeting KEPT first)
**Vega:** I chart the Lagoon. Don't look down; I get dizzy. ⟨kept⟩
**Vega:** Rigel's slowing down? Then here's a slow puzzle. *Where three bright stars stand in the water, my chart has no name.*
**Vega:** Find it and I'll name it after you. Or after Rigel. Whoever is slower.
`obj:` Solve Vega's riddle: find where three bright stars touch the water.  

`mq_nebula_2.t4.hint1` · NEW (Bot hint ladder, `C3`)
**Bot:** Stars touch the water everywhere here. Three standing up would be easier to see from somewhere low and rocky.

`mq_nebula_2.t4.hint2` · NEW
**Bot:** Out past the current there are reefs with three tall points. From the water they might look like stars standing up.

`mq_nebula_2.t4.hint3` · NEW (the spot is marked on the chart)
**Bot:** I have marked a spot on the chart. I think it is the one. I am not completely sure, which is the fun part.

`mq_nebula_2.t4.found` · NEW (Bot, on reaching the spot)
**Bot:** Three bright stars, all standing in the water at once. I think this is the place.

`mq_nebula_2.t4.done` · NEW (Vega)
**Vega:** That's it. Three stars, standing in the water. *(writing)* There. It has a name now. Don't look. I spelled it slowly.

`mq_nebula_2.progress` · NEW
**Rigel:** Still slow? Good. Me too. It's harder than fast.

`mq_nebula_2.ready` · NEW
**Rigel:** Hello, slowly. How did it go?

`mq_nebula_2.done` · NEW
**Rigel:** Comet races, then naps. Vega waits for stars. I went slow and a star waved. Slow is a speed. Who knew?
**Rigel:** Tell the Professor. She surveys so fast she's never seen anything twice.

`vega.befriend` · REVISED (from `wc_vega_b` done, was "Gorgeous border. Take my compass; it points to friends, which is you.") (Keepsake: Friend-compass)
**Vega:** Take my compass. It points to friends, which is you. Don't look down while you use it.

---

## 3. `mq_nebula_3` — *The Light-Reed String* · NEW (Lyra, Andi, Nebula-Paws)

`mq_nebula_3.offer` · KEPT (Lyra's greeting, then `wc_lyra_a` offer)
**Lyra:** Harp music! Do you like harps? You're wrong, you do.
**Lyra:** Catch a fish in the light-reeds. Where there are fish, there are good reeds for strings.
`obj:` Catch any fish in Light-reeds.  

`mq_nebula_3.t1.done` · NEW
**Lyra:** Fish! Then the reeds there are good. Cut me one? The one that hums. You'll know it. It's showing off.
`obj:` Help Bot cut one humming light-reed for Lyra's harp.  

`mq_nebula_3.t2.retrieve` · NEW (Bot)
**Bot:** This reed is humming. I cut it very gently. It is still humming. I think it is pleased.

`mq_nebula_3.t2.done` · NEW (first bubble KEPT from `wc_lyra_a` done)
**Lyra:** Perfect reed. Hear it hum? ⟨kept⟩
**Lyra:** Now the concert needs a beat. Andi says frogs keep time. Andi has never met a frog. Go and help.
`obj:` Wearing the Frog shell, set the Reed Anchor in Light-reeds for Andi.  

`mq_nebula_3.t3.brief` · KEPT (Andi's greeting, then `wc_andi_b` offer)
**Andi:** Are you from the lakes below? Is it true there are FROGS?
**Andi:** Can your Bot be a frog? Can it frog in the light-reeds? Please?

`mq_nebula_3.t3.done` · NEW (Bot bubble KEPT from `05 §5.2`)
**Bot:** Anchor's holding in the reeds. Ribbit. I said that on purpose. ⟨kept⟩
**Andi:** RIBBIT! RIBBIT! That's the beat! And Nebula-Paws is practicing in the current. Scared. Go sit with her!
`obj:` Stay anchored in Astral current for 30 game minutes while Nebula-Paws practices.  

`mq_nebula_3.t4.brief` · REVISED (Nebula-Paws's greeting KEPT; offer from `wc_nebula_paws_a`, was "Sit with me in the current while I practice? Two hours. I'm less nervous with a friend.")
**Nebula-Paws:** Oh! An audience. *(drops a chime)* Hello. ⟨kept⟩
**Nebula-Paws:** Sit with me in the current while I practice? I'm less nervous with a friend.

`mq_nebula_3.t4.done` · KEPT (from `wc_nebula_paws_a` done; the bait recipe for `sq_nebula_weaver`)
**Nebula-Paws:** I played the whole thing! Here, the Weaver's favorite bait. Moon-milk on stardust.

`mq_nebula_3.t5.brief` · REVISED (Lyra, from `wc_lyra_b` offer, was "Station supper on Sunday. I'll play. You'll listen and pretend you hate it.")
**Lyra:** Concert at the station, at sundown. I'll play. You'll listen and pretend you hate it.
`obj:` Come to Lyra's concert at Cosmic Drift Station (19:00–21:00).  

`mq_nebula_3.t5.scene` · NEW (the gathering, `B13`: Lyra plays, Andi keeps time, Nebula-Paws chimes; in the quiet part a light turns over under the water, staged)
**Bot:** *(very quietly)* Skipper. When everyone stopped playing, something under the water turned over. I saw the light move.
**Lyra:** *(still playing)* Shh. It likes the quiet parts. Everyone does.

`mq_nebula_3.t5.done` · KEPT (from `wc_lyra_b` done; Lyra's befriend, Keepsake: Light-reed string)
**Lyra:** You tapped your paw. I SAW it. Take a string.

`mq_nebula_3.progress` · NEW
**Lyra:** Practicing! Don't listen! …You can listen a little.

`mq_nebula_3.ready` · NEW
**Lyra:** Back? Good. The harp missed you. I didn't. A little.

`mq_nebula_3.done` · NEW
**Lyra:** Did you see? It came up in the quiet part. Not the loud part. The *quiet* part.
**Lyra:** Tell Astra-9. She'll want to measure it. Tell her not to.

---

## 4. `mq_nebula_4` — *Hold Fast* · NEW (Orion-Cat, Selene, Twinkle; partly night)

`mq_nebula_4.offer` · KEPT (Orion-Cat's greeting, then `wc_orion_cat_a` offer)
**Orion-Cat:** Good evening, fellow engineer. Your deckhand has an excellent chassis.
**Orion-Cat:** Set a line in the astral current and check it after an hour. Watch how far it drifts. Data!
`obj:` Set a line in Astral current, let it soak 60 active minutes, then check how far it drifted.  

`mq_nebula_4.t1.done` · NEW (first bubble KEPT from `wc_orion_cat_a` done)
**Orion-Cat:** Drifted. Of course. But you tied it well. ⟨kept⟩
**Orion-Cat:** Everything drifts up here. Selene's garden raft drifts worst of all. Go and see. Take a pudding. Everyone takes Selene a pudding.
`obj:` Cook Moon-Milk Pudding and bring Selene the spoon.  

`mq_nebula_4.t2.brief` · KEPT (Selene's greeting, then `wc_selene_a` offer)
**Selene:** My moon garden! It's… well, it's mostly moon.
**Selene:** Cook Astra-9's moon pudding? I'll grow something from the spoon.

`mq_nebula_4.t2.done` · NEW (first bubble KEPT from `wc_selene_a` done)
**Selene:** A sprout! An actual sprout! ⟨kept⟩
**Selene:** If only the garden would stay put. It wanders off every night. Orion-Cat knows a knot. An old one.
`obj:` Tie Selene's moon-garden raft fast with Orion-Cat's old knot.  

`mq_nebula_4.t3.brief` · NEW (Bot, at the garden mooring)
**Bot:** Orion-Cat's knot. Round, through, and back. I know this one. It is a cousin of mine.

`mq_nebula_4.t3.done` · NEW
**Selene:** It's holding! *(patting the raft)* Stay. Good garden.
**Selene:** Twinkle's out late with the lanternfish again. If you see that little skiff after dark, show it the way home?
`obj:` After 20:00, lead Twinkle's skiff and her lanternfish home to Void well.  

`mq_nebula_4.t4.brief` · NEW (Twinkle, after 20:00; greeting KEPT first)
**Twinkle:** These are my lanternfish. One, two, three… lots. ⟨kept⟩
**Twinkle:** We're a long way from the well, and they keep following the moon instead of me. Lead us home?

`mq_nebula_4.t4.wait` · NEW (Twinkle, when the Skipper pulls ahead)
**Twinkle:** One, two, three… wait, stop, I lost count. Okay. Go.

`mq_nebula_4.t4.done` · NEW
**Twinkle:** Home! All of them! I counted. It's lots.

`mq_nebula_4.progress` · NEW
**Orion-Cat:** Steady work. Good engineering is mostly waiting for glue to dry.

`mq_nebula_4.ready` · NEW
**Orion-Cat:** Colleague! Report?

`mq_nebula_4.done` · NEW
**Orion-Cat:** A garden that holds, a flock that's home, and a line that drifts exactly as predicted. Everything where it should be.
**Orion-Cat:** Except the Professor's buoys. Those are where they shouldn't be. You know that. Don't you.

`selene.befriend` · REVISED (from `wc_selene_b` done, was "Day and night, both in bloom. Take a moon-flower.") (Keepsake: Moon-flower)
**Selene:** The garden stayed put all night, and something bloomed. Take a moon-flower.

---

## 5. `mq_nebula_5` — *Settle In* · REVISED (chapter 5; `story_c5_*` lines kept)

`mq_nebula_5.offer` · NEW
**Professor Astra-9:** Everyone says the same thing. Go slow. Be quiet. Stop poking the water. *(sighing)* I don't know how to do nothing.
**Bot:** I also do not know how. We can learn together.
**Professor Astra-9:** First, then: everything out of the water. Your lines. My buoys. All of it.
`obj:` Take up your trotlines on the Lagoon, so nothing tugs at the water.  

`mq_nebula_5.t1.done` · NEW
**Bot:** All our lines are up. The water has nothing to tug at. It looks relieved.
`obj:` Help Bot collect the 3 rings of survey buoys from the calm reflection.  

`mq_nebula_5.t2.ring1` · NEW (Bot, first ring aboard)
**Bot:** One ring of buoys aboard. They are humming a little. I think they are tired.

`mq_nebula_5.t2.ring2` · NEW (second ring)
**Bot:** Another ring. The water in the middle is already smoother.

`mq_nebula_5.t2.ring3` · NEW (last ring)
**Bot:** That is the last ring. Listen. Nothing is bumping anything.

`mq_nebula_5.t2.done` · NEW (Astra-9, on hail)
**Professor Astra-9:** My buoys. All of them. *(holding one)* I've had these since I was a student.
**Professor Astra-9:** Now. I'm going to sit. With you. Quietly. Starting… now.
`obj:` Anchor near the calm reflection in Nebula open and choose "Settle in".  

`story_c5_settle.cue1` · KEPT (auto, early in the settle)
**Bot:** The stars have stopped wobbling.

`story_c5_settle.cue2` · KEPT
**Bot:** The lilies are drifting toward us. Slowly. I think they are curious.

`story_c5_settle.cue3` · KEPT
**Bot:** Something is coming up. It is not in a hurry.

`story_c5_settle.astra` · REVISED (stage direction only: Astra-9 is already beside the boat, so her line plays after the first cue as before; wording KEPT)
**Professor Astra-9:** May I watch with you?

`story_c5_whale` · KEPT *(the Star-Whale rises, turns once, and the reflection fills with it; no dialogue for 10 s)*
**Professor Astra-9:** *(whispering)* I have wanted to see that for my whole life. I've never once kept still long enough.
**Bot:** Skipper. *(he holds out the short pencil)* You should write this one. I will hold the book.
`obj:` Draw the Star-Whale in the book.  
*Prompt:* **Draw it** *(the Skipper sketches the whale in the book; the drawing is a pre-made line illustration revealed stroke by stroke)*

`story_c5_whale.drawn` · KEPT
**Bot:** That is a useful note.
`reward:` Astral Starlight shell · Zero-G Winch unlocked · Book page *Starlight Nebula*.

`mq_nebula_5.return` · KEPT (Astra-9's `after_ch5` greeting, `05 §4.5`)
**Professor Astra-9:** I've stopped surveying on Tuesdays. I've seen three new things.

---

## 6. Nebula side quests

### `sq_nebula_weaver` — *The Dance* · REVISED (was `wc_nebula_paws_b`; takes in `wc_orion_cat_b`)

`sq_nebula_weaver.offer` · KEPT (Nebula-Paws's clue, then `wc_nebula_paws_b` offer)
**Nebula-Paws:** On aurora nights the Weaver ribbons through the current. I've never seen it dance to my chimes. Maybe it would, for you.
**Nebula-Paws:** Find the Weaver while I play?
`obj:` Hold a line steady in Astral current with the Zero-G Winch.  

`sq_nebula_weaver.t1.brief` · KEPT (Orion-Cat, from `wc_orion_cat_b` offer)
**Orion-Cat:** When you've a winch, hold a line in the current. I want to see the knot hold.

`sq_nebula_weaver.t1.done` · KEPT (`05 §5.2` winch bark; then `wc_orion_cat_b` done; Orion-Cat's befriend, Keepsake: Star-knot)
**Bot:** Lines are holding steady in the current.
**Orion-Cat:** Old knot, new winch. Perfect. Take my star-knot.
`obj:` Cook Moon-Milk Stardust (star-dust + trout roe + moon-milk).  
`obj:` Record the Nebula Weaver: Astral current, 20:00–24:00, aurora, Moon-Milk Stardust, Winch on.  

`sq_nebula_weaver.done` · KEPT (from `wc_nebula_paws_b` done; Nebula-Paws's befriend)
**Nebula-Paws:** It DANCED. Take a chime. Play it badly; it likes that.

### `sq_andi` — *Tell Me About Frogs* · REVISED (was `wc_andi_a`)

`sq_andi.offer` · REVISED (from `wc_andi_a` offer, was "Catch a fish in a lily cove down there and tell me about it. Especially the frogs.")
**Andi:** Your Bot can frog. But what do REAL frogs sound like? Next time you're down on Little Briar, catch the sound for me?
`obj:` Record the frogs singing on Little Briar.  

`sq_andi.t1.done` · NEW
**Bot:** Recorded. It is mostly "brek", with some "ribbit" in it. I was surprised too.

`sq_andi.done` · REVISED (first bubble KEPT from `wc_andi_a` done; second from `wc_andi_b` done, was "RIBBIT! I drew you a picture."; Andi's befriend, Keepsake: Frog drawing)
**Andi:** They SING? Frogs SING? ⟨kept⟩
**Andi:** I drew you a picture. It's a frog. It's singing. You can tell from the lines.

### `sq_twinkle` — *The Edge-Sitter* · REVISED (was `wc_twinkle_b`)

`sq_twinkle.offer` · KEPT (from `wc_twinkle_b`)
**Twinkle:** There's a goby that sits right at the edge of the deep. I've never reached it. Could you?
`obj:` After dark, catch an event-horizon goby in Void well on star-dust.  

`sq_twinkle.t1.done` · NEW
**Twinkle:** You got it! Oh, it looks lonely in there. Can it go back to its edge? It likes the edge.
`obj:` Let it go again at the edge of Void well.  

`sq_twinkle.done` · KEPT (from `wc_twinkle_b` done; Twinkle's befriend)
**Twinkle:** The Edge-Sitter! Take my crook. I'll herd with my paws.

### `sq_rigel` — *Burst* · REVISED (was `wc_rigel_b`)

`sq_rigel.offer` · KEPT (from `wc_rigel_b`)
**Rigel:** One last fast thing: the Supernova salmon. It only bites for the patient. Funny, right?
`obj:` Catch a supernova salmon from a line that has soaked at least 2 active hours.  

`sq_rigel.done` · KEPT (from `wc_rigel_b` done; Rigel's befriend)
**Rigel:** Patient AND fast. Take a sail patch.

---

## 7. `mq_homecoming` — *The First New Page* · REVISED (ending; `end_*` lines kept)

`mq_homecoming.start` · REVISED (replaces the `story_c5_whale` journal line, was "Story — Go home to Briar Landing. (A free trip is offered now.)"; the free trip stays)
`obj:` Sail home to Briar Landing.  

`mq_homecoming.t1.done` · NEW (Grandmother Whiskers; first bubble KEPT, her `after_ch5` greeting)
**Grandmother Whiskers:** There's my author. What did the lake tell you today? ⟨kept⟩
**Grandmother Whiskers:** *(turning the pages a long while)* A whale. Well. Put the kettle on, dear. No, I'll do it. Sit.
**Grandmother Whiskers:** Let's do this properly. At dusk, with everyone. I'll need my good thread. Biscuit borrowed it. Biscuit borrows everything.
`obj:` Fetch Grandmother's good thread from Biscuit's barge.  

`mq_homecoming.t2.done` · NEW (Biscuit)
**Biscuit:** Grandmother's thread? *(rummaging)* It was holding a pie crust together. Was. Here! Tell her the pie says thank you.

`mq_homecoming.t3.brief` · NEW (Grandmother Whiskers, on hail)
**Grandmother Whiskers:** Good. Now, the others will want to listen, and they won't all fit on my porch. Pounce has a radio. Ask nicely.
`obj:` Ask Postmaster Pounce to bring the radio. Pounce waits at Briar Landing today.  

`mq_homecoming.t3.done` · NEW (Postmaster Pounce)
**Postmaster Pounce:** Postmaster Pounce, at your service! The radio? It's been to every lake twice this week. Everybody wants to listen in.
**Postmaster Pounce:** I'll have it on the counter by dusk. Hang a few lanterns, would you? A reading wants a bit of light.
`obj:` Hang 3 lanterns along the Briar Landing dock.  

`mq_homecoming.t4.done` · NEW
**Bot:** The lanterns are up. The dock looks like it is expecting someone. I think it is expecting us.

`mq_homecoming.t5.brief` · NEW (Grandmother Whiskers, on hail)
**Grandmother Whiskers:** And something to eat. Nobody listens well hungry. Cook whatever you like best, dear.
`obj:` Cook a dish to share at the reading.  

`mq_homecoming.t5.done` · NEW
**Grandmother Whiskers:** That smells like a good day. Come back at dusk. Everyone will be here. Well. Everyone will be on the radio.
`obj:` Come to Briar Landing at dusk (18:00–22:00) to read the five notes.  

`mq_homecoming.progress` · NEW
**Grandmother Whiskers:** No rush, dear. Dusk comes every day. That's the nice thing about it.

`mq_homecoming.ready_wait` · NEW (everything done, before dusk)
**Grandmother Whiskers:** Not yet. A little longer. Sit and watch the lanterns with me.

`end_01` · KEPT *(Briar Landing at dusk; lanterns; Pounce's radio on the counter)*
**Grandmother Whiskers:** Read them to me, dear. All five. The others are listening on Pounce's radio. Doc insisted.
*(the five notes appear one by one, each with a short host reaction)*

`end_01.doc` · KEPT
**Doc Barnaby (radio):** The jug and me thank you!

`end_01.huck` · KEPT
**Captain Huckleberry (radio):** Ho-ho! I've told that one six times already!

`end_01.sora` · KEPT
**Sora (radio):** Gap filled. Thank you.

`end_01.astra` · KEPT
**Professor Astra-9 (radio):** Still no units! Wonderful!

`end_02` · KEPT
**Grandmother Whiskers:** Five useful notes. My grandmother would have liked you, Skipper. She'd have said the book's been waiting for you.
*(she re-stitches the spine; the title lettering changes: The Book of Five Waters; the author line gains "the Skipper & {BotName}")*
**Grandmother Whiskers:** There. Now it's yours as much as anyone's. Keep filling it. Or don't. The lake won't mind either way.

`end_03` · KEPT
**Grandmother Whiskers:** And look at you, {BotName}. A new knot.
**Bot:** Different knot. Still my favorite.
*(credits over the boat on still water at dawn; play resumes at the landing)*
