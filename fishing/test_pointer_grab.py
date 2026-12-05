"""Pointer confinement in play (#224): the run loop's cursor policy and the SDL grab call.

Play hides the pointer and keeps it inside the window; menus show it and release it; losing
focus releases the grab. The policy is checked with a stand-in platform, and the SDL call is
checked against the linked SDL when it provides the mouse-only grab.
"""

import os
import unittest
from ctypes import c_int, c_void_p
from types import SimpleNamespace
from unittest.mock import Mock, patch

from .platform import Platform
from .runloop import _sync_pointer
from .ui import UIState


class PointerConfinementChecks(unittest.TestCase):
    def sync(self, mode, *, focused=True, whale_return=False):
        platform = Mock()
        ui = UIState(mode=mode, whale_return=whale_return)
        _sync_pointer(platform, SimpleNamespace(ui=ui, focused=focused))
        return platform

    def test_play_with_focus_hides_the_pointer_and_confines_it(self):
        platform = self.sync("play")
        platform.set_pointer_visible.assert_called_once_with(False)
        platform.set_pointer_grab.assert_called_once_with(True)
        # Relative motion: a sweep never stops at the window edge, so the orbit goes round.
        platform.set_pointer_relative.assert_called_once_with(True)

    def test_play_without_focus_releases_the_grab(self):
        platform = self.sync("play", focused=False)
        platform.set_pointer_grab.assert_called_once_with(False)
        platform.set_pointer_relative.assert_called_once_with(False)

    def test_menus_show_the_pointer_and_release_it(self):
        for mode in ("pause", "settings", "journal", "help", "title", "chart"):
            with self.subTest(mode=mode):
                platform = self.sync(mode)
                platform.set_pointer_visible.assert_called_once_with(True)
                platform.set_pointer_grab.assert_called_once_with(False)
                platform.set_pointer_relative.assert_called_once_with(False)

    def test_whale_return_shows_the_pointer_but_keeps_play_confined(self):
        platform = self.sync("play", whale_return=True)
        platform.set_pointer_visible.assert_called_once_with(True)
        platform.set_pointer_grab.assert_called_once_with(True)
        platform.set_pointer_relative.assert_called_once_with(False)  # its skip button is clicked


class PlatformGrabChecks(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {
            "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy",
        })
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.platform = Platform(32, 32, graphics=False)
        self.addCleanup(self.platform.close)

    def test_grab_calls_sdl_only_when_the_state_changes(self):
        original = self.platform._set_mouse_grab
        if original is None:
            self.skipTest("linked SDL predates SDL_SetWindowMouseGrab")
        with patch.object(self.platform, "_set_mouse_grab", wraps=original) as spy:
            self.platform.set_pointer_grab(True)
            self.platform.set_pointer_grab(True)
            self.assertEqual(spy.call_count, 1)
            self.platform.set_pointer_grab(False)
            self.assertEqual(spy.call_count, 2)

    def test_grab_reaches_the_window_through_sdl(self):
        if self.platform._set_mouse_grab is None or not hasattr(
                self.platform.sdl, "SDL_GetWindowMouseGrab"):
            self.skipTest("linked SDL predates SDL_GetWindowMouseGrab")
        getter = self.platform.sdl.SDL_GetWindowMouseGrab
        getter.argtypes = [c_void_p]
        getter.restype = c_int
        self.platform.set_pointer_grab(True)
        self.assertEqual(getter(self.platform.window), 1)
        self.platform.set_pointer_grab(False)
        self.assertEqual(getter(self.platform.window), 0)

    def test_relative_mode_calls_sdl_only_when_the_state_changes(self):
        original = self.platform._set_relative
        if original is None:
            self.skipTest("linked SDL has no SDL_SetRelativeMouseMode")
        with patch.object(self.platform, "_set_relative", wraps=original) as spy:
            self.platform.set_pointer_relative(True)
            self.platform.set_pointer_relative(True)
            self.assertEqual(spy.call_count, 1)
            self.platform.set_pointer_relative(False)
            self.assertEqual(spy.call_count, 2)

    def test_releasing_the_grab_releases_relative_mode(self):
        spy = Mock(return_value=0)
        with patch.object(self.platform, "_set_relative", spy):
            self.platform.set_pointer_relative(True)
            self.platform.set_pointer_grab(False)
        self.assertEqual([c.args for c in spy.call_args_list], [(1,), (0,)])
        self.assertFalse(self.platform._pointer_relative)

    def test_relative_mode_is_a_noop_without_the_sdl_symbol(self):
        platform = Platform.__new__(Platform)
        platform._set_relative = None
        platform._pointer_relative = None
        platform.set_pointer_relative(True)
        self.assertIsNone(platform._pointer_relative)

    def test_grab_is_a_noop_without_the_sdl_symbol(self):
        platform = Platform.__new__(Platform)
        platform._set_mouse_grab = None
        platform._pointer_grabbed = None
        platform.set_pointer_grab(True)
        self.assertIsNone(platform._pointer_grabbed)


if __name__ == "__main__":
    unittest.main()
