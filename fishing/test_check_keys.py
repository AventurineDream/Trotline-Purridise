"""Line-check shortcuts: Tab resolves catches, Shift rebaits bare hooks, Q pulls the line."""

from __future__ import annotations

import math
from pathlib import Path
import tempfile
import unittest

from .game import Session
from .gamepad import set_key_binding, session_input
from .sessioninput import Keys
from .sim import Catch, State
from .ui import check_rows
from .world import World


class CheckShortcuts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.state = State.new(self.world, seed=71)
        self.session = Session(self.world, Path(temporary.name) / "save.json", self.state, False)
        self.session.ui.mode = "play"
        self.set_line_with_a_fish_and_a_bare_hook()
        self.session.ui.mode, self.session.ui.check_line, self.session.ui.check_i = "check", 0, 0

    def set_line_with_a_fish_and_a_bare_hook(self):
        state, world = self.state, self.world
        slip = world.slip
        for radius in (90, 110, 130, 70):
            for k in range(24):
                state.x = slip.ox + radius * math.sin(k * 0.2618)
                state.z = slip.oz + radius * math.cos(k * 0.2618)
                state.speed = 0.0
                if world.navigable(state.x, state.z) and state.try_set(world, 0, "worm") is None:
                    line = state.lines[-1]
                    line.hooks[0].baited = False
                    line.hooks[0].catch = Catch("bluegill", 0.8, 1.0, 0.0, line.zone, "worm", 8.0)
                    line.hooks[1].baited = False
                    self.assertEqual(line.bare_hooks(), 1)
                    return
        self.fail("no legal place to set a line")

    def press(self, *keys, gamepad=False):
        keys_in = Keys(pressed=set(keys))
        if gamepad:
            keys_in.gamepad_pressed = set(keys)
        self.session._keys(keys_in, 0.05)

    def row_kind(self):
        rows = check_rows(self.state, self.session.ui.check_line)
        return rows[self.session.ui.check_i].kind

    def test_tab_resolves_the_catches(self):
        self.press("tab")
        line = self.state.lines[0]
        self.assertIsNone(line.hooks[0].catch)
        self.assertEqual([c.species for c in self.state.well], ["bluegill"])
        self.assertEqual(self.session.ui.mode, "check")
        self.assertEqual(self.row_kind(), "take_all")

    def test_shift_rebaits_the_bare_hooks(self):
        worms = self.state.bait.get("worm", 0)
        for key in ("shift", "rshift"):
            with self.subTest(key=key):
                self.press(key)
                self.assertEqual(self.state.lines[0].bare_hooks(), 0)
                self.assertEqual(self.row_kind(), "rebait")
                self.state.lines[0].hooks[1].baited = False  # bare again for the other Shift
        self.assertLess(self.state.bait.get("worm", 0), worms)
        self.assertEqual(self.session.ui.mode, "check")

    def test_q_pulls_the_line(self):
        held = len(self.state.held)
        self.press("q")
        self.assertEqual(self.state.lines, [])
        self.assertEqual(len(self.state.held), held + 1)
        self.assertEqual(self.session.ui.mode, "play")
        self.assertEqual(self.session.sound, "line_pull")

    def test_a_refusal_shows_its_reason(self):
        self.state.lines[0].hooks[1].baited = True  # nothing bare
        self.press("shift")
        self.assertIn("Nothing bare", self.session.ui.note)
        self.assertEqual(self.session.sound, "error")

    def test_the_pads_back_button_does_not_resolve_catches(self):
        self.press("tab", gamepad=True)
        self.assertIsNotNone(self.state.lines[0].hooks[0].catch)
        self.assertEqual(self.session.ui.mode, "check")

    def test_the_shortcuts_follow_rebound_chart_idle_and_sail_keys(self):
        bindings = set_key_binding(None, "sail", "o")
        physical = Keys(pressed={"o"})
        physical.keyboard_pressed, physical.keyboard_held = {"o"}, {"o"}
        physical.device = "keyboard"
        self.session._keys(session_input(physical, bindings, {}), 0.05)
        self.assertEqual(self.state.lines, [])
        self.assertEqual(self.session.ui.mode, "play")

    def test_the_footer_names_the_keys(self):
        from .platform import Text
        from .ui import UI
        import numpy as np
        text = Text()
        self.addCleanup(text.close)
        painter = UI(text, self.world)
        seen = []
        painter._text = lambda frame, value, *a, **k: seen.append(value)
        painter._check(np.zeros((720, 1280, 3), np.uint8), self.state, self.session.ui)
        self.assertTrue(any("Tab resolve" in s and "Shift rebait" in s and "Q pull" in s
                            for s in seen), seen)


if __name__ == "__main__":
    unittest.main()
