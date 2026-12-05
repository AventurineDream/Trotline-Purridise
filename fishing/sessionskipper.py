"""The Skipper creator on the Session, and starting a new game from it.

One of the mixins that make up ``game.Session``. The look's rows and values live in
``skipperlook.py`` and the card is drawn by ``ui._skipper``; this module handles the
creator's input, name typing and card turn, and writes the new game's first save.
"""

from __future__ import annotations

import math
from copy import deepcopy

from . import comfort, saveslots, skipperlook
from .sim import State
from .story import begin_prologue
from .ui import UIState
from .world import World

# The Skipper creator's card turns this fast while Q/E or LB/RB is held (radians per second).
SKIPPER_TURN_RATE = 2.4


class SkipperMixin:
    """Session mixin: the Skipper creator and new-game start."""

    def _open_skipper(self, origin: str) -> None:
        """Open the Skipper creator on a draft of the saved look. Nothing is saved until Done.

        Args:
            origin: "new" while the morning's pace is chosen (Done starts the game, Esc returns
                to the pace choice) or "pause" (Done saves and returns to the pause menu, Esc
                discards the draft).

        Side effects:
            Sets the creator's UI fields and the mode to "skipper". The clock restarts at 0, so
            the card's motion is the same on every opening. A new morning keeps the current
            save's look as a starting point but not its name: the draft is named
            ``skipperlook.DEFAULT_NAME`` (#206), so the last Skipper's name never carries over.
        """
        ui = self.ui
        ui.skipper_origin = origin
        ui.skipper_look = skipperlook.saved(self.state)
        if origin == "new":
            ui.skipper_look["name"] = skipperlook.DEFAULT_NAME
        ui.skipper_i = 0
        ui.skipper_typing = False
        ui.skipper_fresh = False
        ui.skipper_keyboard = False
        ui.skipper_key = (0, 0)
        ui.skipper_name_buffer = ""
        ui.skipper_clock = 0.0
        ui.skipper_changed_at = -99.0
        ui.skipper_turn = 0.0
        ui.mode = "skipper"

    def _skipper_keys(self, keys, dt: float) -> None:
        """Rows, typing, the card's turn and the exits: Enter or Space on Done saves, Esc leaves.

        Typed letters come from the physical keyboard, not from `pressed`: that set also carries
        the gamepad's A ("e" and "return") and the letters bound to menu actions.
        """
        ui = self.ui
        if self.focused:
            ui.skipper_clock += dt
        if ui.skipper_keyboard:
            self._skipper_keyboard_keys(keys, dt)
            return
        physical = set(getattr(keys, "physical_keyboard_pressed", keys.pressed))
        if ui.skipper_typing:
            self._skipper_type(keys, physical)
            self._skipper_turn(keys, dt, ui.skipper_typing)
            return
        if "esc" in keys.pressed:
            self._close_skipper(confirm=False)
            return
        count = len(skipperlook.ROWS)
        if keys.tap("up", dt):
            ui.skipper_i = (ui.skipper_i - 1) % count
        elif keys.tap("down", dt):
            ui.skipper_i = (ui.skipper_i + 1) % count
        key = skipperlook.ROWS[ui.skipper_i][0]
        step = int(keys.tap("right", dt)) - int(keys.tap("left", dt))
        if step and key not in ("done", "name"):
            self._skipper_change(key, step)
        if self._menu_selected(keys):
            if key == "done":
                self._close_skipper(confirm=True)
                return
            if key == "name":
                ui.skipper_fresh = True
                if ui.input_device == "gamepad":
                    ui.skipper_keyboard = True
                    ui.skipper_key = (0, 0)
                    ui.skipper_name_buffer = ui.skipper_look["name"]
                else:
                    ui.skipper_typing = True
            else:
                self._skipper_change(key, 1)
        self._skipper_turn(keys, dt, ui.skipper_typing)

    def _skipper_keyboard_keys(self, keys, dt: float) -> None:
        """Navigate the modal with menu directions/repeat; A selects a key and B discards it.

        `dt` is elapsed seconds. Only Done copies the candidate into the creator draft;
        neither navigation nor cancel can save a name or leave the creator.
        """
        ui = self.ui
        if "esc" in keys.pressed:
            self._close_skipper_keyboard(confirm=False)
            return
        row, col = ui.skipper_key
        vertical = int(keys.tap("down", dt)) - int(keys.tap("up", dt))
        horizontal = int(keys.tap("right", dt)) - int(keys.tap("left", dt))
        if vertical:
            row = (row + vertical) % len(skipperlook.NAME_GRID)
            col = min(col, len(skipperlook.NAME_GRID[row]) - 1)
        if horizontal:
            col = (col + horizontal) % len(skipperlook.NAME_GRID[row])
        ui.skipper_key = row, col
        if not self._menu_selected(keys):
            return
        key = skipperlook.NAME_GRID[row][col]
        if key in ("done", "cancel"):
            self._close_skipper_keyboard(confirm=key == "done")
        elif key == "clear":
            ui.skipper_name_buffer = ""
            ui.skipper_fresh = False
        else:
            current = "" if ui.skipper_fresh else ui.skipper_name_buffer
            ui.skipper_name_buffer = skipperlook.type_name(current, (key,))
            ui.skipper_fresh = False

    def _close_skipper_keyboard(self, *, confirm: bool) -> None:
        """Dismiss only the pad keyboard; `confirm` keeps a cleaned name in the unsaved draft."""
        ui = self.ui
        if confirm:
            name = skipperlook.clean_name(ui.skipper_name_buffer)
            if name != ui.skipper_look["name"]:
                ui.skipper_look["name"] = name
                ui.skipper_changed_at = ui.skipper_clock
        ui.skipper_keyboard = ui.skipper_fresh = False
        ui.skipper_name_buffer = ""

    def _skipper_type(self, keys, physical: set) -> None:
        """Type into the name from this frame's physical key presses, in press order.

        Letters, digits, space, minus, apostrophe and period type; Backspace deletes. Physical Return,
        Esc, Up and Down end typing; gamepad A, B and d-pad directions retain those controls. Remapped
        keyboard actions are ignored while typing. The name has no options, so the d-pad does nothing here.
        """
        ui = self.ui
        draft = ui.skipper_look
        ordered = [key for key in getattr(keys, "physical_keyboard_press_order", ()) if key in physical]
        typed = [key for key in ordered + sorted(physical - set(ordered))
                 if key == "backspace" or key in skipperlook.NAME_KEYS]
        if typed:
            # Entering the name selects it, so the first key typed replaces it and a new name is
            # never glued onto the old one. Enter or Esc with nothing typed keeps the old name.
            current = "" if ui.skipper_fresh else draft["name"]
            ui.skipper_fresh = False
            name = skipperlook.type_name(current, typed)
            if name != draft["name"]:
                draft["name"] = name
                ui.skipper_changed_at = ui.skipper_clock
        gamepad = set(getattr(keys, "gamepad_pressed", ()))
        end_keys = {"return", "esc", "up", "down"}
        if physical & end_keys or gamepad & end_keys:
            draft["name"] = skipperlook.clean_name(draft["name"])
            ui.skipper_typing = False
            ui.skipper_fresh = False
            direction_keys = (physical | gamepad) & {"up", "down"}
            if direction_keys:
                ui.skipper_i = (ui.skipper_i + (1 if "down" in direction_keys else -1)) % len(skipperlook.ROWS)
            return

    def _skipper_change(self, key: str, step: int) -> None:
        """Move row `key` one option (skipperlook.cycle). The card waves only if the look changed."""
        ui = self.ui
        changed = skipperlook.cycle(ui.skipper_look, key, step)
        if changed != ui.skipper_look:
            ui.skipper_look = changed
            ui.skipper_changed_at = ui.skipper_clock

    def _skipper_turn(self, keys, dt: float, typing: bool) -> None:
        """Turn the card while a turn key is held, at SKIPPER_TURN_RATE radians per second.

        Q and E turn it from the keyboard, not while typing. The gamepad's shoulders arrive as
        "g" (LB) and "c" (RB) with no physical key behind them. Its A also sends "e", so "e"
        turns only when the keyboard sent it.
        """
        held = set(getattr(keys, "physical_keyboard_held", keys.held))
        direction = 0
        if not typing:
            direction += ("e" in held) - ("q" in held)
        if "c" in keys.held and "c" not in held:
            direction += 1
        if "g" in keys.held and "g" not in held:
            direction -= 1
        if direction:
            self.ui.skipper_turn = (self.ui.skipper_turn + direction * SKIPPER_TURN_RATE * dt) % (2 * math.pi)

    def _close_skipper(self, *, confirm: bool) -> None:
        """Leave the creator: Done (confirm) keeps the draft, Esc discards it.

        A "new" creator starts the game on Done, with the look in the new state before its
        prologue begins. Esc goes back to the pace choice. A "pause" creator saves the look on
        Done and returns to the pause menu; Esc returns there and changes nothing.

        Args:
            confirm: True for Done, False for Esc.

        Side effects:
            Saves the game (pause origin, Done) or starts a new one (new origin, Done).
        """
        ui = self.ui
        origin = ui.skipper_origin
        draft = ui.skipper_look or skipperlook.saved(self.state)
        ui.skipper_look, ui.skipper_typing = None, False
        ui.skipper_keyboard = ui.skipper_fresh = False
        ui.skipper_name_buffer = ""
        look = skipperlook.normalize({"skipper": {**draft, "created": True}}) if confirm else None
        if origin == "new":
            if confirm:
                self._start_new_game(comfort.MODES[ui.new_mode_i], look)
            else:
                ui.mode = "new_mode"
            return
        if confirm:
            self.state.v2["skipper"] = look
            self.save()
        ui.mode = "pause"

    def _start_new_game(self, mode: str, look: dict) -> None:
        """Begin a new morning in mode with the Skipper's look in a fresh named save.

        mode is a comfort mode id; look is the creator's normalized appearance.
        Settings and collar visibility carry over. The prologue starts after the
        creator; only this new slot is written (nothing is written in Devmode).
        Returns None and propagates save I/O errors.
        """
        previous = deepcopy(self.state.v2["settings"])
        if self.world.id != "briar":
            self.world = World("briar")  # a new game opens at Briar Landing (05 §1)
        self.pending_lake = None  # a trip queued from the old game does not carry over
        state = State.new(self.world)
        state.v2["settings"] = previous
        comfort.change_mode(state.v2, mode)
        state.v2["profile"]["collar"]["visible"] = previous.get("collar_visible", True)
        state.v2["skipper"] = look
        begin_prologue(state)
        name = skipperlook.clean_name(look.get("name")) or skipperlook.DEFAULT_NAME
        slot_path, display = saveslots.allocate_slot(self.default_save_path, name)
        saveslots.stamp_slot_name(state, display)
        self.save_path = slot_path
        self.state = state
        self._detached_from_save = False
        self._replays = set()
        self._attach_quest_manager()
        self._title_catchup_pending = False
        self.ui = UIState(mode="play", input_device=self.ui.input_device,
                          dialogue_content=self._npc_content)
        self._recentre_look()  # a new morning starts behind the bow, whatever the last game left
        self.save()
