"""The Session: one player's game, ticked once per frame. Headless callers use Session.tick.

``Session`` holds the save, the lake and the UI state, and turns each frame's input into
menu changes and simulation time. Its screens are split across mixins, one module each
(``session*.py``): story and dialogue, sound and captions, the book, pointer input, saves,
play keys, travel, lines and hauls, shop and kitchen, settings, and the Skipper creator.
This module keeps the frame order (``tick``), the world step (``_simulate``), the save and
the per-screen dispatch (``_keys``). The windowed loop that drives it is ``runloop.run``.
"""

from __future__ import annotations

from pathlib import Path
import time

from . import calendar, comfort, mouselook, saveslots
from .bot import tick as tick_bot
from .content import load_content
from .dialogue import nearby_npc
from .gamepad import session_input
from .guardian import maybe_start_sighting, pause_sighting_clock
from .npcs import active_npcs, schedule_key
from .quests import QuestManager, autostart_story
from .sessioninput import DRIVING, DRIVING_KEYS, Keys, MenuKeys, NAVIGATION_KEYS
from .sim import State
from .ui import UIState
from .world import World
from .sessionbook import BookMixin
from .sessionhaul import HaulMixin
from .sessionplay import PlayMixin
from .sessionpointer import PointerMixin
from .sessionrewards import RewardsMixin
from .sessionsaves import SavesMixin
from .sessionsettings import SettingsMixin
from .sessionshop import ShopMixin
from .sessionskipper import SkipperMixin
from .sessionsound import SoundMixin
from .sessionstory import StoryMixin
from .sessiontravel import TravelMixin

# Modes that actually draw toasts (ui.py). The timer pauses in every other
# mode so a menu cannot eat a notice the player never saw (issue #155).
TOAST_VISIBLE_MODES = {"play", "title", "saves", "dialogue"}


class Session(StoryMixin,
              SoundMixin,
              BookMixin,
              PointerMixin,
              SavesMixin,
              PlayMixin,
              TravelMixin,
              HaulMixin,
              ShopMixin,
              SettingsMixin,
              RewardsMixin,
              SkipperMixin):
    """One player's game: the save, the lake, the UI state and every screen's input handling.

    ``run`` drives a Session once per window frame; headless callers (tests, ``pacing``,
    ``expansionchecks``, ``boatchecks``, ``bot``) drive it the same way with ``Keys``. Each
    ``tick`` turns one frame of input into menu changes and, while the world is running,
    simulation time. The caller then renders ``state``, ``ui`` and the camera, plays
    ``sound`` and ``cues``, and reports mixer output back through ``hear_ambient``.

    Public attributes the caller reads or sets:
        world: The current lake's ``World``. Replaced by ``arrive``, a save-slot load, a new
            game or a Devmode reset; compare by identity to notice a lake swap.
        state: The simulation ``State`` bound to ``world``. Replaced on Continue (outside
            Devmode), a slot load, a new game or a Devmode reset, so never cache it across
            ticks.
        ui: The ``UIState`` the UI draws; ``ui.mode`` names the screen that owns input.
            A slot load replaces it too.
        sound: One SFX kind from the last tick, or None. Set at the start of every tick, so
            it exists only once the first tick has run.
        cues: Music, calendar and other bus cues from the last tick (V1-38). Reset at the
            start of every tick.
        quit: Set when the player quits (saving first, unless on a title with no save) or
            the window closes during a load; the caller stops ticking.
        focused: Whether the last tick's input had window focus. The world, scenes and
            timers hold while it is False.
        defer_travel: When True, an accepted trip only sets ``pending_lake``; the run loop
            builds the World and calls ``arrive``. False (the default) travels synchronously.
        pending_lake: Lake id of a queued, not yet committed trip, or None.
        dev_mode: The Devmode overlay, or None. Settings and ``--dev`` turn it on; while it is
            set, ``save`` never writes. See ``set_dev_mode``.

    Invariants:
        Not thread-safe. Every method runs on the thread that ticks the Session; a worker
        thread may build a ``World`` for ``arrive`` but never touches the Session.
        ``state`` is always bound to ``world``. Game time advances only while
        ``world_running()``; menus, lost focus and scenes pause it (the pause-world rule).
    """

    def __init__(self, world: World, save_path: Path, state: State, has_save: bool, *,
                 dev=False, legacy_path=None):
        """Create a gameplay session with optional unsaved playtest controls.

        Args:
            world: Authored lake world bound to ``state``.
            save_path: Original main-save file; its parent also roots named slots.
            state: Loaded or newly-created simulation state.
            has_save: Whether a persistent save was loaded.
            dev: Start with Devmode on (the ``--dev`` flag). Settings can turn it on or off later.
            legacy_path: Install-era save searched at startup, or None when an
                explicit ``--save`` path bypassed it. Kept so renaming the main
                save can retire the stale legacy copy instead of re-importing it.

        Returns:
            None.
        """
        self.world = world
        self.default_save_path = Path(save_path)
        self.slots_dir = saveslots.slot_root(self.default_save_path)
        self.save_path = self.default_save_path
        self._detached_from_save = False  # set by a Devmode reset; see ``save``
        self.legacy_path = Path(legacy_path) if legacy_path is not None else None
        self.state = state
        self._init_rewards()  # this computer's beta rewards, shared by every save (rewards.py)
        self.dev_mode = None
        if dev:
            from .devmode import DevMode
            self.dev_mode = DevMode(self)
        # Offline catch-up ends when this process opens the title screen. Time
        # spent reading there must not be added when Continue is selected.
        self._continue_catchup_at = time.time()
        self._title_catchup_pending = bool(has_save)
        self.focused = True
        self.ui = UIState(has_save=has_save)
        self.ui.dev_enabled = self.dev_mode is not None
        self.quit = False
        self._menu_held: set[str] = set()
        self._pointer_activate = False
        self._input_repeat: dict[str, float] = {}
        self._npc_content = load_content()
        self.quest_manager = QuestManager(self._npc_content)
        autostart_story(self.state, self._npc_content)  # a story step starts once its chapter is open (V1-34)
        self._attach_quest_manager()
        self.conversation = None
        self.ui.dialogue_content = self._npc_content
        self._npc_key = None
        self._refresh_npcs()
        self.stage = None  # the story staging under way (V1-35)
        self.whale_clock = None  # the Star-Whale's return under way (V1-37)
        self.cues: list[str] = []  # sounds this tick beyond `sound` (V1-38)
        self._heard_hour = None
        self._heard_days: dict = {}
        self.whale_wait = 0.0
        self._whale_recorded = False
        self._replays = self._saved_pending()
        self._skipper_hint_shown = False  # the Continue toast nudging an uncreated Skipper: once a session
        # Mouse look (mouselook.py): the view's turn from the heading and the level pitch, in
        # radians. Runtime only and never saved, so every session starts with the view centred.
        self.look_yaw = 0.0
        self.look_pitch = 0.0
        self._look_rest = mouselook.REST_S  # seconds since the pointer last turned the view
        # Windowed play sets this so a trip only records pending_lake. The run loop then builds
        # the World on a worker thread and the renderer on the GL thread, behind the travel card
        # (_enter_lake). Headless callers (tests, expansion checks) keep travel synchronous.
        self.defer_travel = False
        self.pending_lake: str | None = None

    def _saved_pending(self) -> set:
        """Scenes (and the credits) left pending in the save: they replay, and can be skipped."""
        story = self.state.v2.get("story", {}) if isinstance(self.state.v2, dict) else {}
        states = story.get("scene_states", {}) if isinstance(story, dict) else {}
        return {sid for sid, st in states.items() if st == "pending"} if isinstance(states, dict) else set()

    def cue(self, kind: str) -> None:
        """Queue a sound for this tick on its own bus, alongside ``sound`` (V1-38).

        Args:
            kind: A ``soundscape`` sound kind, or ``soundscape.MUSIC_CUE`` to start the
                lake's next piece.

        Returns:
            None.

        Side effects:
            Appends to ``cues``, which the caller plays and captions after ``tick``. Only
            meaningful while a tick runs: the next ``tick`` clears ``cues`` first, so a cue
            queued between ticks is dropped.
        """
        self.cues.append(kind)

    def tick(self, keys, dt: float) -> None:
        """Advance one input frame: route input to the current screen, then run the world.

        Args:
            keys: Platform or headless input object for this frame (``Keys`` or the
                platform's input). When Devmode consumes the frame it may clear this
                input, including the source's wheel remainder.
            dt: Elapsed real time in seconds. The caller clamps it (``run`` caps it at
                0.25 s); game time advances by ``dt`` times the time scale, and only while
                ``world_running()``.

        Returns:
            None.

        Side effects:
            Resets ``sound`` and ``cues`` and refills them for this frame. Updates ``ui``,
            ``state`` and displayed pointer focus; menu pointer edges are consumed before
            native activation, and Devmode may consume all input. A quit request saves
            (except on a title screen with no save) and sets ``quit``. A trip queued this
            frame (``pending_lake``) skips the world step and the per-frame ``_tick_*``
            helpers, so the departing lake's clock, scenes and whale do not run on; mouse
            look and book memory still run first. May save on screen changes, scene
            milestones and comfort prompts.
        """
        self.sound = None
        self.cues = []
        self.ui.dev_enabled = self.dev_mode is not None
        self.ui.input_device = getattr(keys, "device", self.ui.input_device)
        settings = self.state.v2.get("settings", {}) if isinstance(self.state.v2, dict) else {}
        input_source = keys
        keys = session_input(keys, settings.get("key_bindings"), self._input_repeat)
        self.focused = bool(getattr(keys, "focused", True))
        if keys.quit:
            if self.ui.mode != "title" or self.ui.has_save:
                self.save()
            self.quit = True
            return
        if self.dev_mode is not None:
            physical_pressed = getattr(keys, "physical_keyboard_pressed",
                                       getattr(keys, "keyboard_pressed", keys.pressed))
            consumed = self.dev_mode.handle(set(physical_pressed), set(keys.pressed))
            if consumed:
                # The overlay owns all input for this frame, including the key that closes it.
                keys.pressed.clear()
                keys.held.clear()
                # Settings key capture reads physical metadata as well as action sets.
                for name in ("physical_keyboard_pressed", "physical_keyboard_press_order"):
                    physical = getattr(keys, name, None)
                    if hasattr(physical, "clear"):
                        physical.clear()
                keys.mouse_click = None
                keys.mouse_wheel = 0
                keys.mouse_moved = False
                keys.mouse_delta = (0.0, 0.0)
                # The fractional wheel remainder belongs to SDL's input, not its action wrapper.
                wheel_remainder = getattr(input_source, "mouse_wheel_remainder", None)
                if wheel_remainder is not None:
                    input_source.mouse_wheel_remainder = 0.0
            if self.dev_mode.skip_world_tick:
                return
        self._apply_rewards()  # a reward boat reaches whichever save is loaded
        self._book_presentation(dt)
        driving_presses = keys.pressed & DRIVING_KEYS if self.ui.mode in DRIVING else set()
        self._menu_held.intersection_update(keys.held)
        if self.ui.mode in DRIVING:
            self._menu_held.difference_update(keys.pressed)
        else:
            self._menu_held.update(keys.held & NAVIGATION_KEYS)
        self._refresh_npcs()
        previous_page = (self.ui.mode, self.ui.journal_page, self.ui.book_entry_i)
        pointer_used = (getattr(keys, "mouse_click", None) is not None
                        or bool(getattr(keys, "mouse_wheel", 0)))
        self._keys(keys, dt)
        self._tick_look(keys, dt)
        self.state.hauling = self.ui.mode == "haul"
        current_page = (self.ui.mode, self.ui.journal_page, self.ui.book_entry_i)
        if (current_page != previous_page or keys.pressed
                or pointer_used):
            self._remember_book_page()
        if self.pending_lake is not None:
            # The trip is queued: the departing lake must not run on for the rest of this frame
            # (its clock, scenes and whale), as a synchronous trip never let it.
            return
        self._simulate(keys, dt, driving_presses)
        self._tick_settle(dt)
        self._tick_place(dt)
        self._tick_moving(dt)
        self._tick_riddles(dt)
        self._tick_sketch(dt)
        self._play_due_scene()
        self._tick_whale(dt)
        self._tick_stage(dt)
        self._tick_soundscape()
        self._tick_caption(dt)

    def _refresh_npcs(self):
        key = (id(self.state),) + schedule_key(self.state, self.world, self._npc_content)
        if key != self._npc_key:
            self.state.npcs = active_npcs(self.state, self.world, self._npc_content)
            self._npc_key = key

    @property
    def dev(self) -> bool:
        """Whether Devmode is on now, from the ``--dev`` launch flag or the Settings toggle.

        Returns:
            True while ``dev_mode`` is attached; saves and save-slot edits are read-only then.
        """
        return self.dev_mode is not None

    def set_dev_mode(self, enabled: bool) -> None:
        """Turn Devmode on or off in place; the simulation state is never replaced.

        Args:
            enabled: True to attach a closed Devmode panel; False to detach it.

        Returns:
            None.

        Side effects:
            Turning it on pauses saves. Turning it off makes ``save`` write the current
            in-memory state again, including any cheats applied while Devmode was on, so
            play continues from exactly where it stood. Persisted settings are untouched:
            the toggle is session state and never reaches the save's ``v2`` data, so a
            normal launch starts with Devmode off unless ``--dev`` is given.
        """
        if enabled == self.dev:
            return
        from .devmode import DevMode
        self.dev_mode = DevMode(self) if enabled else None
        self.ui.dev_enabled = enabled

    def save(self) -> None:
        """Persist the active game, not Devmode or an unsaved browser preview.

        Safe at any point between or inside ticks; the run loop also saves every 45 s of
        wall time outside an unsaved title screen, and on quit.

        Returns:
            None.

        Side effects:
            Writes ``state`` to ``save_path`` (an atomic temp-file replace) unless Devmode
            is enabled, after a Devmode reset has detached the session from its save file, or
            a pre-game screen (the save browser, the mode chooser, the new-morning Skipper
            creator, or help opened from the title) is showing a bootstrap state with no
            existing active save; that also keeps a just-deleted active save from coming back.
            An offline catch-up still pending from the title screen is applied
            first, measured to when the title opened, so time spent there never counts.
            Refreshes the lake's NPC roster and sets ``ui.has_save``.

        Raises:
            OSError: The save file could not be written.
        """
        ui = self.ui
        pre_game = (ui.mode in {"saves", "new_mode"}
                    or (ui.mode == "skipper" and ui.skipper_origin == "new")
                    or (ui.mode == "help" and ui.help_from == "title"))
        if (self.dev_mode is not None or self._detached_from_save
                or (pre_game and not ui.has_save)):
            return
        if self._title_catchup_pending and self.ui.has_save:
            self.state.catch_up(now=self._continue_catchup_at)
            self._title_catchup_pending = False
        self._refresh_npcs()
        self.state.save(self.save_path)
        self.ui.has_save = True

    def _attach_quest_manager(self) -> None:
        self.state._quest_event_handler = self.quest_manager.handle_event

    def world_running(self) -> bool:
        """Whether game time may advance now: the window is focused and the player is in play.

        Returns:
            True only in ``play`` mode with focus. Every menu, scene, the map and the book
            pause the world (the pause-world rule). Pure query.
        """
        return self.focused and self.ui.mode == "play"

    def advance_bulk(self, game_minutes: int) -> tuple[int, int]:
        """Advance online world time in one step, for actions such as a catnap or Devmode.

        Args:
            game_minutes: Whole game minutes to advance; a non-negative ``int``.

        Returns:
            ``(hooked, spoiled)``: fish hooked and catches spoiled during the advance, or
            ``(0, 0)`` with no time passing when ``world_running()`` is False.

        Side effects:
            Advances ``state`` (needs, plans, spoilage toast) and emits the
            ``anchor.sample`` quest event and calendar ticks for the span, as a frame of
            play would.

        Raises:
            ValueError: ``game_minutes`` is not a non-negative int. Checked only while
                ``world_running()``; a paused call returns ``(0, 0)`` before validating.
        """
        if not self.world_running():
            return 0, 0
        before = self.state.game_minutes
        result = self.state.advance_bulk(game_minutes)
        self._record_world_advance(before)
        return result

    def _record_world_advance(self, before: float) -> None:
        state = self.state
        elapsed = max(0.0, state.game_minutes - before)
        zone = self.world.zone_at(state.x, state.z)
        state.emit_quest_event({
            "type": "anchor.sample",
            "lake_id": self.world.id,
            "zone_id": f"{self.world.id}:{zone}",
            "game_minute": state.game_minutes,
            "elapsed_game_minutes": elapsed,
            "anchored": state.anchored,
            "engine_idle": (not state.sail_raised and abs(state.throttle) <= 0.01
                            and abs(state.throttle_setting) <= 0.01
                            # Issue #153: a fuelled engine idling in neutral is
                            # not "at rest" until it is switched off.
                            and (not state.boat.fuelled or not state.engine_on)),
            # For wait_weather and area checks (V1-31). A long advance can cross forecast changes.
            "weather": calendar.weather_at(state),
            "weather_spans": calendar.weather_spans(state, before, state.game_minutes),
            "x": state.x, "z": state.z,
        })
        calendar.active_tick(state, before)
        self._refresh_npcs()

    def _simulate(self, keys, dt: float, driving_presses=()):
        mode = self.ui.mode
        state = self.state
        if self.world_running():
            if comfort.doze_due(state.v2) and not self._settling_here():
                self._start_catnap(forced=True)
                return
            comfort.active_time(state.v2, dt)
            # A held menu direction must be released before it drives or looks
            # around, even when Enter/Esc closes the menu in this same tick.
            driving_pressed = set(driving_presses)
            driving_held = set(keys.held)
            # The controller D-pad is navigation only. The left stick supplies
            # W/S/A/D equivalents for throttle and steering while playing.
            pad_navigation = (set(getattr(keys, "gamepad_held", ()))
                              | set(getattr(keys, "gamepad_pressed", ())))
            keyboard_navigation = (set(getattr(keys, "keyboard_held", ()))
                                   | set(getattr(keys, "keyboard_pressed", ())))
            for name in ("up", "down", "left", "right"):
                if name in pad_navigation and name not in keyboard_navigation:
                    driving_held.discard(name)
                    driving_pressed.discard(name)
            driving_keys = Keys(
                pressed=driving_pressed - self._menu_held,
                held=driving_held - self._menu_held,
                focused=self.focused,
            )
            state.drive(dt,_throttle(driving_keys,mode),_steer(driving_keys,mode),self.world,
                        idle=bool((driving_keys.held | keys.pressed) & {"shift","rshift"}),
                        player_controlled=True)
            sound = tick_bot(state, self.world, dt)
            if sound:
                self.sound = sound
            look = 0.0
            if "up" in driving_keys.held:
                look += 1.0
            if "down" in driving_keys.held:
                look -= 1.0
            state.look = max(mouselook.KEY_LOOK_MIN,
                             min(mouselook.KEY_LOOK_MAX, state.look + look * 0.55 * dt))
            hooked_before = state.hooked_total
            game_minute_before = state.game_minutes
            state.advance(dt, frozen=False)
            maybe_start_sighting(state, self.world, mode)
            self._record_world_advance(game_minute_before)
            if state.hooked_total > hooked_before:
                self.sound = "bite"
            self._react_to_nearby_npc()
            if self._speaker_left():
                self._close_dialogue()
        else:
            pause_sighting_clock(state)
            self._refresh_npcs()
            if self._speaker_left():
                self._close_dialogue()
        if self.world_running() and not self._settling_here():  # needs never interrupt Settle In (02 §13.5)
            if comfort.doze_due(state.v2):
                self._start_catnap(forced=True)
            else:
                kind = comfort.next_prompt(state.v2)
                if kind:
                    self.ui.needs_kind = kind
                    self.ui.comfort_i = 0
                    self.ui.mode = "needs"
                    self.save()
        if self.ui.mode in TOAST_VISIBLE_MODES:
            state.tick_toasts(dt)

    def _speaker_left(self) -> bool:
        """A cat who has left ends the conversation. A story scene is read through wherever its
        speaker is; Bot, who speaks some, is never on the lake's roster (V1-34)."""
        chat = self.conversation
        return (chat is not None and not chat.in_scene(self._npc_content)
                and not any(n.id == chat.npc_id for n in self.state.npcs))

    def _react_to_nearby_npc(self):
        npc = nearby_npc(self.state)
        if npc is None:
            return
        note = f"Bot: His brass ears turn toward {npc.name}."
        if self.state.narrative.record_bot_reaction(f"npc:{npc.id}", note):
            self.state.toast(note)

    def _keys(self, keys, dt: float):
        mode = self.ui.mode
        if mode not in DRIVING:
            keys = MenuKeys(keys)
        self._pointer_activate = False
        if self._route_pointer(keys):
            return
        # The name-entry surfaces and the reward code own input, not the mute/throttle shortcuts.
        typing = ((mode == "skipper" and (self.ui.skipper_typing or self.ui.skipper_keyboard))
                  or (mode == "saves" and self.ui.slot_renaming)
                  or (mode == "settings" and self.ui.settings_page == "rewards"))
        if mode!="title" and not typing and keys.held & {"shift","rshift"}:
            self.state.throttle_setting = 0.0
            self.state.throttle = 0.0
        if "m" in keys.pressed and mode != "title" and not typing:
            self.state.muted = not self.state.muted
        if mode == "title":
            self._title_keys(keys, dt)
        elif mode == "saves":
            self._saves_keys(keys, dt)
        elif mode in {"new_mode", "needs"}:
            self._comfort_keys(keys, dt)
        elif mode == "catnap":
            if self.focused:
                self.ui.nap_timer = max(0.0, self.ui.nap_timer - dt)
                if keys.pressed or getattr(keys, "mouse_click", None) or not self.ui.nap_timer:
                    self.ui.mode = "play"
        elif mode in {"kitchen", "cook_confirm", "cooking"}:
            self._kitchen_keys(keys, dt)
        elif mode == "play":
            self._play_keys(keys)
        elif mode == "dialogue":
            self._dialogue_keys(keys, dt)
        elif mode == "shop":
            self._shop_keys(keys, dt)
        elif mode == "setbait":
            self._set_keys(keys, dt)
        elif mode == "check":
            self._check_keys(keys, dt)
        elif mode == "haul":
            self._haul_keys(keys, dt)
        elif mode == "journal":
            self._journal_keys(keys, dt)
        elif mode == "show_fish":
            self._show_keys(keys, dt)
        elif mode == "deduce":
            self._deduce_keys(keys, dt)
        elif mode == "well":
            if "f" in keys.pressed and self.ui.release_here:
                self._release_here()
            elif self._menu_selected(keys) or "t" in keys.pressed:
                if self.state.toggle_treasured(self.ui.well_i) is None:
                    self.save()
            else:
                n = max(1, len(self.state.well))
                self._list_keys(keys, dt, "well_i", n, "i")
        elif mode == "map":
            if "tab" in keys.pressed or "esc" in keys.pressed:
                self.ui.mode = "play"
            elif "c" in keys.pressed:
                self._hail()
            elif "space" in keys.pressed:
                self._anchor()
            elif "q" in keys.pressed:
                self._sail()
            elif "v" in keys.pressed:
                self._engine()
            elif "r" in keys.pressed:
                self._map_tow()
            elif "b" in keys.pressed:
                self._bot()
        elif mode == "pause":
            self._pause_keys(keys, dt)
        elif mode == "credits":
            self._credits_keys(keys, dt)
        elif mode == "settings":
            self._settings_keys(keys, dt)
        elif mode == "help":
            self._help_keys(keys, dt)
        elif mode == "skipper":
            self._skipper_keys(keys, dt)

    def _fail(self, err: str):
        self.ui.note = err
        self.sound = "error"
        return "error"

    def _list_keys(self, keys, dt, field: str, count: int, close_key: str):
        if "esc" in keys.pressed or close_key in keys.pressed:
            self.ui.mode = "play"
            return
        if count <= 0:
            return
        if keys.tap("up", dt):
            setattr(self.ui, field, (getattr(self.ui, field) - 1) % count)
        if keys.tap("down", dt):
            setattr(self.ui, field, (getattr(self.ui, field) + 1) % count)


def _throttle(keys, mode: str) -> float:
    if mode != "play" and mode != "map":
        return 0.0
    return float(("w" in keys.held)-("s" in keys.held))


def _steer(keys, mode: str) -> float:
    left = "a" in keys.held or (mode == "play" and "left" in keys.held)
    right = "d" in keys.held or (mode == "play" and "right" in keys.held)
    if left and not right:
        return -1.0
    if right and not left:
        return 1.0
    return 0.0
