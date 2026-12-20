"""Story scenes on screen: staging, the Star-Whale's return, vignettes, Settle In and dialogue.

One of the mixins that make up ``game.Session``; the methods run with the Session as
``self`` and share its attributes. ``Session.tick`` calls the ``_tick_*`` methods once a
frame, after input and the world step. Scene state lives in the save (``story.py``,
``quests.py``); this module only decides what is on screen and when (V1-34, V1-35, V1-37).
"""

from __future__ import annotations

from . import calendar, encounter, kitchen, soundscape, staging
from .dialogue import nearby_npc, open_conversation, record_hail
from .quests import scene_state
from .story import (due_scene, scene_conversation, settle_near, settle_progress, settle_spot,
                    settle_step_active, settle_tick)
from .ui import CREDITS_HOLD_S


class StoryMixin:
    """Session mixin: scene staging, the whale's return, vignettes, Settle In and dialogue."""

    def _tick_stage(self, dt: float) -> None:
        """Run the staging of the story scene, or the credits, on screen (V1-35)."""
        scene = None
        if self.ui.mode == "credits":
            scene = "credits"
        elif self.ui.mode == "dialogue" and self.conversation is not None:
            scene = self.conversation.node(self._npc_content).get("scene")
        stage_id = staging.stage_of(scene)
        clock = self.stage
        if self.ui.mode == "help" and clock is not None:
            pass  # Help pauses the staging, and returns to it
        elif stage_id is None and clock is not None and not clock.over and not clock.stage.hold \
                and self.ui.mode == "play":
            # A scene read before its staging is done: the rest plays out quickly, so the fog
            # thins and the view comes home instead of cutting.
            clock.t = min(clock.stage.duration, clock.t + dt * staging.RELEASE)
        elif stage_id is None:
            self.stage = None
        elif self.stage is None or self.stage.stage_id != stage_id:
            self.stage = staging.Clock(stage_id, repeat=scene in self._replays)
            # A staged story moment starts the lake's next piece; the Star-Whale brings its song.
            self.cue("whale_song" if stage_id == "story_c5_whale" else soundscape.MUSIC_CUE)
        elif self.focused:
            self.stage.t += dt
        reduced = bool(self.state.v2.get("settings", {}).get("reduced_motion", False))
        self._tick_vignette(dt)
        active = self.stage if self.stage is not None else self.whale_clock  # a scene's staging comes first
        self.ui.stage_fx = staging.sample(active, reduced=reduced)
        self.ui.stage_skip = self.stage_skippable()
        self.ui.credits_rise = staging.credits_rise(self.stage, reduced=reduced)
        self.state.stage_light = staging.light_overrides(active, reduced=reduced)
        self.ui.whale_return = self.stage is None and self.whale_clock is not None
        # A legendary's scene stills the lake under the haul (V1-37).
        self.state.encounter_still = encounter.water_still(self.ui, reduced=reduced)

    def _tick_whale(self, dt: float) -> None:
        """The Star-Whale comes back to a Skipper settled by the reflection on a clear night,
        after the finale (V1-37, `whale.py`)."""
        from . import whale
        if self.ui.mode != "play" or not self.focused or self.stage is not None:
            return  # menus, scenes and the book pause it
        clock = self.whale_clock
        if clock is None:
            self.whale_wait = self.whale_wait + dt if whale.can_return(self.state, self.world) else 0.0
            if self.whale_wait >= whale.WAIT_S:
                self.whale_clock = staging.Clock("whale_return", repeat=True)
                self.cue("whale_song")
                self.whale_wait, self._whale_recorded = 0.0, False
            return
        still = whale.settled(self.state, self.world)
        before = clock.t
        clock.t += dt * (1.0 if still else staging.RELEASE)  # moving off lets it sink early
        if not self._whale_recorded and before < whale.RISEN_S <= clock.t and still:
            self._whale_recorded = whale.record(self.state, self.world) or True
            self.save()
        if clock.over:
            self.whale_clock = None

    def _skip_whale(self) -> None:
        """Esc (B) skips a returning whale to its end; it has been seen, so it is recorded."""
        from . import whale
        if not self._whale_recorded and whale.settled(self.state, self.world):
            self._whale_recorded = whale.record(self.state, self.world) or True
            self.save()
        self.whale_clock = None

    def _tick_vignette(self, dt: float) -> None:
        """The card beside a story moment's bubble: the book, the collar, the knot (V1-35)."""
        from .vignettes import vignette_for
        found = None
        if self.ui.mode == "dialogue" and self.conversation is not None:
            found = vignette_for(self.conversation.node(self._npc_content), self.conversation, self.state)
        current = self.ui.vignette
        if found is None:
            if self.ui.mode != "help":
                self.ui.vignette = None
        elif current is None or current["kind"] != found[0]:
            self.ui.vignette = {"kind": found[0], "detail": found[1], "t": 0.0}
        else:
            current["detail"] = found[1]  # the highlighted knot follows the selection
            if self.focused:
                current["t"] += dt

    def stage_skippable(self) -> bool:
        """Whether Esc (B) may skip the rest of the current staging (V1-35).

        Returns:
            True while a scene replayed from the save (its clock's ``repeat``) still has
            staging left; False with no staging or on a first viewing. A returning whale is
            skipped separately. Pure query.
        """
        clock = self.stage
        return clock is not None and clock.repeat and clock.t < clock.stage.duration

    def _skip_stage(self, keys) -> bool:
        """Esc (B) skips a replayed scene's staging to its last frame; reading keys still read."""
        if "esc" not in keys.pressed or not self.stage_skippable():
            return False
        self.stage.t = self.stage.stage.duration
        return True

    def _play_due_scene(self) -> None:
        """A story scene whose moment has come plays as soon as the Skipper is free (V1-34).
        After the ending, the credits roll once; a game quit during them rolls them again."""
        if self.ui.mode != "play" or self.conversation is not None or not self.focused:
            return
        scene_id = due_scene(self.state, self._npc_content)
        if scene_id is not None:
            self._show_conversation(scene_conversation(self.state, self._npc_content, scene_id))
        elif scene_state(self.state, "credits") == "pending":
            self.ui.settling = False
            self.ui.credits_s = 0.0
            self.ui.mode = "credits"

    def _credits_keys(self, keys, dt: float) -> None:
        """The credits hold for a few seconds before a key returns to play (V1-35 stages the roll)."""
        if self.focused:
            self.ui.credits_s += dt
        if self.ui.credits_s < CREDITS_HOLD_S:
            return
        if keys.pressed or getattr(keys, "mouse_click", None) is not None:
            self.state.set_scene_status("credits", "done")
            self.ui.mode = "play"  # play resumes at the landing (05 §3)
            self.save()

    def _tick_settle(self, dt: float) -> None:
        """Settle In (02 §13.5): real seconds of stillness add up near the calm reflection; moving
        pauses them and nothing resets them. Weather and needs don't interrupt."""
        state, ui = self.state, self.ui
        active = settle_step_active(state, self._npc_content)
        spot = active and settle_spot(state, self.world)
        if not active:
            ui.settling, ui.settle_prompt = False, ""
            return
        from .botidentity import name as bot_name
        settle = settle_progress(state)
        if ui.settling and ui.mode == "play" and self.focused:
            still = spot and abs(state.speed) < 0.1
            for line in settle_tick(state, self.world, dt, still=still):
                state.toast(f"{bot_name(state)}: {line}")
            if settle["cues"] >= 3:
                ui.settling = False
        if ui.settling:
            near = settle_near(state, self.world)
            ui.settle_prompt = (("Watching together" if near else "Watching together, paused. Come back to the reflection.")
                                if settle["together"] else
                                "Settling in. Keep still." if spot else "Settling in, paused. Anchor by the reflection.")
            ui.settle_prompt += f"  ({settle['cues']} of 3)  {{key}} Stop"
        else:
            ui.settle_prompt = "{key}  Settle in" if spot else ""

    def _tick_place(self, dt: float) -> None:
        """B4's place prompt, B1's "Release here" and B9's slow limit, refreshed a few times a second
        (they walk the open quests)."""
        self._place_s = getattr(self, "_place_s", 0.0) - dt
        if self._place_s > 0.0:
            return
        self._place_s = 0.25
        from .handoff import release_here
        from .placing import prompt, spot
        self.ui.place_prompt = prompt(spot(self.state, self.world, self._npc_content))
        self.ui.release_here = release_here(self.state, self.world, self._npc_content)
        from .quests import slow_cap
        self.state.slow_cap = slow_cap(self.state, self._npc_content)  # B9: the tortoise and Assist
        from .barks import gathering_early
        gathering_early(self.state, self.world, self._npc_content)  # B13: at the landing too soon

    def _tick_moving(self, dt: float) -> None:
        """C2: the moving neighbor's run goes on while the lake is in play, and holds otherwise."""
        from . import moving
        moving.tick(self.state, self.world, self._npc_content, dt if self.ui.mode == "play" else 0.0)

    def _tick_sketch(self, dt: float) -> None:
        """C1: the drawing runs on and the subjects are checked at 2 Hz while the lake is in play;
        a call the scheduler wants (an open sound task's, the drum's) plays as a cue."""
        from . import sketches
        for kind in sketches.tick(self.state, self.world, self._npc_content, dt,
                                  playing=self.ui.mode == "play"):
            self.cue(kind)

    def _tick_riddles(self, dt: float) -> None:
        """C3: riddles are told and found, and the quiet clock runs, while the lake is in play."""
        if self.ui.mode == "play":
            from . import riddles
            riddles.tick(self.state, self.world, self._npc_content, dt)

    def _open_show(self, npc_id: str) -> None:
        """B1: the picker of livewell fish the cat would look at."""
        from .handoff import matching, show_task
        found = show_task(self.state, self._npc_content, npc_id)
        rows = matching(self.state, found[1]) if found is not None else []
        if not rows:
            from .barks import say
            say(self.state, "bark.show.none", direct=True)
            return
        self.ui.show_npc, self.ui.show_rows, self.ui.show_i = npc_id, rows, 0
        self.ui.mode = "show_fish"

    def _show_keys(self, keys, dt) -> None:
        if self._menu_selected(keys) or "c" in keys.pressed:
            self._show_pick()
            return
        self._list_keys(keys, dt, "show_i", len(self.ui.show_rows), "i")

    def _show_pick(self) -> None:
        """Show the chosen fish; the cat's lines for it follow at once."""
        from .handoff import show
        ui = self.ui
        ui.mode = "play"
        if not ui.show_rows:
            return
        index = ui.show_rows[ui.show_i % len(ui.show_rows)]
        npc = nearby_npc(self.state)
        if show(self.state, self._npc_content, ui.show_npc, index):
            self.save()
            if npc is not None and npc.id == ui.show_npc:
                conversation = open_conversation(npc, self.state, self._npc_content, world=self.world)
                if conversation is not None:
                    self._show_conversation(conversation)

    def _release_here(self) -> None:
        """B1: the livewell's "Release here" lets the chosen fish go for an open release task."""
        from .handoff import release
        if release(self.state, self.world, self._npc_content, self.ui.well_i):
            self.ui.well_i = max(0, min(self.ui.well_i, len(self.state.well) - 1))
            self.save()

    def _place(self) -> bool:
        """The hail key at a place mark (B4): set the satchel item if its window is open."""
        from .placing import act
        before = dict(self.state.v2.get("placed") or {})
        if not act(self.state, self.world, self._npc_content):
            return False
        self._place_s = 0.0
        if self.state.v2.get("placed") != before:
            self.save()
        return True

    def _settling_here(self) -> bool:
        """Settling in by the reflection, where needs and naps wait (02 §13.5). A settle paused
        elsewhere holds nothing off."""
        return self.ui.settling and settle_near(self.state, self.world)

    def _toggle_settle(self) -> bool:
        """The hail key settles in (or stops) while no cat is in range. Progress is kept."""
        if not settle_step_active(self.state, self._npc_content):
            return False
        if self.ui.settling:
            self.ui.settling = False
            return True
        if not settle_spot(self.state, self.world):
            return False
        self.ui.settling = True
        self.state.toast("Settling in. Measure nothing.")
        return True

    def _show_conversation(self, conversation) -> None:
        self.conversation = conversation
        self.ui.conversation = conversation
        self.ui.dialogue_from = self.ui.mode
        self.ui.mode = "dialogue"
        self.ui.dialogue_s = self.ui.dialogue_line_s = 0.0  # the portrait starts from rest

    def _hail(self):
        npc = nearby_npc(self.state)
        if npc is None:
            return
        self.cue("horn")  # the hail horn (V1-38)
        # The hail is an event first, so a talk_to step can make its quest ready.
        self.state.stove_offer = False
        first = record_hail(self.state, self.world, npc)
        # B13: a gathering's host hailed with no dish aboard offers the stove once the talk closes.
        self._stove_after, self.state.stove_offer = self.state.stove_offer, False
        cookout_chat = calendar.chat(self.state, self.world, npc.id, self._npc_content)
        if kitchen.teach(self.state, npc.id) or cookout_chat:
            self.save()
        conversation = open_conversation(npc, self.state, self._npc_content, first=first, world=self.world)
        if conversation is None:
            # A cat with nothing to say yet (no quest on offer, no greeting) waves.
            if not cookout_chat:
                self.state.toast(f"{npc.name} waves hello.")
            self._offer_stove()
            return
        self._show_conversation(conversation)

    def _offer_stove(self) -> None:
        """B13: the host's stove, for a gathering brought nothing to: the kitchen opens."""
        if getattr(self, "_stove_after", False):
            self._stove_after = False
            self._open_kitchen()

    def _close_dialogue(self):
        npc = getattr(self.conversation, "npc_id", None)
        self.conversation = None
        self.ui.conversation = None
        self.ui.mode = self.ui.dialogue_from
        self._offer_stove()
        # Issue #156: Bot explains time scaling once Grandmother's first
        # conversation has actually closed, never over it.
        if npc == "grandmother_whiskers":
            self._explain_time_scale()

    def _explain_time_scale(self):
        """Bot's one-time explanation of the time-scale key, in his own voice."""
        if self.state.time_tip_given():
            return
        self.state.mark_time_tip()
        from .gamepad import normalize_key_bindings
        saved = self.state.v2.get("settings", {})
        bindings = normalize_key_bindings(saved.get("key_bindings") if isinstance(saved, dict) else None)
        key = bindings.get("time_scale", "t").upper()
        self.state.toast(f"Bot: Anchor, then press {key} to let time run faster.")
        self.save()

    def _dialogue_keys(self, keys, dt):
        chat = self.conversation
        # The portrait's clocks (portraitmotion) run while the box is open.
        self.ui.dialogue_s += dt
        self.ui.dialogue_line_s += dt
        if self._skip_stage(keys):
            return
        if "esc" in keys.pressed and not (chat is not None and chat.in_scene(self._npc_content)):
            # A story scene is read through; closing the game mid-scene replays it (V1-34).
            self._close_dialogue()
            return
        if "h" in keys.pressed:
            self._open_help("dialogue")
            return
        if chat is None:
            self._close_dialogue()
            return
        node = chat.node(self._npc_content)
        choices = node.get('choices', [])
        if choices:
            if keys.tap("up", dt):
                chat.selected = (chat.selected - 1) % len(choices)
            if keys.tap("down", dt):
                chat.selected = (chat.selected + 1) % len(choices)
        select = self._menu_selected(keys) or "c" in keys.pressed
        for i in range(len(choices)):
            if str(i + 1) in keys.pressed:
                chat.selected = i
                select = True
                break
        if select:
            line = (chat.npc_id, chat.node_id)
            more = chat.advance(self.state, self._npc_content)
            if (chat.npc_id, chat.node_id) != line:
                self.ui.dialogue_line_s = 0.0  # a new line: the speaker talks it with a fresh bounce
            if chat.finished_scene:
                chat.finished_scene = False
                self.save()  # A scene's effects and claim are written together (06 §3.3).
            elif choices:
                # A quest choice must be durable before the journal can be reopened.
                self.save()
            if not more:
                self._close_dialogue()
                if chat.trip:
                    self._free_trip(chat.trip)
                if chat.show:
                    self._open_show(chat.npc_id)
