# C2. Script — Cedar Creek (chapter 2, Cedar side quests)

*Approved expansion script. Format and markers: see `C0-SCRIPT-FRAME.md` §0. Greetings and
friend greets for every Cedar cat are unchanged (`05 §6.2`) unless a node here says
otherwise. V3 quests q02, q08–q12 keep their shipped dialogue (`narrative_v1.json`).
Safety staging holds throughout: nothing here sends the Skipper near the spillway, and
the riprap is only ever seen from the drift line or from a distance.*

---

## 1. `mq_cedar_1` — *Wrong Directions* · NEW (Doc Barnaby, Patch)

`mq_cedar_1.offer` · REVISED (first two bubbles KEPT from `story_c2_s1`; third NEW)
**Doc Barnaby:** Skipper! Heard you found a whole passage on Briar. Well, I've lost a whole jug. ⟨kept⟩
**Doc Barnaby:** For thirty years my blue jug marked the catfish pool. Now it's gone and I keep sending folks to the wrong water. Embarrassing! ⟨kept⟩
**Doc Barnaby:** Here's how I've been sending them. Follow my directions and see where you end up. Then you'll see my problem.

`mq_cedar_1.accept` · NEW
**Doc Barnaby:** Leaning cypress, red float, old piling. Can't miss it. Well. I can.
`obj:` Follow Doc's old directions: pass his 3 landmarks in order.  

`mq_cedar_1.t1.wp1` · NEW
**Bot:** Landmark one: a leaning cypress. It is leaning exactly as described.

`mq_cedar_1.t1.wp2` · NEW
**Bot:** Landmark two: a red float. It is very red.

`mq_cedar_1.t1.wp3` · NEW
**Bot:** Landmark three: an old piling. There is no jug. There is a lot of water where a jug could be.
`obj:` Have Bot scout the spot where the blue jug used to sit.  

`mq_cedar_1.t2.done` · NEW
**Bot:** There is a rope scuff on the piling. Something was tied here for a long time, and then it was not.

`mq_cedar_1.t3.brief` · NEW (Patch, on hail)
**Patch:** My box of lost things? Sure! Lures, a sock, a teapot lid… and a cork with blue paint on it.
**Patch:** It's Doc's, isn't it. Take it to him. Everything goes back where it came from. That's my rule.
`obj:` Ask Patch to look in his box of lost things on Clear Creek coves.  

`mq_cedar_1.t4.brief` · NEW (Bot, once the cork is in the satchel)
**Bot:** If the catfish pool is still by the old piling, a line there will say so.
`obj:` Set a line where the jug used to sit and check it after 30 active minutes.  

`mq_cedar_1.t4.done` · NEW
**Bot:** [F] The line came up light. If there was a catfish pool here, the catfish have moved. · [U] A few catfish. Fewer than Doc promised. I think the pool is drifting too.
*cond:* the haul held no more than one catfish-group fish (the old spot is tuned thin on catfish).

`mq_cedar_1.progress` · NEW
**Doc Barnaby:** Take your time! I've been wrong for a month. Another hour won't hurt.

`mq_cedar_1.ready` · NEW
**Doc Barnaby:** Well? Is my old spot still good? Be gentle.

`mq_cedar_1.done` · NEW
**Doc Barnaby:** That's off my jug! So the current took it. And the fish didn't wait around for it to come back. Ha! Can't blame 'em.
**Doc Barnaby:** Folks here notice things. Maeve watches her buoys, Belle watches the pecans, Luz the pool at night. Ask what's moved.
**Doc Barnaby:** Me, I'll be right here. Checking three gauges.

`mq_cedar_1.return` · NEW
**Doc Barnaby:** Still sending folks the long way round. Nobody's complained. Yet.

---

## 2. `mq_cedar_2` — *Slow Turns* · NEW (Captain Maeve, Sparky, Kit)

`mq_cedar_2.offer` · REVISED (first bubble KEPT from `wc_captain_maeve_b`; second NEW)
**Captain Maeve:** My practice buoys are in the sheltered cove. Follow them at your own pace, round and back. ⟨kept⟩
**Captain Maeve:** Slow, mind. And one of them's wandered off. Everything's wandering this year.
`obj:` Pass Captain Maeve's 4 practice buoys in order at half throttle or slower.  

`mq_cedar_2.t1.too_fast` · NEW *(passing a buoy above the speed cap; at most once per run)*
**Captain Maeve:** Whoa there! Slow turns. The buoys aren't going anywhere. Well. One is.

`mq_cedar_2.t1.done` · REVISED (was the first half of `wc_captain_maeve_b` done: "Lovely line! You've got whisker-sense for open water. Have my whistle.")
**Captain Maeve:** Lovely line! You've got whisker-sense for open water.
`obj:` Help Bot unhook the practice buoy that drifted off its mark.  

`mq_cedar_2.t2.done` · NEW
**Bot:** Practice buoy recovered. Its shackle is worn through. It was not the buoy's fault.

`mq_cedar_2.t3.brief` · NEW (Sparky, on hail)
**Sparky:** A buoy with a bad shackle! Give it here. I've got one that doesn't squeak. Much.
`obj:` Take the buoy to Sparky at Creek channels for a new shackle.  

`mq_cedar_2.t3.done` · NEW
**Sparky:** *(clank, whirr)* HA! Fixed! *(much quieter)* Sorry. It's fixed.
`obj:` Set the mended buoy back on its mark in Clear Creek coves.  

`mq_cedar_2.t4.done` · NEW
**Bot:** Buoy four is back on its mark. It is standing very straight.

`mq_cedar_2.t5.brief` · REVISED (Kit, on hail; was `wc_kit_a` offer: "Ranger check: visit the flats, the coves and the landing, and say 'all clear' at each! I'm practicing!")
**Kit:** Ranger loop! Follow me: flats, coves, landing. I say "all clear" at each one. You say it too!
`obj:` Follow Kit on her ranger loop: flats, coves and landing.  

`mq_cedar_2.t5.wait` · NEW *(C2: when the Skipper falls behind)*
**Kit:** Waiting! Rangers wait. It's in the handbook.

`mq_cedar_2.t5.done` · KEPT (from `wc_kit_a` done)
**Kit:** All clear, all clear, all clear! You're a natural.
*(she tips her paddleboat in the shallows, laughing)*

`mq_cedar_2.progress` · NEW
**Captain Maeve:** No rush. I've never once rushed, and look how well I turned out.

`mq_cedar_2.ready` · NEW
**Captain Maeve:** There's my student. How'd the course treat you?

`mq_cedar_2.done` · NEW (third bubble REVISED from `wc_captain_maeve_b` done, was "Lovely line! You've got whisker-sense for open water. Have my whistle."; Maeve's befriend, Keepsake: Brass whistle)
**Captain Maeve:** Buoys back, course clear, Kit's practiced. And you went slow. I watched.
**Captain Maeve:** That buoy didn't wander by itself, you know. The current's pulling harder toward the riprap this year. Tell Doc.
**Captain Maeve:** Have my whistle. Blow it whenever you're tempted to hurry. ⟨revised⟩

`mq_cedar_2.return` · NEW
**Captain Maeve:** Buoys are holding. I checked them slowly.

---

## 3. `mq_cedar_3` — *Under the Pecans* · NEW (Belle Pecan, Dr. Alder, Quill)

`mq_cedar_3.offer` · REVISED (first bubble REVISED from `wc_belle_pecan_a`, was: "…Catch three fish under them so I know they're useful."; second NEW)
**Belle Pecan:** My pecan trees shade the flooded shoreline. Catch a fish under them so I know they're useful.
**Belle Pecan:** Afternoon's best, sugar. That's when the shade's widest.
`obj:` Catch a fish in Flooded shoreline in the afternoon shade (13:00–17:00).  

`mq_cedar_3.t1.done` · NEW (first bubble KEPT from `wc_belle_pecan_a` done)
**Belle Pecan:** Shade AND fish. Good trees. ⟨kept⟩
**Belle Pecan:** Now don't you eat it! Show Dr. Alder. She draws every fish she meets.
`obj:` Keep it in the livewell and show it to Dr. Alder in Southern basin.  

`mq_cedar_3.t2.brief` · NEW (Dr. Alder, on hail, with the fish shown)
**Dr. Alder:** Hold it still. *(she sketches fast)* Thirteen fin rays. Lovely. I'll call it Aunt Hortense.
**Dr. Alder:** From the shade, you say? Then they've moved in from the old pool. I've been hearing it for weeks.
**Dr. Alder:** Let her go back under the pecans, please. That's her house now.
`obj:` Let it go again under the pecans in Flooded shoreline.  

`mq_cedar_3.t3.done` · NEW
**Bot:** Released. She did not look back. Fish never do.

`mq_cedar_3.t4.brief` · NEW (Dr. Alder, next hail)
**Dr. Alder:** The drum grunt at dusk, down in the basin. That's how I count them. If {BotName} can draw a sound, draw that one.
`obj:` At dusk (17:00–20:00), listen for the drum in Southern basin and sketch the sound.  

`mq_cedar_3.t4.done` · NEW
**Bot:** Drawn. One drum, grunting. I drew the grunt as a little cloud. Dr. Alder may correct me.

`mq_cedar_3.t4.after` · NEW (Dr. Alder, next hail)
**Dr. Alder:** A cloud. That's exactly what it sounds like. Aunt Beatrix would approve.

`mq_cedar_3.t5.greet` · NEW (Quill, first meeting; Quill had no first greeting in `05`)
**Quill:** Ah, a listener! Sit, sit. I'll be brief. I'm never brief.

`mq_cedar_3.t5.brief` · NEW (Quill)
**Quill:** I wrote this last week and I don't know what it means. Perhaps you will.
**Quill:** *"Blue sat thirty years where the catfish slept. It walked off with the water, and the loud stones kept it."*
`obj:` Solve Quill's verse to find where something blue was seen.  

`mq_cedar_3.t5.hint1` · NEW
**Bot:** I think Quill means a place where the water is loud.

`mq_cedar_3.t5.hint2` · NEW
**Bot:** Loud water and stones. I think it is near Dam riprap. We can look from the safe side.

`mq_cedar_3.t5.hint3` · NEW
**Bot:** I have marked the spot on the chart. I hope Quill does not mind.

`mq_cedar_3.t5.done` · NEW
**Bot:** There is something blue under the stones, far off. The current is strong there. We should tell Doc, not touch it.

`mq_cedar_3.progress` · NEW
**Belle Pecan:** Pecan for the road? Pecan for the road.

`mq_cedar_3.ready` · NEW
**Belle Pecan:** Sugar! You're back. Tell me everything, slowly, I'm shelling.

`mq_cedar_3.done` · NEW (third bubble REVISED from `wc_belle_pecan_b` done, was: "You didn't ask! You're my favorite. Here's a charm, not the recipe."; Belle's befriend, Keepsake: Pecan-shell charm)
**Belle Pecan:** So the fish moved under my trees, Dr. Alder heard the drum move too, and Quill's poem is about Doc's jug!
**Belle Pecan:** Everyone's been noticing. Nobody's been saying. That's Cedar for you.
**Belle Pecan:** Here's a charm for your trouble. Not the recipe. Never the recipe. ⟨revised⟩

`belle_pecan.greet.cookout` · REVISED (from `wc_belle_pecan_b` offer and done; was "Sunday I'm bringing pie to the cookout. You'll come? You won't ask for the recipe?")
**Belle Pecan:** Pie for everyone! You came! And you didn't ask for the recipe. You're my favorite.

`mq_cedar_3.return` · NEW
**Belle Pecan:** Shade's wide today. A fish under every tree.

---

## 4. `mq_cedar_4` — *Lamps on the Pool* · NEW (Señora Luz, Doc Barnaby, Hank Mudpaw; night)

`mq_cedar_4.offer` · REVISED (first bubble KEPT from `wc_senora_luz_a`; second NEW)
**Señora Luz:** Ride with me around the three lamp buoys tonight. I like company while I check them. ⟨kept⟩
**Señora Luz:** The pool has been restless. I'd like to see its edges with a friend.
`obj:` After 19:00, pass the 3 lamp buoys around the Marked Pool in order.  

`mq_cedar_4.t1.done` · NEW
**Señora Luz:** Two bright. One dark. The pool is not happy.

`mq_cedar_4.t2.brief` · NEW (Señora Luz)
**Señora Luz:** Doc keeps lamp oil at the marina. Would you bring me some? I don't leave the pool at night.
`obj:` Fetch lamp oil from Doc's marina.  

`mq_cedar_4.t2.done` · NEW (Doc Barnaby, on hail)
**Doc Barnaby:** Lamp oil? For Luz? Take the good can. And say the jug's still missing. Luz will want to know.
`obj:` After 19:00, refill the dark lamp buoy.  

`mq_cedar_4.t3.done` · KEPT (from `wc_senora_luz_a` done)
**Señora Luz:** All three bright. The pool is happy.

`mq_cedar_4.t4.brief` · KEPT (Hank's greeting and `wc_hank_mudpaw_a` offer)
**Hank Mudpaw:** Hmph. Evening.
**Hank Mudpaw:** Set a good line in the creek channels with liver and leave it an hour. Let's see if you've got the patience. I don't, these days.
`obj:` Hank's test: premium or heavy line · chicken liver · Creek channels · 60 active minutes, then check it.  

`mq_cedar_4.t4.done` · NEW (first two bubbles KEPT from `wc_hank_mudpaw_a` done)
**Hank Mudpaw:** Not bad. Not bad at all. ⟨kept⟩
**Hank Mudpaw:** *(he sniffs)* It's the wind. ⟨kept⟩
**Hank Mudpaw:** Cats used to bite thick in the pool. Now it's the channels and the stony side. Pool's walked off. Tell Luz.

`mq_cedar_4.progress` · NEW
**Señora Luz:** The pool will wait. So will I. I'm good at both.

`mq_cedar_4.ready` · NEW
**Señora Luz:** You're back. The lamps told me.

`mq_cedar_4.done` · NEW
**Señora Luz:** The lamps are lit, and Hank says the fish have moved toward the stones. Then my barrier should move with them.
**Señora Luz:** Tell Doc. Gently. He's fond of that old pool.

`mq_cedar_4.return` · NEW
**Señora Luz:** Lamps bright. The pool is calm tonight.

---

## 5. `mq_cedar_5` — *The Drifted Marker* · REVISED (chapter 2; `story_c2_*` lines kept)

`mq_cedar_5.offer` · REVISED (first bubble NEW; second KEPT from `story_c2_s1`)
**Doc Barnaby:** Maeve says the current's stronger, Hank says the fish moved, and Quill wrote a poem about my jug. A poem!
**Doc Barnaby:** The current took it, that's my guess. Follow the drift line, would you? Bot's got better eyes than my old gauges. ⟨kept⟩
`obj:` Follow the 3 drift buoys in order to find the blue jug.  

`story_c2_s2` progress · KEPT
**Bot:** [F] Current is setting toward the dam riprap. The next buoy is ahead. · [U] The water is quiet here. I will look for the next buoy.

`story_c2_s2` completion · KEPT
**Bot:** Blue jug located. It is wedged on the riprap, upright and pleased with itself.
`obj:` From the last drift buoy, help Bot bring the blue jug back off Dam riprap.  

`mq_cedar_5.t2.done` · NEW
**Bot:** Blue jug recovered. It is heavier than it looks. It has had an adventure.
**Bot:** The fish are where Hank said now. I think the jug should go there too.
`obj:` Set the blue jug at the new edge of the Marked Pool.  

`mq_cedar_5.t3.done` · NEW
**Bot:** Jug set. It bobs. It is a very good bobber.

`story_c2_s3` · KEPT lines (Doc, on hail after the jug is set) · REVISED `obj:` (task split)
**Doc Barnaby:** Ha! The old rascal. So the pool moved too. Fish follow the soft water, not my jug.
**Doc Barnaby:** Set a good line right where it sits now. Nightfall's best. If the cats bite there, I'll change my directions for good.
`obj:` Set a premium or heavy line in the Marked Pool and let it soak 60 active minutes, then check it.  

`story_c2_end` · KEPT *(turn in to Doc Barnaby)*
**Doc Barnaby:** That's it, that's the spot! I'll have a proper barrier and a sign up by morning. Calm water, marked edges, nobody near the spillway.
**Doc Barnaby:** Sparky made you something, too. Says it squeaks on purpose.
**Bot:** I am a duck now. I would like to try the chime.
**Doc Barnaby:** And Skipper, you've earned a trip north. My trailer's hitched. Captain Huckleberry's been hollering about his fishing for a week.
`reward:` Rubber Duck shell · Wave Chime · Marked Pool · Flathead travel · Book page *Cedar Creek*.

`mq_cedar_5.return` · KEPT (Doc's `after_ch2` greeting, `05 §4.2`)
**Doc Barnaby:** Marked Pool's busy. Folks say a Skipper found it. Wonder who.

---

## 6. Cedar side quests

### `sq_spillway_monster` — *Lullaby* · REVISED (was `wc_senora_luz_b`)

`sq_spillway_monster.offer` · KEPT (from `wc_senora_luz_b`)
**Señora Luz:** I sing to the big blue every night. I would love to see who I've been singing to.
`obj:` Record the Spillway Monster: heavy line, cut shad, the Marked Pool, 20:00–04:00.  

`sq_spillway_monster.t1.done` · NEW
**Señora Luz:** Oh. Oh, look at the size of you. *(starting to hum)* Stay a moment, Skipper?
`obj:` Stay anchored by the Marked Pool for 10 game minutes while Señora Luz sings.  

`sq_spillway_monster.done` · KEPT (from `wc_senora_luz_b` done)
**Señora Luz:** *(humming)* There you are, big one. Thank you, Skipper. Keep the old lamp glass.

### `sq_leviathan` — *Believe Me* · REVISED (was `wc_hank_mudpaw_b`)

`sq_leviathan.offer` · KEPT (Hank's Leviathan clue, `05 §6.2`, shown as the clue card; then `wc_hank_mudpaw_b` offer)
**Hank Mudpaw:** Catch the Leviathan. Then nobody can tell me I dreamed it.
`obj:` Cook Pecan-Smoked Shad (cut shad + chicken liver + pecan smoke chips).  
`obj:` Record the Channel Leviathan: Creek channels, 22:00–02:00, within 6 game hours after rain, Pecan-Smoked Shad.  

`sq_leviathan.progress` · NEW
**Hank Mudpaw:** Rain first. Then late. Then luck. Don't tell anyone I said luck.

`sq_leviathan.done` · KEPT (from `wc_hank_mudpaw_b` done)
**Hank Mudpaw:** *(long pause)* I'm not crying. Take my lantern. I won't need proof anymore.

### `sq_guardian` — *The Last Verse* · REVISED (was `wc_quill_b`)

`sq_guardian.offer` · KEPT (Quill's Guardian clue, `05 §6.2`; then `wc_quill_b` offer)
**Quill:** If you ever see the Guardian, tell me how it looked. Then I'll have my last verse.
`obj:` Witness the Whiskered Guardian in Southern basin at dusk (18:00–20:00).  

`sq_guardian.t2.brief` · NEW (Bot, inside the witness scene)
**Bot:** Shall I draw it? Quill will want the whiskers right.
`obj:` Sketch the Guardian's whiskers on the water for Quill.  

`sq_guardian.t2.done` · NEW
**Bot:** Drawn. The whiskers took the longest.

`sq_guardian.done` · KEPT (from `wc_quill_b` done)
**Quill:** *Its whiskers wrote the twilight on the water.* There. Finished. Keep this copy.

### `sq_kit` — *Badge Day* · REVISED (was `wc_kit_b`)

`sq_kit.offer` · KEPT (from `wc_kit_b`)
**Kit:** Last badge! I have to teach someone a whole fishing line. Set one on the flats with worms and let it soak an hour, then show me!
`obj:` Standard or better line · nightcrawlers · Upper lake flats · 60 active minutes, then check it while Kit watches.  

`sq_kit.t1.done` · NEW
**Kit:** You did every step! I'm a ranger! I'm a— *(splash)* …I tipped over.
`obj:` Lead Kit's paddleboat back to Caney Creek landing after it tips (again).  

`sq_kit.t2.wait` · NEW
**Kit:** Paddling! Paddling. Mostly bailing.

`sq_kit.done` · KEPT (from `wc_kit_b` done)
**Kit:** I'M A RANGER! You get my practice badge. You earned it too.

### `sq_patch` — *Treasure Tour* · REVISED (was `wc_patch_b`)

`sq_patch.offer` · REVISED (was: "Treasure hunt! Flooded shoreline, dam riprap, creek channels. Then come back and I'll tell you what I found.")
**Patch:** I found a treasure map in my box. It's in MY writing. Kitten me hid something and wrote riddles about it.
**Patch:** I don't remember a thing. Help me?
`obj:` Solve Patch's 3 treasure riddles around Cedar Creek.  

`sq_patch.t1.r1` · NEW (riddle 1, on the map)
**Patch:** First one says: *"Where the trees drop snacks."*

`sq_patch.t1.r1.hint1` · NEW
**Bot:** Snacks from trees. I think kitten Patch meant nuts.

`sq_patch.t1.r1.hint2` · NEW
**Bot:** Belle's pecan trees. I think it is Flooded shoreline.

`sq_patch.t1.r2` · NEW
**Patch:** Second: *"Where the grumpy one fishes."* Kitten me was rude.

`sq_patch.t1.r2.hint1` · NEW
**Bot:** Someone grumpy who fishes. Only at night, I think.

`sq_patch.t1.r2.hint2` · NEW
**Bot:** Hank fishes Creek channels. I think that is the place.

`sq_patch.t1.r3` · NEW
**Patch:** Last one: *"Where I live."* …Oh. Kitten me wasn't very good at hiding.

`sq_patch.t1.r3.hint1` · NEW
**Bot:** Where Patch lives. He is usually in Clear Creek coves.

`sq_patch.t1.hint3` · NEW (shared third hint, any riddle)
**Bot:** I have marked it on the chart. Kitten Patch will never know.
`obj:` Help Bot fish the treasure up from the last riddle spot.  

`sq_patch.t2.done` · NEW
**Bot:** Treasure recovered. It is a spoon. It is old. It has a very small name scratched on it.

`sq_patch.done` · KEPT (from `wc_patch_b` done)
**Patch:** Found it! My lucky spoon! …You keep it. You were luckier for me than it ever was.

---

## 7. Cedar befriend lines · NEW

*Each plays once, on the first hail after the cat's last task (`C0 §0.4`).*

`sparky.befriend` · REVISED (from `wc_sparky_b` done, was "HA! A fish came up! HA!" / "Sorry. Have a gear.") (Keepsake: Spare gear)
**Sparky:** Found a spare gear in that buoy! HA! *(much quieter)* Sorry. It was extra. Probably. Have a gear.

`dr_alder.befriend` · REVISED (from `wc_dr_alder_b` done, was "Twenty! Take my old notebook, every page has a fish and an aunt.") (Keepsake: Field notebook)
**Dr. Alder:** Take my old notebook. Every page has a fish and an aunt. Aunt Beatrix is on page four.
