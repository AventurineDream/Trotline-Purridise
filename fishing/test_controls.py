"""Controls regressions: the camera and hint-bar hotkeys, their saves, and the hint bar.

Covers #220 (first/third person hotkey, remappable), and #225 (control hints that follow the
bindings, name the throttle, steering, pause and engine keys, and can be hidden with a
remappable key). Pointer confinement (#224) is in test_pointer_grab.
"""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from .game import Session
from .gamepad import (
    ACTION_ALIASES, ACTION_SYMBOLS, BUTTON_ACTIONS, BUTTON_LEFTSTICK, DEFAULT_KEY_BINDINGS,
    default_key_bindings, normalize_key_bindings, set_key_binding,
)
from .platform import Input, Text
from .savepaths import merge_v2_defaults
from .sim import State
from .ui import (
    KEY_ACTION_LABELS, UI, UIState, _glyph, pad_hint_phrases, play_hint_phrases,
)
from .world import World


def shared_only_by_aliases(bindings: dict[str, str]) -> bool:
    """True when every key is bound to one action, or to members of one alias group.

    Args:
        bindings: Normalized key bindings, action name to physical key.
    Returns:
        False when two actions outside a single ACTION_ALIASES group share a key.
    """
    for key in set(bindings.values()):
        actions = {action for action, bound in bindings.items() if bound == key}
        if len(actions) > 1 and not any(actions <= set(group) for group in ACTION_ALIASES):
            return False
    return True


def hint_geometry(w: int, h: int) -> tuple[int, int]:
    """Font size and widest hint line for a w x h play frame, mirroring UI._hud.

    Args:
        w: Frame width in pixels.
        h: Frame height in pixels.
    Returns:
        (small, max_w): the small HUD font size in pixels and the bar's widest line in pixels.
    """
    unit = h / 720
    small = max(11, int(12 * unit))
    margin = max(12, int(26 * unit))
    return small, w - 2 * margin - 24


class KeyDefaultChecks(unittest.TestCase):
    def test_new_actions_have_free_default_keys_and_labels(self):
        self.assertEqual(DEFAULT_KEY_BINDINGS["camera_view"], "p")
        self.assertEqual(DEFAULT_KEY_BINDINGS["hide_hints"], "u")
        self.assertEqual(list(DEFAULT_KEY_BINDINGS.values()).count("p"), 1)
        self.assertEqual(list(DEFAULT_KEY_BINDINGS.values()).count("u"), 1)
        self.assertIn("camera_view", ACTION_SYMBOLS)
        self.assertIn("hide_hints", ACTION_SYMBOLS)
        self.assertIn("Camera", KEY_ACTION_LABELS["camera_view"])
        self.assertIn("Hide", KEY_ACTION_LABELS["hide_hints"])

    def test_defaults_do_not_share_keys_outside_alias_groups(self):
        self.assertTrue(shared_only_by_aliases(default_key_bindings()))

    def test_pad_left_stick_click_is_the_hint_toggle(self):
        self.assertEqual(BUTTON_ACTIONS[BUTTON_LEFTSTICK], ("u",))

    def test_remapping_the_camera_key_moves_it_and_stays_unshared(self):
        bindings = set_key_binding(None, "camera_view", "y")
        self.assertEqual(bindings["camera_view"], "y")
        self.assertTrue(shared_only_by_aliases(bindings))


class SavedBindingChecks(unittest.TestCase):
    def test_old_save_keeps_a_key_the_player_gave_to_another_action(self):
        # A save from before #220/#225 that had given 'p' to throttle: the newcomer camera
        # action must not steal it, so one press never fires two actions.
        old = {action: key for action, key in default_key_bindings().items()
               if action not in ("camera_view", "hide_hints")}
        old["throttle_up"] = "p"
        bindings = normalize_key_bindings(old)
        self.assertEqual(bindings["throttle_up"], "p")
        self.assertNotEqual(bindings["camera_view"], "p")
        self.assertTrue(shared_only_by_aliases(bindings))

    def test_old_save_without_the_new_keys_gets_the_defaults(self):
        old = {action: key for action, key in default_key_bindings().items()
               if action not in ("camera_view", "hide_hints")}
        bindings = normalize_key_bindings(old)
        self.assertEqual(bindings["camera_view"], "p")
        self.assertEqual(bindings["hide_hints"], "u")

    def test_hide_hints_setting_defaults_shown_and_rejects_malformed_values(self):
        self.assertIs(merge_v2_defaults(None, {})["settings"]["hide_hints"], False)
        malformed = merge_v2_defaults(None, {"settings": {"hide_hints": "yes"}})
        self.assertIs(malformed["settings"]["hide_hints"], False)


class SessionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World()

    def make_session(self):
        temp = tempfile.TemporaryDirectory(prefix="trotline-controls-")
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "save.json"
        session = Session(self.world, path, State.new(self.world, seed=31), False)
        session.ui.mode = "play"
        session.state.anchored = False
        return session

    def press(self, session, key):
        """Press a physical key for one tick, through the same remapping as the real loop."""
        keys = Input()
        keys.keyboard_pressed = {key}
        keys.keyboard_held = {key}
        keys.pressed = {key}
        keys.held = {key}
        session.tick(keys, 0.05)


class CameraHotkeyChecks(SessionChecks):
    def test_p_toggles_first_and_third_person_and_names_the_view(self):
        session = self.make_session()
        self.assertIsNot(session.state.v2["settings"]["third_person"], True)
        self.press(session, "p")
        self.assertIs(session.state.v2["settings"]["third_person"], True)
        self.assertIn("Third-person view.", [text for text, _ in session.state.toasts])
        self.press(session, "p")
        self.assertIs(session.state.v2["settings"]["third_person"], False)
        self.assertIn("First-person view.", [text for text, _ in session.state.toasts])

    def test_camera_choice_is_saved_and_reloaded(self):
        session = self.make_session()
        self.press(session, "p")
        loaded = State.load(session.save_path, self.world)
        self.assertIs(loaded.v2["settings"]["third_person"], True)

    def test_remapped_camera_key_toggles_and_the_old_key_does_nothing(self):
        session = self.make_session()
        session.state.v2["settings"]["key_bindings"] = set_key_binding(
            session.state.v2["settings"]["key_bindings"], "camera_view", "y")
        self.press(session, "y")
        self.assertIs(session.state.v2["settings"]["third_person"], True)
        self.press(session, "p")
        self.assertIs(session.state.v2["settings"]["third_person"], True)


class HideHintsChecks(SessionChecks):
    def test_u_hides_and_shows_the_hints_and_saves_the_choice(self):
        session = self.make_session()
        self.assertIs(session.state.v2["settings"]["hide_hints"], False)
        self.press(session, "u")
        self.assertIs(session.state.v2["settings"]["hide_hints"], True)
        loaded = State.load(session.save_path, self.world)
        self.assertIs(loaded.v2["settings"]["hide_hints"], True)
        self.press(session, "u")
        self.assertIs(session.state.v2["settings"]["hide_hints"], False)


class HintPhraseChecks(unittest.TestCase):
    def test_keyboard_phrases_name_the_bound_keys(self):
        bindings = normalize_key_bindings(None)
        phrases = play_hint_phrases(bindings, fuelled=True, sailing=False)
        self.assertIn(f"{_glyph(bindings['throttle_up'])}/{_glyph(bindings['throttle_down'])} Throttle",
                      phrases)
        self.assertIn(f"{_glyph(bindings['steer_left'])}/{_glyph(bindings['steer_right'])} Steer",
                      phrases)
        self.assertIn(f"{_glyph(bindings['pause'])} Pause", phrases)
        self.assertIn(f"{_glyph(bindings['engine'])} Engine", phrases)
        self.assertIn(f"{_glyph(bindings['camera_view'])} Camera", phrases)
        self.assertIn(f"{_glyph(bindings['hide_hints'])} Hide hints", phrases)

    def test_remapped_throttle_shows_the_new_key(self):
        bindings = set_key_binding(None, "throttle_up", "i")
        phrases = play_hint_phrases(bindings, fuelled=False, sailing=False)
        self.assertIn("I/S Throttle", phrases)
        self.assertNotIn("W/S Throttle", phrases)

    def test_engine_phrase_follows_the_boat_and_sail_replaces_tow(self):
        bindings = normalize_key_bindings(None)
        unfuelled = play_hint_phrases(bindings, fuelled=False, sailing=False)
        self.assertFalse(any(phrase.endswith(" Engine") for phrase in unfuelled))
        sailing = play_hint_phrases(bindings, fuelled=True, sailing=True)
        self.assertIn(f"{_glyph(bindings['sail'])} Sail", sailing)
        self.assertIn(f"{_glyph(bindings['check_or_land'])} Landing", sailing)
        self.assertFalse(any(phrase.endswith(" Tow") for phrase in sailing))
        under_way = play_hint_phrases(bindings, fuelled=True, sailing=False)
        self.assertIn(f"{_glyph(bindings['tow'])} Tow", under_way)
        self.assertFalse(any(phrase.endswith(" Sail") for phrase in under_way))

    def test_pad_phrases_name_the_pad_buttons_and_the_engine_route(self):
        fuelled = pad_hint_phrases(fuelled=True)
        self.assertIn("LS click Hide hints", fuelled)
        self.assertIn("Start Pause, Engine", fuelled)
        self.assertIn("Start Pause", pad_hint_phrases(fuelled=False))
        self.assertNotIn("Start Pause, Engine", pad_hint_phrases(fuelled=False))


class HintLayoutChecks(SessionChecks):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.ui = UI(Text(), cls.world)

    def hud_top(self, w, h, *, device="keyboard"):
        """Draw the play HUD at w x h and return the top edge of the hint bar in pixels."""
        session = self.make_session()
        frame = np.zeros((h, w, 3), np.uint8)
        return self.ui._hud(frame, session.state, UIState(mode="play", input_device=device))

    def hint_lines(self, w, h, *, hidden=False, device="keyboard"):
        """The hint lines and bar height that _hud would use at w x h."""
        state = self.make_session().state
        state.v2["settings"]["hide_hints"] = hidden
        small, max_w = hint_geometry(w, h)
        return self.ui._control_hints(state, UIState(input_device=device),
                                      normalize_key_bindings(None), small, max_w)

    def test_hint_lines_fit_the_width_at_small_and_large_play_sizes(self):
        for w, h in ((480, 270), (960, 540)):
            with self.subTest(size=(w, h)):
                small, max_w = hint_geometry(w, h)
                lines, block_h = self.hint_lines(w, h)
                self.assertTrue(lines)
                for line in lines:
                    self.assertLessEqual(self.ui._measure(line, small, "sans"), max_w, line)
                self.assertGreater(block_h, 0)

    def test_a_long_bar_wraps_between_phrases_and_never_inside_one(self):
        phrases = play_hint_phrases(normalize_key_bindings(None), fuelled=True, sailing=False)
        lines = self.ui._wrap_phrases(phrases, 11, 200)
        self.assertGreater(len(lines), 1)
        rejoined = "  ·  ".join(lines)
        for phrase in phrases:
            self.assertIn(phrase, rejoined)

    def test_hud_places_the_hint_bar_inside_the_frame_at_both_sizes(self):
        for w, h in ((480, 270), (960, 540)):
            with self.subTest(size=(w, h)):
                top = self.hud_top(w, h)
                self.assertGreaterEqual(top, 0)
                self.assertLess(top, h)

    def test_hidden_hints_leave_one_chip_naming_the_show_key(self):
        bindings = normalize_key_bindings(None)
        state = self.make_session().state
        state.v2["settings"]["hide_hints"] = True
        lines, _ = self.ui._control_hints(state, UIState(input_device="keyboard"),
                                          bindings, 11, 400)
        self.assertEqual(lines, [f"{_glyph(bindings['hide_hints'])}  Show hints"])
        pad_lines, _ = self.ui._control_hints(state, UIState(input_device="gamepad"),
                                              bindings, 11, 400)
        self.assertEqual(pad_lines, ["LS click  Show hints"])

    def test_hidden_bar_is_never_taller_than_the_shown_bar(self):
        for w, h in ((480, 270), (960, 540)):
            with self.subTest(size=(w, h)):
                _, shown_h = self.hint_lines(w, h)
                hidden, hidden_h = self.hint_lines(w, h, hidden=True)
                self.assertEqual(len(hidden), 1)
                self.assertLessEqual(hidden_h, shown_h)

    def test_a_bar_too_tall_for_its_room_drops_phrases_but_keeps_the_hide_key(self):
        # Wide fonts at 320x180 used to wrap the bar so tall the chart left the frame.
        state = self.make_session().state
        bindings = normalize_key_bindings(None)
        lines, block_h = self.ui._control_hints(state, UIState(input_device="keyboard"),
                                                bindings, 11, 120, 45)
        self.assertLessEqual(block_h, 45)
        self.assertTrue(lines[-1].endswith(f"{_glyph(bindings['hide_hints'])} Hide hints"), lines)
        self.assertTrue(lines[0].startswith(play_hint_phrases(bindings, fuelled=True, sailing=False)[0]))

    def test_the_play_hud_draws_at_the_smallest_window(self):
        # The bar stays within its quarter of the height (12 px is the margin below it).
        self.assertGreaterEqual(self.hud_top(320, 180), 180 - 12 - 180 // 4)


if __name__ == "__main__":
    unittest.main()
