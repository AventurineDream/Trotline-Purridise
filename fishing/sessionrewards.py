"""Beta rewards on the Session: the Settings page that redeems a code, and applying rewards.

One of the mixins that make up ``game.Session``. The ledger (``rewards.Ledger``) lives beside
the main save and is shared by every save slot, so ``_apply_rewards`` runs each tick and
grants a reward boat to whatever save is loaded. The music layer reads ``has_reward`` through
the run loop (``audio.update(bonus_music=...)``).

The page is Settings' "Beta rewards" row (``ui.settings_page == "rewards"``). A keyboard types
the code straight in; a gamepad picks characters from ``CODE_GRID``; a mouse clicks the grid.
Enter (or the grid's Redeem key) redeems. Devmode never redeems: the ledger is written to
disk, and Devmode keeps its changes in memory.
"""

from __future__ import annotations

from . import rewards

# The pad and pointer grid: the code alphabet, then the editing and confirm keys.
CODE_GRID = (tuple("0123456789"), tuple("ABCDEFGHJK"), tuple("MNPQRSTVWX"),
             ("Y", "Z", "backspace", "clear", "redeem"))
# Physical key names that type a code character (letters and digits; O, I, L are forgiven).
CODE_KEYS = {**{c: c.upper() for c in "abcdefghijklmnopqrstuvwxyz"}, **{d: d for d in "0123456789"}}
CODE_MAX = rewards.CODE_LENGTH + 8  # typed characters kept, hyphens excluded: room for a stray few


def type_code(current: str, keys) -> str:
    """The code buffer after typing `keys` (physical key names in press order) at its end.

    Letters and digits type in capitals; "backspace" deletes the last character. The buffer
    holds no hyphens: the page shows them.
    """
    text = current
    for key in keys:
        if key == "backspace":
            text = text[:-1]
        elif key in CODE_KEYS and len(text) < CODE_MAX:
            text += rewards.normalize(CODE_KEYS[key])
    return text


class RewardsMixin:
    """Session mixin: the reward ledger, its Settings page, and granting rewards to the game."""

    def _init_rewards(self) -> None:
        """Load this computer's ledger (beside the main save) and the build's code manifest."""
        self.rewards = rewards.Ledger.load(rewards.ledger_path(self.default_save_path))
        self.reward_manifest = rewards.load_manifest()
        self._rewards_applied = None

    def has_reward(self, reward_id: str) -> bool:
        """Whether a redeemed code (or a Devmode preview) unlocks `reward_id`."""
        return self.rewards.has(reward_id)

    def _apply_rewards(self) -> list[str]:
        """Grant the unlocked reward boats to the loaded game, once per game and ledger change.

        Returns:
            The boat ids added now (empty when nothing changed).
        """
        key = (id(self.state), self.rewards.version)
        if key == self._rewards_applied:
            return []
        self._rewards_applied = key
        return rewards.grant_boats(self.state, self.rewards.entitlements)

    def _refresh_reward_rows(self) -> None:
        self.ui.reward_rows = rewards.status_rows(self.rewards.entitlements)

    def _open_rewards(self) -> None:
        """Open the Beta rewards page with an empty code."""
        ui = self.ui
        ui.settings_page = "rewards"
        ui.reward_code = ui.reward_note = ""
        ui.reward_ok = False
        ui.reward_key = (0, 0)
        self._refresh_reward_rows()

    def _rewards_keys(self, keys, dt: float) -> None:
        """Type, pick and redeem a code; Esc (B) returns to Settings.

        The keyboard types from physical key presses, so remapped action keys never type and
        W/A/S/D type letters instead of moving. The pad moves over CODE_GRID and A presses the
        focused key.
        """
        ui = self.ui
        physical = set(getattr(keys, "physical_keyboard_pressed", ()))
        gamepad = set(getattr(keys, "gamepad_pressed", ()))
        if "esc" in physical or "esc" in gamepad:
            ui.settings_page = "main"
            ui.reward_note = ""
            return
        ordered = [key for key in getattr(keys, "physical_keyboard_press_order", ()) if key in physical]
        typed = [key for key in ordered + sorted(physical - set(ordered))
                 if key == "backspace" or key in CODE_KEYS]
        if typed:
            ui.reward_code = type_code(ui.reward_code, typed)
            ui.reward_note = ""
        if "return" in physical:
            self._redeem_code()
            return
        if ui.input_device == "gamepad":
            row, col = ui.reward_key
            vertical = int(keys.tap("down", dt)) - int(keys.tap("up", dt))
            horizontal = int(keys.tap("right", dt)) - int(keys.tap("left", dt))
            if vertical:
                row = (row + vertical) % len(CODE_GRID)
                col = min(col, len(CODE_GRID[row]) - 1)
            if horizontal:
                col = (col + horizontal) % len(CODE_GRID[row])
            ui.reward_key = row, col
        if self._pointer_activate or ("return" in gamepad or "space" in gamepad):
            self._press_code_key(*ui.reward_key)

    def _press_code_key(self, row: int, col: int) -> None:
        """Press one key of CODE_GRID: type its character, delete, clear or redeem."""
        ui = self.ui
        row %= len(CODE_GRID)
        key = CODE_GRID[row][col % len(CODE_GRID[row])]
        ui.reward_key = row, col
        if key == "redeem":
            self._redeem_code()
            return
        if key == "clear":
            ui.reward_code = ""
        else:
            ui.reward_code = type_code(ui.reward_code, ("backspace",) if key == "backspace" else (key.lower(),))
        ui.reward_note = ""

    def _redeem_code(self) -> None:
        """Redeem the typed code: record it, unlock its tier and grant any boat at once.

        Side effects:
            On success writes the ledger, clears the code, adds a reward boat to the game
            (and saves it), and plays Bot's chime. A refusal plays the error sound. Both
            set the page's note.
        """
        ui = self.ui
        if self.dev:
            ui.reward_note, ui.reward_ok = "Dev mode is on. Turn it off to redeem a code.", False
            self.sound = "error"
            return
        result = self.rewards.redeem(ui.reward_code, self.reward_manifest)
        ui.reward_ok = result.ok
        ui.reward_note = result.message
        if not result.ok:
            self.sound = "error"
            return
        ui.reward_code = ""
        self.sound = "bot"
        if self._apply_rewards():
            self.state.toast("Beta reward: the Golden Rubber Ducky Jet-ski is in the Boats tab at any landing.")
            self.save()
        self._refresh_reward_rows()

    def preview_rewards(self) -> tuple[str, ...]:
        """Devmode: unlock every reward for this run only, without a code or a ledger write.

        Returns:
            The reward ids newly unlocked.
        """
        added = self.rewards.grant_preview(rewards.REWARD_ORDER)
        self._apply_rewards()
        self._refresh_reward_rows()
        return added
