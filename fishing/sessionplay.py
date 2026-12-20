"""Play-mode input and boat controls: the chart, the well, help, comfort prompts and catnaps.

One of the mixins that make up ``game.Session``. Driving itself (throttle, steering, look)
is in ``Session._simulate``; this module handles the keys that open screens or act on the
boat from play and the chart.
"""

from __future__ import annotations

from . import comfort, kitchen
from .bot import reset as reset_bot, summon as summon_bot
from .dialogue import nearby_npc
from .ui import CHART_ZOOMS, HELP_SPREADS


class PlayMixin:
    """Session mixin: play and chart keys, boat controls, help, comfort prompts and catnaps."""

    def _play_keys(self, keys):
        if "esc" in keys.pressed and self.whale_clock is not None:
            self._skip_whale()
            return
        if "esc" in keys.pressed:
            self.ui.mode = "pause"
            self.ui.pause_i = 0
            self.ui.note = ""
            return
        if "h" in keys.pressed:
            self._open_help("play")
            return
        if "z" in keys.pressed:
            self._start_catnap()
            return
        if "k" in keys.pressed:
            self._open_kitchen()
            return
        if "c" in keys.pressed:
            if nearby_npc(self.state) is None and (self._toggle_settle() or self._place()):
                return
            self._hail()
            return
        if "space" in keys.pressed:
            self._anchor()
        if "q" in keys.pressed:
            self._sail()
        if "v" in keys.pressed:
            self._engine()
        if "r" in keys.pressed:
            self._tow()
        if "t" in keys.pressed:
            err = self.state.cycle_scale()
            if err:
                self.state.toast(err)
        if "g" in keys.pressed:
            err = self.state.use_chime(self.world)
            if err:
                self.state.toast(err)
        if "tab" in keys.pressed:
            self.ui.mode = "map"
        if "j" in keys.pressed:
            self._open_book()
        if "i" in keys.pressed:
            self._open_well()
        if "b" in keys.pressed:
            self._bot()
        if "f" in keys.pressed:
            self._open_set()
        if "e" in keys.pressed:
            self._open_e()
        if "x" in keys.pressed:
            self._cycle_chart_zoom()
        if "p" in keys.pressed:
            self._toggle_camera_view()
        if "u" in keys.pressed:
            self._toggle_hints()
        if "l" in keys.pressed:
            self._sketch()

    def _sketch(self) -> bool:
        """C1: Bot draws what the pencil offers, or stops the drawing under way."""
        from .sketches import press
        return press(self.state, self.world, self._npc_content)

    def _cycle_chart_zoom(self):
        """Step the corner chart to its next CHART_ZOOMS level, back to 1x after the last."""
        zooms = CHART_ZOOMS
        current = self.ui.chart_zoom if self.ui.chart_zoom in zooms else zooms[0]
        self.ui.chart_zoom = zooms[(zooms.index(current) + 1) % len(zooms)]

    def _toggle_camera_view(self):
        """Switch between first and third person, as the Settings Camera view row does, and save.

        The toast names the view now in use, since a hotkey change is easy to miss.
        """
        settings = self.state.v2.setdefault("settings", {})
        third = settings.get("third_person") is not True
        settings["third_person"] = third
        self._recentre_look()
        self.state.toast("Third-person view." if third else "First-person view.")
        self.save()

    def _toggle_hints(self):
        """Show or hide the play control-hint bar, and save the choice with the settings."""
        settings = self.state.v2.setdefault("settings", {})
        settings["hide_hints"] = settings.get("hide_hints") is not True
        self.save()

    def _open_well(self):
        self.ui.mode = "well"
        self.ui.well_i = 0

    def _open_help(self, origin: str):
        self.ui.help_from = origin
        self.ui.help_spread = 0
        self.ui.help_spreads = 0  # counted again by the next draw, at this window's text size
        self.ui.mode = "help"

    def _help_keys(self, keys, dt):
        """Esc or H closes the Field Guide; left or up turns back a spread, right or down on.

        Turns wrap around, by the spread count the guide last drew, which follows the window
        and text size (HELP_SPREADS before the first draw)."""
        if "esc" in keys.pressed or "h" in keys.pressed:
            self.ui.mode = self.ui.help_from
            return
        spreads = self.ui.help_spreads or HELP_SPREADS
        left, up = keys.tap("left", dt), keys.tap("up", dt)
        right, down = keys.tap("right", dt), keys.tap("down", dt)
        if left or up:
            self.ui.help_spread = (self.ui.help_spread - 1) % spreads
        if right or down:
            self.ui.help_spread = (self.ui.help_spread + 1) % spreads

    def _comfort_keys(self, keys, dt):
        choosing_mode = self.ui.mode == "new_mode"
        if not choosing_mode and comfort.mode(self.state.v2) != "old_salt":
            self.ui.mode = "play"
            return
        if "esc" in keys.pressed or (not choosing_mode and "f" in keys.pressed):
            if choosing_mode:
                self.ui.mode = "title"
            else:
                comfort.snooze(self.state.v2, self.ui.needs_kind)
                self.ui.mode = "play"
                self.save()
            return
        field = "new_mode_i" if choosing_mode else "comfort_i"
        if any(keys.tap(key, dt) for key in ("left", "right", "up", "down")):
            setattr(self.ui, field, 1 - getattr(self.ui, field))
        select = self._menu_selected(keys)
        if not select:
            return
        if choosing_mode:
            # The creator comes before the first morning: its Done starts the game (_close_skipper).
            self._open_skipper("new")
            return
        kind, later = self.ui.needs_kind, self.ui.comfort_i == 1
        self.ui.mode = "play"
        if later:
            comfort.snooze(self.state.v2, kind)
        elif kind == "energy":
            self.state.anchored = True
            self._start_catnap()
        elif self.state.v2["pantry"].get("kibble", 0):
            kitchen.snack(self.state)
        self.save()

    def _start_catnap(self, *, forced=False):
        if not self.world_running():
            return False
        before = self.state.game_minutes
        error = self.state.catnap(self.world, forced=forced)
        if error:
            self.state.toast(error)
            return False
        self._record_world_advance(before)
        self.ui.nap_forced = forced
        self.ui.nap_timer = 3.0
        self.ui.mode = "catnap"
        self.save()
        return True

    def _anchor(self):
        self.state.set_anchored(not self.state.anchored)
        self.sound = "anchor_drop" if self.state.anchored else "anchor_up"

    def _sail(self):
        error = self.state.toggle_sail()
        if error:
            self.state.toast(error)
        else:
            self.sound = "sail_up" if self.state.sail_raised else "sail_down"

    def _engine(self):
        error = self.state.toggle_engine()
        if error:
            self.state.toast(error)
        else:
            self.sound = "engine_start" if self.state.engine_on else "engine_stop"

    def _bot(self):
        from .questmarks import scout_targets
        sound = summon_bot(self.state, self.world,
                           scout_targets(self.state, self.world, self._npc_content))
        if sound:
            self.sound = sound

    def _tow(self, toast=True) -> str | None:
        if not self.world_running():
            return None
        before = self.state.game_minutes
        error = self.state.tow_to_landing(self.world)
        if error:
            if toast:
                self.state.toast(error)
            return error
        reset_bot(self.state)
        self._record_world_advance(before)
        return None

    def _map_tow(self):
        """Call a tow from the chart: it advances the world, so run it from play."""
        self.ui.mode = "play"
        error = self._tow(toast=False)
        if error:
            self.ui.mode = "map"
            self.state.toast(error)
