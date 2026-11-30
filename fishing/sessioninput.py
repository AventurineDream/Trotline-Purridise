"""Session input wrappers: headless frame input, menu key aliases, and the driving key sets.

``Keys`` is the input type tests and headless tools pass to ``Session.tick``; the platform's
input object has the same shape. ``MenuKeys`` wraps either while a menu owns input.
Leaf module: the Session mixins import these without importing ``game``.
"""

from __future__ import annotations

DRIVING = {"play"}
MENU_DIRECTIONS = {"up": "w", "down": "s", "left": "a", "right": "d"}
NAVIGATION_KEYS = set(MENU_DIRECTIONS) | set(MENU_DIRECTIONS.values())
DRIVING_KEYS = {"w", "s", "a", "d", "up", "down", "left", "right"}


class Keys:
    """Headless input in UI pixels; pointer edges last for exactly one tick."""

    def __init__(self, pressed=(), held=(), quit=False, focused=True, *,
                 mouse_click=None, mouse_wheel=0, viewport=(1280, 720),
                 mouse_pos=None, mouse_moved=False, resized=False,
                 mouse_delta=(0.0, 0.0)):
        """Create frame input: UI-pixel positions, whole wheel steps, window-width mouse_delta."""
        self.pressed = set(pressed)
        self.held = set(held) | set(pressed)
        self.quit = quit
        self.focused = bool(focused)
        self.mouse_click, self.mouse_wheel, self.viewport = mouse_click, mouse_wheel, viewport
        self.mouse_pos, self.mouse_moved, self.resized = mouse_pos, mouse_moved, resized
        self.mouse_delta = (float(mouse_delta[0]), float(mouse_delta[1]))

    def tap(self, name: str, dt: float) -> bool:
        """Return whether the named key has a press edge; headless input never repeats."""
        return name in self.pressed


class MenuKeys:
    """Arrow/WASD aliases sharing the real input's held-key repeat behavior."""

    def __init__(self, keys):
        self.keys = keys
        self.pointer_only = False
        self.pressed = keys.pressed
        self.held = keys.held
        self.physical_keyboard_pressed = getattr(
            keys, "physical_keyboard_pressed", getattr(keys, "keyboard_pressed", keys.pressed))
        self.physical_keyboard_held = getattr(
            keys, "physical_keyboard_held", getattr(keys, "keyboard_held", keys.held))
        self.physical_keyboard_press_order = getattr(
            keys, "physical_keyboard_press_order",
            getattr(keys, "keyboard_press_order", ()))

    def tap(self, name: str, dt: float) -> bool:
        """Repeat a menu key after ``dt`` seconds unless pointer intent owns navigation."""
        if name not in MENU_DIRECTIONS:
            return self.keys.tap(name, dt)
        if self.pointer_only:
            return False
        arrow = self.keys.tap(name, dt)
        alias = self.keys.tap(MENU_DIRECTIONS[name], dt)
        return arrow or alias

    def __getattr__(self, name):
        return getattr(self.keys, name)
