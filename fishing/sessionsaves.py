"""The title screen and the save browser: Continue, New Game, and named save slots.

One of the mixins that make up ``game.Session``. Slot files and names live in
``saveslots.py``; loading goes through ``savepaths.load_game_save``, which may migrate or
recover a save (in Devmode the result stays in memory and nothing is written).
"""

from __future__ import annotations

import time

from . import saveslots, skipperlook
from .quests import autostart_story
from .savepaths import load_game_save
from .sim import State
from .ui import SLOT_ACTIONS, UIState, title_options
from .world import World


class SavesMixin:
    """Session mixin: title and save-browser input, slot renames and slot loads."""

    def _title_keys(self, keys, dt):
        options = title_options(self.ui.has_save)
        if self.ui.confirm_new:
            if "esc" in keys.pressed:
                self.ui.confirm_new = False
            elif self._menu_selected(keys):
                self.ui.confirm_new = False
                self.ui.new_mode_i = 0
                self.ui.mode = "new_mode"
            return
        if keys.tap("up", dt):
            self.ui.title_i = (self.ui.title_i - 1) % len(options)
        if keys.tap("down", dt):
            self.ui.title_i = (self.ui.title_i + 1) % len(options)
        if "h" in keys.pressed:
            self._open_help("title")
        if "n" in keys.pressed and self.ui.has_save:
            self.ui.confirm_new = True
        if self._menu_selected(keys):
            choice = options[self.ui.title_i % len(options)]
            if choice == "Continue":
                if self.dev_mode is None:
                    try:
                        self.state = State.load(self.save_path, self.world)
                        self._detached_from_save = False
                    except (OSError, ValueError, KeyError):
                        self.state.toast("That save could not be read.")
                        return
                self._attach_quest_manager()
                if self._title_catchup_pending:
                    self.state.catch_up(now=self._continue_catchup_at)
                    self._title_catchup_pending = False
                self.ui.mode = "play"
                if not self._skipper_hint_shown and not skipperlook.saved(self.state)["created"]:
                    # Once per session, and only a hint: the save plays on without the creator.
                    self._skipper_hint_shown = True
                    self.state.toast("Dress your Skipper: Esc, then Your Skipper.")
            elif choice == "New morning":
                self.ui.confirm_new = True
            elif choice == "Saves":
                self._open_saves()
            else:
                self.ui.new_mode_i = 0
                self.ui.mode = "new_mode"

    def _open_saves(self):
        """Refresh the slot browser without changing the active save or writing files."""
        ui = self.ui
        try:
            ui.slots = saveslots.list_slots(self.default_save_path)
        except OSError as error:
            self.state.toast(f"Saves could not be listed: {error}")
            return
        ui.slot_i = next((i for i, slot in enumerate(ui.slots)
                          if slot.path == self.save_path), 0)
        ui.slot_action_i = 0
        ui.slot_renaming = ui.slot_name_fresh = ui.slot_deleting = False
        ui.slot_name_buf = ui.note = ""
        ui.mode = "saves"

    def _saves_keys(self, keys, dt):
        """Browse saves with menu directions; physical name keys never trigger actions."""
        ui = self.ui
        if ui.slot_renaming:
            physical = set(getattr(keys, "physical_keyboard_pressed", keys.pressed))
            gamepad = set(getattr(keys, "gamepad_pressed", ()))
            if "esc" in physical or "esc" in gamepad:
                ui.slot_renaming = ui.slot_name_fresh = False
                ui.note = ""
                return
            ordered = [key for key in getattr(keys, "physical_keyboard_press_order", ())
                       if key in physical]
            typed = [key for key in ordered + sorted(physical - set(ordered))
                     if key == "backspace" or key in skipperlook.NAME_KEYS]
            if typed:
                current = "" if ui.slot_name_fresh else ui.slot_name_buf
                ui.slot_name_buf = skipperlook.type_name(current, typed)
                ui.slot_name_fresh = False
            if "return" in physical or "return" in gamepad:
                self._finish_slot_rename()
            return
        if ui.slot_deleting:
            # Mirrors the title's New-morning confirmation: Enter/A confirms, Esc/B cancels.
            if "esc" in keys.pressed:
                ui.slot_deleting = False
                ui.note = ""
            elif self._menu_selected(keys):
                self._finish_slot_delete()
            return
        if "esc" in keys.pressed:
            ui.mode = "title"
            return
        if ui.slots:
            step = int(keys.tap("down", dt)) - int(keys.tap("up", dt))
            if step:
                ui.slot_i = (ui.slot_i + step) % len(ui.slots)
                ui.slot_action_i = 0
                ui.note = ""
        step = int(keys.tap("right", dt)) - int(keys.tap("left", dt))
        if step:
            ui.slot_action_i = (ui.slot_action_i + step) % len(SLOT_ACTIONS)
            ui.note = ""
        if not self._menu_selected(keys):
            return
        action = SLOT_ACTIONS[ui.slot_action_i % len(SLOT_ACTIONS)]
        if action == "New save":
            ui.new_mode_i = 0
            ui.mode = "new_mode"
        elif action == "Back":
            ui.mode = "title"
        elif ui.slots:
            slot = ui.slots[ui.slot_i % len(ui.slots)]
            if action == "Rename":
                if self.dev:
                    ui.note = "Devmode does not rename saves."
                elif not slot.path.is_file():
                    ui.note = "No save to rename yet."
                else:
                    ui.slot_name_buf = slot.name
                    ui.slot_renaming = ui.slot_name_fresh = True
            elif action == "Make main":
                if self.dev:
                    ui.note = "Devmode does not change the main save."
                elif slot.is_default:
                    ui.note = f"{slot.name} is already the main save."
                elif not slot.path.is_file():
                    ui.note = "That save is no longer there."
                else:
                    self._make_main(slot)
            elif action == "Delete":
                if self.dev:
                    ui.note = "Devmode does not delete saves."
                elif not slot.path.is_file():
                    ui.note = "No save to delete yet."
                else:
                    ui.slot_deleting = True
                    ui.note = ""
            else:
                try:
                    self._load_slot(slot)
                except (OSError, ValueError, KeyError) as error:
                    ui.note = f"That save could not be loaded: {error}"

    def _finish_slot_delete(self):
        """Delete the selected slot after confirmation and refresh the browser.

        Deleting the save currently in play drops the session back to an unsaved
        bootstrap (``has_save`` False), so neither autosave nor quit can recreate the
        file; the in-memory State stays only until a slot is loaded or a morning starts.
        """
        ui = self.ui
        ui.slot_deleting = False
        if self.dev or not ui.slots:
            return
        slot = ui.slots[ui.slot_i % len(ui.slots)]
        try:
            deleted = saveslots.delete_slot(self.default_save_path, slot.slug,
                                            legacy_path=self.legacy_path)
        except OSError as error:
            ui.note = f"That save could not be deleted: {error}"
            return
        if not deleted:
            ui.note = "That save is no longer there."
            return
        if self.save_path == slot.path:
            ui.has_save = False
            self._title_catchup_pending = False
        index = ui.slot_i
        self._open_saves()
        ui.slot_i = min(index, len(ui.slots) - 1)
        ui.note = f"Deleted {slot.name}."

    def _make_main(self, slot: saveslots.Slot):
        """Swap slot into the main save's place; the old main save becomes a named save.

        Continue on the title screen and the next launch open the main save. The save in
        play follows its file wherever it moved, so autosave keeps writing to it.
        """
        ui = self.ui
        try:
            swapped = saveslots.promote_slot(self.default_save_path, slot.slug,
                                             legacy_path=self.legacy_path)
        except (OSError, ValueError) as error:
            ui.note = f"That save could not be made the main save: {error}"
            return
        if swapped is None:
            ui.note = "That save is no longer there."
            return
        main, old_main = swapped
        # A just-deleted active save (has_save False) keeps its stale path: the save guard
        # already stops it writing anywhere until a save is loaded or a morning starts.
        if self.save_path == slot.path:
            self.save_path = main
        elif old_main is not None and self.save_path == self.default_save_path:
            self.save_path = old_main
            # The demoted file now carries its shown name; autosave must not drop it.
            saveslots.stamp_slot_name(self.state, saveslots.slot_display_name(old_main))
        self._open_saves()
        ui.slot_i = 0
        ui.note = f"{slot.name} is now the main save."

    def _finish_slot_rename(self):
        """Commit the browser's draft and keep the active path and metadata in sync."""
        ui = self.ui
        if not ui.slot_renaming or self.dev or not ui.slots:
            return
        slot = ui.slots[ui.slot_i % len(ui.slots)]
        name = skipperlook.clean_name(ui.slot_name_buf)
        try:
            renamed = saveslots.rename_slot(self.default_save_path, slot.slug, name,
                                          legacy_path=self.legacy_path)
        except (OSError, ValueError) as error:
            ui.note = f"That save could not be renamed: {error}"
            return
        if renamed is None:
            ui.note = "That save is no longer there."
            return
        _slug, path = renamed
        if self.save_path == slot.path:
            self.save_path = path
            saveslots.stamp_slot_name(self.state, name)
        self._open_saves()
        ui.slot_i = next((i for i, entry in enumerate(ui.slots) if entry.path == path), 0)
        ui.note = f"Renamed to {name}."

    def _load_slot(self, slot: saveslots.Slot):
        """Load slot's own lake and state; apply offline catch-up once before play.

        slot supplies the save path and toast name. Loading may migrate/recover
        ordinary saves but is read-only in Devmode. Missing/unrecoverable slots
        leave the current session untouched and show an explanation. I/O/version
        errors propagate; every non-error path returns None.
        """
        world, state, has_save = load_game_save(
            slot.path, State, World, persist_changes=not self.dev)
        if not has_save:
            message = f"{slot.name} could not be loaded."
            self.state.toast(message)
            self.ui.note = message
            return
        self._close_dialogue()
        self.world, self.state, self.save_path = world, state, slot.path
        self._detached_from_save = False
        autostart_story(self.state, self._npc_content)
        self._replays = self._saved_pending()
        self._attach_quest_manager()
        self._continue_catchup_at = time.time()
        self._title_catchup_pending = bool(has_save)
        if self._title_catchup_pending:
            state.catch_up(now=self._continue_catchup_at)
            self._title_catchup_pending = False
        self.stage = self.whale_clock = None
        self.whale_wait = 0.0
        self._whale_recorded = False
        self._heard_hour = None
        self._heard_days = {}
        self.ui = UIState(mode="play", has_save=has_save, input_device=self.ui.input_device,
                          dialogue_content=self._npc_content)
        self._recentre_look()  # an orbit left in another save does not carry into this one
        self._refresh_npcs()
        if has_save:
            state.toast(f"Loaded {slot.name}.")
            if not self._skipper_hint_shown and not skipperlook.saved(state)["created"]:
                self._skipper_hint_shown = True
                state.toast("Dress your Skipper: Esc, then Your Skipper.")
