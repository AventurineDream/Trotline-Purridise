"""Pointer input on the Session: menu hover, clicks and the wheel, and mouse look.

One of the mixins that make up ``game.Session``. ``Session._keys`` routes each frame's
pointer input here before the screen's keyboard handler runs. Positions are UI pixels;
a click counts only against targets the current screen drew for the current viewport
(``pointer.py``), so stale geometry never activates anything.
"""

from __future__ import annotations

from . import comfort, kitchen, mouselook, pointer, skipperlook
from .bookview import move_selection, turn_page
from .data import BAITS
from .gamepad import ACTION_ALIASES, ACTION_SYMBOLS
from .sessioninput import DRIVING, MenuKeys, NAVIGATION_KEYS
from .ui import (HELP_SPREADS, SETTINGS_ROW_COUNT, check_rows, pause_options, shop_rows,
                 title_options)


class PointerMixin:
    """Session mixin: pointer routing for every menu screen, and mouse look in play."""

    def _tick_look(self, keys, dt: float) -> None:
        """Turn the view by this frame's pointer travel, or ease it back to centre (mouse look).

        Args:
            keys: This frame's input. ``mouse_delta`` is the pointer travel as fractions of
                the window width; focus, minimize and devmode edges have already zeroed it.
            dt: Elapsed real seconds for this frame.

        Returns:
            None.

        Side effects:
            Updates ``look_yaw``, ``look_pitch`` and the rest timer, and keeps the turn within the
            keyboard look's limits. Motion turns the view only in play, with the window focused,
            no staging or cutscene owning the camera, the setting on, and the pointer off every
            displayed target. In first person, any other frame, such as a menu, lost focus, or a
            story, eases the turn back at once, and motion over a displayed target holds the turn
            until the pointer rests. In third person the orbit goes all the way round and holds
            wherever the player leaves it, through rests, menus and stories alike; only turning
            mouse look Off recentres it.
        """
        settings = self.state.v2.get("settings", {}) if isinstance(self.state.v2, dict) else {}
        gain = mouselook.gain(mouselook.level(settings))
        # Reduced motion recentres in one snap rather than an ease; the pan itself stays 1:1.
        snap = bool(settings.get("reduced_motion", False))
        clock = self.stage if self.stage is not None else self.whale_clock
        story_owns_camera = clock is not None and not clock.over
        orbit = settings.get("third_person") is True
        dx, dy = getattr(keys, "mouse_delta", (0.0, 0.0))
        if gain <= 0.0 or self.ui.mode != "play" or not self.focused or story_owns_camera:
            self._look_rest = mouselook.REST_S
            if not orbit or gain <= 0.0:
                self.look_yaw, self.look_pitch = mouselook.settle(
                    self.look_yaw, self.look_pitch, dt, snap=snap)
        elif (dx or dy) and not self._pointer_over_target(keys):
            self._look_rest = 0.0
            self.look_yaw, self.look_pitch = mouselook.turn(
                self.look_yaw, self.look_pitch, dx, dy, gain, self.state.look, orbit=orbit)
        else:
            self._look_rest += dt
            if self._look_rest >= mouselook.REST_S and not orbit:
                self.look_yaw, self.look_pitch = mouselook.settle(
                    self.look_yaw, self.look_pitch, dt, snap=snap)
        # Excess past the keyboard look's limit is dropped, not kept, so Down works at once.
        self.look_yaw, self.look_pitch = mouselook.clamp(
            self.look_yaw, self.look_pitch, self.state.look, orbit=orbit)

    def _recentre_look(self) -> None:
        """Put the view back behind the bow, as a change of camera view does."""
        self.look_yaw = self.look_pitch = 0.0
        self._look_rest = mouselook.REST_S

    def _pointer_over_target(self, keys) -> bool:
        """Whether the live pointer is over a target the current screen has displayed.

        Args:
            keys: This frame's input; ``mouse_pos`` and ``viewport`` are in UI pixels.

        Returns:
            True only when the pointer lies on a target of the registry as drawn for this
            screen and viewport. Targets left from an earlier screen never block the look.
        """
        registry = self.ui.pointer
        position = getattr(keys, "mouse_pos", None)
        if position is None or registry.hit(position) is None:
            return False
        return (registry.identity == pointer.context(self.state, self.ui)
                and registry.viewport == getattr(keys, "viewport", registry.viewport)
                and not getattr(keys, "resized", False))

    def _menu_selected(self, keys):
        """Unify native confirm and one semantic activation, never gameplay keys."""
        return self._pointer_activate or bool(keys.pressed & {"return", "space"})

    def _pointer_focus(self, target):
        ui = self.ui
        if target.field == "dialogue_selected":
            if self.conversation is not None:
                self.conversation.selected = target.value
        elif target.field:
            if getattr(ui, target.field) != target.value:
                ui.note = ""
            setattr(ui, target.field, target.value)
            if target.field == "book_week_i":
                ui.book_detail_page = 0
            if target.field == "set_bait":
                baits = list(ui.set_section_baits)
                baits[ui.set_section] = ui.set_bait
                ui.set_section_baits = tuple(baits)
            if target.field == "slot_i":
                ui.slot_action_i = 0

    def _route_pointer(self, keys):
        """Consume input against displayed geometry, then dispatch at most once.

        Native menu handlers own activation and selection. Stale/blank clicks
        are consumed rather than interpreted as fallback confirmation.
        """
        ui, registry = self.ui, self.ui.pointer
        if not self.focused:
            registry.hovered = None
            return ui.mode not in DRIVING
        if ui.mode in DRIVING and not ui.whale_return:
            registry.hovered = None
            return False
        click = getattr(keys, "mouse_click", None)
        wheel = getattr(keys, "mouse_wheel", 0)
        moved = getattr(keys, "mouse_moved", False)
        position = click if click is not None else getattr(keys, "mouse_pos", None)
        source = keys.keys if isinstance(keys, MenuKeys) else keys
        valid = (registry.identity == pointer.context(self.state, ui)
                 and registry.viewport == getattr(keys, "viewport", (1280, 720))
                 and not getattr(keys, "resized", False))
        if ui.mode in {"catnap", "cooking", "haul", "credits"} or ui.book_ceremony:
            if not valid:
                source.mouse_click, source.mouse_wheel = None, 0
            return False
        source.mouse_click, source.mouse_wheel = None, 0
        # Auxiliary controls have no list index. Confirm honors their visible
        # semantic focus; navigation returns ownership to the screen's row index.
        hovered = registry.hovered
        if (valid and registry.owner == "pointer" and hovered is not None
                and not hovered.field and keys.pressed & {"return", "space"}
                and not ui.skipper_typing and not ui.slot_renaming and not ui.capturing_key):
            return self._pointer_action(hovered.action, hovered.value)
        if keys.pressed or (keys.held & NAVIGATION_KEYS and not moved and click is None):
            registry.owner = "keyboard"
            registry.hovered = None
            return False
        if not valid:
            registry.hovered = None
            return click is not None or bool(wheel)
        if wheel:
            if ui.skipper_typing or ui.skipper_keyboard or ui.slot_renaming or ui.slot_deleting or ui.capturing_key:
                # Swallow the wheel but still run native handlers: they read
                # physical_keyboard_pressed for typed letters and Backspace. A pending
                # delete must not scroll its target to another save either.
                return False
            registry.owner = "scroll"
            registry.hovered = None
            self._pointer_scroll(registry.scroll, -int(wheel))
            return True
        if not moved and click is None:
            return False
        registry.owner = "pointer"
        keys.pointer_only = True
        registry.hovered = registry.hit(position) if position is not None else None
        target = registry.hovered
        if target is None:
            return click is not None
        if not (ui.skipper_typing or ui.slot_renaming) or click is not None:
            self._pointer_focus(target)
        if click is None:
            return False
        if ui.mode == "skipper" and ui.skipper_typing:
            ui.skipper_look["name"] = skipperlook.clean_name(ui.skipper_look["name"])
            ui.skipper_typing = ui.skipper_fresh = False
        return self._pointer_action(target.action, target.value)

    def _pointer_scroll(self, kind, amount):
        ui = self.ui
        if kind == "help":
            ui.help_spread = (ui.help_spread + amount) % (ui.help_spreads or HELP_SPREADS)
            return
        if kind == "book":
            move_selection(self.state, ui, self._npc_content, amount)
            return
        counts = {
            "title": ("title_i", len(title_options(ui.has_save))),
            "saves": ("slot_i", len(ui.slots)),
            "pause": ("pause_i", len(pause_options(self.state))),
            "settings": ("settings_i", SETTINGS_ROW_COUNT),
            "keys": ("key_binding_i", len(ACTION_SYMBOLS)
                     - sum(len(group) - 1 for group in ACTION_ALIASES) + 1),
            "skipper": ("skipper_i", len(skipperlook.ROWS)),
            "bait": ("set_bait", len(BAITS)),
            "well": ("well_i", len(self.state.well)),
            "check": ("check_i", len(check_rows(self.state, ui.check_line))),
        }
        if kind in {"shop", "kitchen"}:
            rows = (shop_rows(self.state, ui.shop_tab) if ui.mode == "shop"
                    else kitchen.rows(self.state, self.world))
            counts[kind] = ("shop_i", len(rows))
        if kind == "dialogue" and self.conversation is not None:
            count = len(self.conversation.node(self._npc_content).get("choices", []))
            if count:
                self.conversation.selected = (self.conversation.selected + amount) % count
            return
        if kind == "cook_fish":
            ui.cook_fish += amount
            return
        if kind in counts:
            field, count = counts[kind]
            if count:
                value = (getattr(ui, field) + amount) % count
                self._pointer_focus(pointer.Target((0, 0, 0, 0), field=field, value=value))
                ui.note = ""

    def _pointer_action(self, action, value):
        ui, mode = self.ui, self.ui.mode
        if action in {"activate", "set"}:
            self._pointer_activate = True
            return False
        if action == "focus":
            return True
        if action == "skip_scene":
            if self.stage_skippable():
                self.stage.t = self.stage.stage.duration
        elif action == "skip_whale":
            if mode == "play" and ui.whale_return and self.whale_clock is not None:
                self._skip_whale()
        elif action in {"back", "creator_cancel"}:
            self._pointer_back()
        elif action == "help":
            self._open_help(mode)
        elif action == "slot_rename_done" and mode == "saves":
            self._finish_slot_rename()
        elif action == "creator_done":
            self._close_skipper(confirm=True)
        elif action in {"previous", "next"}:
            self._pointer_scroll(ui.pointer.scroll, -1 if action == "previous" else 1)
        elif action in {"adjust_minus", "adjust_plus"}:
            direction = -1 if action == "adjust_minus" else 1
            if mode == "skipper":
                key = skipperlook.ROWS[ui.skipper_i][0]
                if key != "done":
                    self._skipper_change(key, direction)
            elif mode == "settings" and ui.settings_page == "main":
                self._adjust_setting(ui.settings_i, direction)
        elif action == "tab":
            if mode == "shop":
                ui.shop_tab, ui.shop_i, ui.note = value, 0, ""
            elif mode == "journal":
                ui.journal_page = value
                ui.book_detail_page, ui.book_detail_pages = 0, 1
                if value == 1:
                    ui.book_entry_i = ui.journal_i
        elif action == "set_line":
            if self.state.held:
                ui.set_line, ui.note = value % len(self.state.held), ""
        elif action == "set_sections":
            old, ui.set_sections = ui.set_sections, value
            baits = list(ui.set_section_baits)
            for index in range(old, value):
                baits[index] = ui.set_bait
            ui.set_section %= value
            ui.set_bait = baits[ui.set_section]
            ui.set_section_baits, ui.note = tuple(baits), ""
        elif action == "set_section":
            ui.set_section = value % ui.set_sections
            ui.set_bait, ui.note = ui.set_section_baits[ui.set_section], ""
        elif action == "book_turn":
            turn_page(self.state, ui, ui.pointer.viewport)
        elif action == "book_tracker":
            self._toggle_book_tracker()
        elif action in {"book_previous", "book_next"}:
            move_selection(self.state, ui, self._npc_content,
                           -1 if action == "book_previous" else 1)
        elif action == "kitchen":
            self._open_kitchen()
        elif action == "catnap":
            ui.mode = "play"
            if not self._start_catnap():
                ui.mode, ui.note = "pause", "Anchor or dock for a catnap."
        elif action == "treasure":
            if self.state.toggle_treasured(ui.well_i) is None:
                self.save()
        elif action == "release":
            self._release_here()
        elif action == "show_pick":
            self._show_pick()
        elif action == "book_ask_bot" or action == "book_deduce":
            # C3: the Story page's Ask Bot, and a deduction's picker.
            from .bookview import puzzle_quest
            puzzle = puzzle_quest(self.state, ui, self._npc_content)
            if puzzle is not None and action == "book_ask_bot":
                self._ask_bot(puzzle[0])
            elif puzzle is not None and puzzle[1] == "deduction":
                self._open_deduce(puzzle[0])
        elif action == "deduce_focus":
            ui.deduce_i = value
        elif action == "deduce_pick":
            self._deduce_pick()
        elif mode == "map":
            actions = {"map_hail": self._hail, "map_anchor": self._anchor,
                       "map_sail": self._sail, "map_tow": self._map_tow, "map_bot": self._bot}
            if action in actions:
                actions[action]()
        return True

    def _pointer_back(self):
        ui, mode = self.ui, self.ui.mode
        if mode == "title":
            ui.confirm_new = False
        elif mode == "saves":
            if ui.slot_renaming or ui.slot_deleting:
                ui.slot_renaming = ui.slot_name_fresh = ui.slot_deleting = False
                ui.note = ""
            else:
                ui.mode = "title"
        elif mode == "help":
            ui.mode = ui.help_from
        elif mode == "skipper":
            if ui.skipper_keyboard:
                self._close_skipper_keyboard(confirm=False)
            else:
                self._close_skipper(confirm=False)
        elif mode == "settings":
            if ui.capturing_key:
                ui.capturing_key = False
            elif ui.settings_page in ("keys", "rewards"):
                ui.settings_page = "main"
                ui.reward_note = ""
            else:
                ui.mode = "pause"
        elif mode == "dialogue":
            if self.conversation is None or not self.conversation.in_scene(self._npc_content):
                self._close_dialogue()
        elif mode == "new_mode":
            ui.mode = "title"
        elif mode == "needs":
            comfort.snooze(self.state.v2, ui.needs_kind)
            ui.mode = "play"
            self.save()
        elif mode in {"kitchen", "cook_confirm"}:
            ui.mode = ui.kitchen_from if mode == "kitchen" else ui.cook_from
            ui.note = ""
            self.save()
        elif mode == "deduce":
            ui.mode = "journal"
        elif mode in {"pause", "shop", "setbait", "check", "journal", "well", "map", "show_fish"}:
            ui.mode = "play"
            if mode in {"shop", "journal"}:
                self.save()
