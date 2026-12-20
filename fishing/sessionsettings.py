"""The pause menu, the settings page and keyboard rebinding on the Session.

One of the mixins that make up ``game.Session``. Settings are stored in
``state.v2["settings"]`` and apply from the next frame; key bindings go through
``gamepad.set_key_binding``.
"""

from __future__ import annotations

import math

from . import comfort, mouselook, units
from .gamepad import (ACTION_ALIASES, ACTION_SYMBOLS, KEY_NAMES, default_key_bindings,
                      set_key_binding)
from .ui import SETTINGS_KEYBOARD_CONTROLS_ROW, SETTINGS_REWARDS_ROW, SETTINGS_ROW_COUNT, pause_options
from .uistrings import ui_text


class SettingsMixin:
    """Session mixin: pause menu, settings rows and key rebinding."""

    def _pause_keys(self, keys, dt):
        if keys.pressed & {"k", "b"}:
            self._open_kitchen()
            return
        if keys.pressed & {"z", "f"}:
            self.ui.mode = "play"
            if not self._start_catnap():
                self.ui.mode = "pause"
                self.ui.note = "Anchor or dock for a catnap."
            return
        if "esc" in keys.pressed:
            self.ui.mode = "play"
            return
        options = pause_options(self.state)
        if keys.tap("up", dt):
            self.ui.pause_i = (self.ui.pause_i - 1) % len(options)
        if keys.tap("down", dt):
            self.ui.pause_i = (self.ui.pause_i + 1) % len(options)
        if self._menu_selected(keys):
            choice = options[self.ui.pause_i % len(options)]
            self.ui.note = ""
            if choice == "Resume":
                self.ui.mode = "play"
            elif choice == "Book":
                self._open_book()
            elif choice == "Livewell":
                self._open_well()
            elif choice in ("Raise the sail", "Lower the sail"):
                self.ui.mode = "play"
                self._sail()
            elif choice in ("Turn the engine off", "Turn the engine on"):
                self.ui.mode = "play"
                self._engine()
            elif choice == ui_text("ui.controls.sketch"):
                self.ui.mode = "play"  # C1: a pad's way to the Sketch key
                self._sketch()
            elif choice == "Call a tow":
                # A tow moves the world, so it runs from play; a refusal stays in the menu.
                self.ui.mode = "play"
                error = self._tow(toast=False)
                if error:
                    self.ui.mode = "pause"
                    self.ui.note = error
            elif choice.startswith("Time "):
                error = self.state.cycle_scale()
                if error:
                    self.ui.note = error
            elif choice == "Your Skipper":
                self._open_skipper("pause")
            elif choice == "Settings":
                self.ui.settings_page = "main"
                self.ui.settings_i = 0
                self.ui.mode = "settings"
            elif choice == "Help":
                self._open_help("pause")
            elif choice == "Main menu":
                self.save()
                self._continue_catchup_at = self.state.stamp
                self._title_catchup_pending = True
                self.ui.mode = "title"
                self.ui.title_i = 0
                self.ui.confirm_new = False
            else:
                self.save()
                self.quit = True

    def _settings_keys(self, keys, dt: float) -> None:
        if self.ui.settings_page == "keys":
            self._keybindings_keys(keys, dt)
            return
        if self.ui.settings_page == "rewards":
            self._rewards_keys(keys, dt)
            return
        if "esc" in keys.pressed:
            self.ui.mode = "pause"
            return
        rows = self.ui.settings_i
        settings = self.state.v2.setdefault("settings", {})
        if keys.tap("up", dt):
            self.ui.settings_i = (self.ui.settings_i - 1) % SETTINGS_ROW_COUNT
        elif keys.tap("down", dt):
            self.ui.settings_i = (self.ui.settings_i + 1) % SETTINGS_ROW_COUNT
        elif keys.tap("left", dt):
            self._adjust_setting(rows, -1)
        elif keys.tap("right", dt):
            self._adjust_setting(rows, 1)
        elif self._menu_selected(keys):
            if rows == SETTINGS_KEYBOARD_CONTROLS_ROW:
                self.ui.settings_page = "keys"
                self.ui.key_binding_i = 0
                self.ui.capturing_key = False
            elif rows == SETTINGS_REWARDS_ROW:
                self._open_rewards()
            else:
                self._adjust_setting(rows, 1)

    def _adjust_setting(self, row: int, direction: int) -> None:
        settings = self.state.v2.setdefault("settings", {})
        if row == 0:
            mode = settings.get("mode", self.state.v2.get("mode", "cozy"))
            mode = "old_salt" if mode == "cozy" else "cozy"
            comfort.change_mode(self.state.v2, mode)
        elif row == 1:
            current = settings.get("text_size", 1)
            if type(current) is not int or current not in range(3):
                current = 1
            settings["text_size"] = (current + direction) % 3
        elif row == 2:
            settings["dyslexia_font"] = not bool(settings.get("dyslexia_font", False))
        elif row == 3:
            settings["reduced_motion"] = not bool(settings.get("reduced_motion", False))
        elif row == 4:
            settings["third_person"] = not bool(settings.get("third_person", False))
            self._recentre_look()
        elif row == 5:
            speeds = ("normal", "quick", "instant")
            current = settings.get("haul_speed", "normal")
            if current not in speeds:
                current = "normal"
            settings["haul_speed"] = speeds[(speeds.index(current) + (1 if direction >= 0 else -1)) % len(speeds)]
        elif row == 6:
            settings["captions"] = not bool(settings.get("captions", True))
        elif 7 <= row <= 10:
            name = ("master", "music", "ambience", "sfx")[row - 7]
            volumes = settings.get("volumes")
            if not isinstance(volumes, dict):
                volumes = {}
                settings["volumes"] = volumes
            current = volumes.get(name, 1.0)
            try:
                current = float(current)
            except (TypeError, ValueError, OverflowError):
                current = 1.0
            if not math.isfinite(current):
                current = 1.0
            volumes[name] = round(max(0.0, min(1.0, current + direction * 0.1)), 2)
        elif row == 11:
            profile = self.state.v2.setdefault("profile", {})
            collar = profile.setdefault("collar", {})
            visible = not bool(settings.get("collar_visible", collar.get("visible", True)))
            settings["collar_visible"] = visible
            collar["visible"] = visible
        elif row == 12:
            settings["auto_anchor"] = not bool(settings.get("auto_anchor", False))
        elif row == 13:
            step = 1 if direction >= 0 else -1
            settings["mouse_look"] = mouselook.cycle(mouselook.level(settings), step)
        elif row == 14:
            self._toggle_dev_mode()
        elif row == 15:
            settings["units"] = units.cycle(units.units(settings), direction)
        elif row == 16:
            settings["objective_marker"] = settings.get("objective_marker") is False
        self.save()

    def _toggle_dev_mode(self) -> None:
        """Flip Devmode from Settings and toast what saving will do about it.

        Side effects:
            Calls ``set_dev_mode``; the toast says whether saves pause or resume, and that a
            reset made by Devmode stays unsaved until its save is reloaded.
        """
        if self.dev_mode is None:
            self.set_dev_mode(True)
            self.state.toast("Dev mode on. Saves pause until it is turned off.")
        elif self._detached_from_save:
            self.set_dev_mode(False)
            self.state.toast("Dev mode off. The reset stays unsaved; Main menu, then Continue, loads your save.")
        else:
            self.set_dev_mode(False)
            # Said plainly because the next save keeps whatever the panel changed (#229).
            self.state.toast("Dev mode off. Saves resume and keep dev changes.")

    def _keybindings_keys(self, keys, dt: float) -> None:
        settings = self.state.v2.setdefault("settings", {})
        bindings = settings.setdefault("key_bindings", default_key_bindings())
        actions = [action for action in ACTION_SYMBOLS
                   if action not in {alias for group in ACTION_ALIASES for alias in group[1:]}]
        rows = len(actions) + 1
        self.ui.key_binding_i %= rows
        if self.ui.capturing_key:
            physical = getattr(keys, "physical_keyboard_pressed", None)
            if physical is None:
                physical = getattr(keys, "keyboard_pressed", keys.pressed)
            if "esc" in physical or "backspace" in physical:
                self.ui.capturing_key = False
                return
            order = getattr(keys, "physical_keyboard_press_order", ())
            ordered = [key for key in order if key in physical and key in KEY_NAMES]
            if not ordered:
                ordered = sorted(key for key in physical if key in KEY_NAMES)
            if ordered:
                action = actions[self.ui.key_binding_i]
                bindings = set_key_binding(bindings, action, ordered[0])
                settings["key_bindings"] = bindings
                self.ui.capturing_key = False
                self.save()
            return
        if "esc" in keys.pressed:
            self.ui.settings_page = "main"
            self.ui.capturing_key = False
            return
        if keys.tap("up", dt):
            self.ui.key_binding_i = (self.ui.key_binding_i - 1) % rows
        elif keys.tap("down", dt):
            self.ui.key_binding_i = (self.ui.key_binding_i + 1) % rows
        elif self._menu_selected(keys):
            if self.ui.key_binding_i == len(actions):
                settings["key_bindings"] = default_key_bindings()
                self.save()
            else:
                self.ui.capturing_key = True
