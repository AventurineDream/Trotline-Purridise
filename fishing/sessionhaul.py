"""Setting, checking and hauling lines on the Session, and legendary encounters.

One of the mixins that make up ``game.Session``. Line and hook rules live in ``sim.py``,
haul pacing in ``haul.py`` and encounter staging in ``encounter.py``; this module handles
those screens' input and the order of hooks during a haul.
"""

from __future__ import annotations

from . import comfort, encounter
from .data import BAITS
from .haul import haul_cadence
from .ui import check_rows

# Check-screen shortcuts, in canonical keys (the chart, idle and sail keys), to row kinds.
CHECK_SHORTCUTS = (({"tab"}, "take_all"), ({"shift", "rshift"}, "rebait"), ({"q"}, "pull"))


class HaulMixin:
    """Session mixin: set, check and haul screens, and legendary encounters during a haul."""

    def _open_set(self):
        if abs(self.state.speed) > 0.5:
            self.state.toast("Idle the boat before you set.")
            return
        if not self.state.held:
            self.state.toast("Every line you own is already in the water.")
            return
        # Issue #152: restricted water warns here, before the bait menu opens.
        # Any held line that fits opens the menu; the chosen line is re-checked
        # on confirm inside try_set.
        zone_error = None
        for held in self.state.held:
            zone_error = self.state.line_zone_error(self.world, held.hooks)
            if zone_error is None:
                break
        if zone_error is not None:
            self.state.toast(zone_error, 5.0)
            return
        self.ui.mode = "setbait"
        self.ui.set_line = 0
        prefer = self.state.preferred_bait
        self.ui.set_bait = next((i for i, b in enumerate(BAITS) if b.id == prefer), 0)
        self.ui.set_sections = 1
        self.ui.set_section = 0
        self.ui.set_section_baits = (self.ui.set_bait,) * 3
        self.ui.note = ""

    def _set_keys(self, keys, dt):
        if "esc" in keys.pressed or not self.state.held:
            self.ui.mode = "play"
            return
        if keys.tap("left", dt):
            self.ui.set_line = (self.ui.set_line - 1) % len(self.state.held)
            self.ui.note = ""
        if keys.tap("right", dt):
            self.ui.set_line = (self.ui.set_line + 1) % len(self.state.held)
            self.ui.note = ""
        section_baits = list(self.ui.set_section_baits)
        old_sections = self.ui.set_sections
        if "q" in keys.pressed or "g" in keys.pressed:
            self.ui.set_sections = self.ui.set_sections % 3 + 1
            for i in range(old_sections, self.ui.set_sections):
                section_baits[i] = self.ui.set_bait
            self.ui.set_section %= self.ui.set_sections
            self.ui.set_bait = section_baits[self.ui.set_section]
            self.ui.set_section_baits = tuple(section_baits)
            self.ui.note = ""
        if "tab" in keys.pressed:
            self.ui.set_section = (self.ui.set_section + 1) % self.ui.set_sections
            self.ui.set_bait = section_baits[self.ui.set_section]
            self.ui.note = ""
        if keys.tap("up", dt):
            self.ui.set_bait = (self.ui.set_bait - 1) % len(BAITS)
            section_baits[self.ui.set_section] = self.ui.set_bait
            self.ui.set_section_baits = tuple(section_baits)
            self.ui.note = ""
        if keys.tap("down", dt):
            self.ui.set_bait = (self.ui.set_bait + 1) % len(BAITS)
            section_baits[self.ui.set_section] = self.ui.set_bait
            self.ui.set_section_baits = tuple(section_baits)
            self.ui.note = ""
        for i, name in enumerate("123456789"[:len(BAITS)]):
            if name in keys.pressed:
                self.ui.set_bait = i
                section_baits[self.ui.set_section] = self.ui.set_bait
                self.ui.set_section_baits = tuple(section_baits)
                self.ui.note = ""
        if self._menu_selected(keys):
            baits = [BAITS[index % len(BAITS)].id
                     for index in self.ui.set_section_baits[:self.ui.set_sections]]
            err = self.state.try_set(self.world, self.ui.set_line, baits)
            if err:
                self.ui.note = err
                self.sound = "error"
                return
            self.ui.mode = "play"
            self.sound = "splash"
            return

    def _check_keys(self, keys, dt):
        if "esc" in keys.pressed or self.ui.check_line >= len(self.state.lines):
            self.ui.mode = "play"
            return
        rows = check_rows(self.state, self.ui.check_line)
        if not rows:
            self.ui.mode = "play"
            return
        shortcut = self._check_shortcut(keys)
        if shortcut is not None:
            # Jump the cursor to the action's row too, so the screen shows what was done.
            self.ui.check_i = next(i for i, row in enumerate(rows) if row.kind == shortcut)
            self.sound = self._check_act(rows[self.ui.check_i]) or self.sound
            return
        if keys.tap("up", dt):
            self.ui.check_i = (self.ui.check_i - 1) % len(rows)
            self.ui.note = ""
        if keys.tap("down", dt):
            self.ui.check_i = (self.ui.check_i + 1) % len(rows)
            self.ui.note = ""
        selected = rows[self.ui.check_i % len(rows)]
        if (selected.kind == "hook" and keys.pressed & {"left", "right"}) or self._menu_selected(keys):
            self.sound = self._check_act(selected) or self.sound

    @staticmethod
    def _check_shortcut(keys):
        """The check-screen action a keyboard shortcut asks for, or None.

        Tab resolves catches, Shift rebaits bare hooks and Q pulls the line. They are the
        chart, idle and sail keys, so they follow those bindings. Keyboard only: the pad's
        Back button also sends Tab, and on the pad these stay rows you pick with A.
        """
        pressed = set(keys.pressed) - set(getattr(keys, "gamepad_pressed", ()))
        for names, kind in CHECK_SHORTCUTS:
            if pressed & names:
                return kind
        return None

    def _check_act(self, row):
        index = self.ui.check_line
        if row.kind == "hook":
            err = self.state.toggle_catch_disposition(index, int(row.arg))
            if err:
                self.ui.note = err
                return "error"
            catch = self.state.lines[index].hooks[int(row.arg)].catch
            self.ui.note = ("Marked for Release." if catch and catch.disposition == "release"
                            else "Marked to Keep.")
            self.save()
            return "click"
        if row.kind == "take_all":
            msg = self.state.take_all(index)
            self.ui.note = "" if msg.startswith("Resolved") else msg
            if msg.startswith("Resolved"):
                self.save()
            return "click" if msg.startswith("Resolved") else "error"
        if row.kind == "rebait":
            err = self.state.rebait(index)
            if err:
                return self._fail(err)
            self.ui.note = ""
            return "click"
        if row.kind == "pull":
            err = self.state.pull_line(index)
            if err:
                return self._fail(err)
            self.ui.mode = "play"
            self.save()
            return "line_pull"
        return None

    def _open_e(self):
        status = self.state.slip_status(self.world)
        if status == "docked" and abs(self.state.speed) < 0.45:
            self.ui.mode = "shop"
            self.ui.shop_tab = 0
            self.ui.shop_i = 0
            self.ui.note = ""
            return
        if status == "slip":
            self.state.toast("Nose up to the dock.")
            return
        nearest = self.state.nearest_line()
        if nearest is not None and abs(self.state.speed) < 1.4:
            self.ui.mode = "haul"
            self.ui.check_line = nearest
            self.ui.check_i = 0
            self.ui.haul_index = 0
            self.ui.haul_timer = 0.0
            self.ui.haul_phase = "rise"
            self.ui.haul_phase_timer = 0.0
            self.ui.haul_badge_enabled = True
            self.ui.haul_legendary = ""
            self.ui.haul_encounter_only = False
            self.ui.note = ""
            if self.state.prepare_catch_dispositions(nearest):
                self.ui.note = "The livewell is full. I picked the smallest to swim home. You can change that."
            line = self.state.lines[nearest]
            self.ui.haul_picnic_factor = comfort.haul_factor(self.state)
            self.ui.haul_picnic_started = False
            catches_on_line = {}
            for hook in line.hooks:
                if hook.catch is not None:
                    catches_on_line[hook.catch.species] = catches_on_line.get(hook.catch.species, 0) + 1
            self.ui.haul_counts_before = {
                species: max(0, int(record.get("count", 0)) - catches_on_line.get(species, 0))
                for species, record in self.state.journal.items()
                if isinstance(record, dict)
            }
            self.state.emit_quest_event({
                "type": "line.check",
                "lake_id": self.state.lake_id,
                "zone_id": f"{self.state.lake_id}:{line.zone}",
                "line_id": line.line_id,
                "game_minute": self.state.game_minutes,
                "active_game_minute": self.state.narrative.active_play_game_minutes,
                "bait_sections": list(line.bait_sections),
                "eligible_catch_records": [
                    {
                        "species_id": hook.catch.species,
                        "source_line_id": line.line_id,
                        "lake_id": self.state.lake_id,
                        "source_zone_id": f"{self.state.lake_id}:{line.zone}",
                        "bait_id": hook.catch.bait,
                        "bait_sections": list(line.bait_sections),
                        "catch_game_minute": hook.catch.catch_game_minute,
                    }
                    for hook in line.hooks if hook.catch is not None
                ],
            })
            if line.zone == "current" and self.state.owns_tool("zero_g_winch"):
                # The winch held this line against the current while it soaked.
                self.state.emit_tool_use(self.world, "zero_g_winch", line.zone)
            settings = self.state.v2.get("settings", {}) if isinstance(self.state.v2, dict) else {}
            if settings.get("haul_speed") == "instant":
                self._start_haul_perk(line)
                first = next((i for i, hook in enumerate(line.hooks) if encounter.is_legendary(hook.catch)
                              and not encounter.presented(self.state.v2, hook.catch.species)), None)
                if first is not None:
                    # Instant hauls skip to the summary, but a legendary's first scene still plays (02 §7.2).
                    self.ui.haul_index = first
                    self.ui.haul_encounter_only = True
                    self._begin_encounter(line.hooks[first])
                    return
                self.ui.mode = "check"
            return
        self.state.toast("Nothing here to check.")

    def _start_haul_perk(self, line):
        if self.ui.haul_picnic_started or not line.hooks:
            return
        before = comfort.active_buff(self.state)
        self.ui.haul_picnic_factor = comfort.begin_haul(self.state, line)
        self.ui.haul_picnic_started = True
        if before and before.effect in {"quick_haul", "keep_bait", "shiny_credit"}:
            self.save()

    def _haul_keys(self, keys, dt: float) -> None:
        if not self.focused:
            return
        index = self.ui.check_line
        if index < 0 or index >= len(self.state.lines):
            self.ui.mode = "play"
            return
        line = self.state.lines[index]
        if not line.hooks:
            self.ui.mode = "check"
            return
        if self.ui.haul_phase == "encounter" and self.ui.haul_index < len(line.hooks):
            self._encounter_keys(keys, dt, line.hooks[self.ui.haul_index])
            return
        if "esc" in keys.pressed:
            self._start_haul_perk(line)
            self.ui.mode = "check"
            self.ui.check_i = 0
            self.ui.haul_legendary = ""
            self.ui.haul_encounter_only = False
            return

        settings = self.state.v2.get("settings", {}) if isinstance(self.state.v2, dict) else {}
        speed = settings.get("haul_speed", "normal")
        if speed not in {"normal", "quick", "instant"}:
            speed = "normal"
        if speed == "instant" and not self.ui.haul_encounter_only:
            self._start_haul_perk(line)
            first = next((i for i, hook in enumerate(line.hooks)
                          if encounter.is_legendary(hook.catch)
                          and not encounter.presented(self.state.v2, hook.catch.species)), None)
            if first is None:
                self.ui.mode = "check"
                self.ui.check_i = 0
            else:
                # Instant skips ordinary hooks, but never a legendary's first scene (02 §7.2).
                self.ui.haul_index = first
                self.ui.haul_encounter_only = True
                self._begin_encounter(line.hooks[first])
            return
        cadence = haul_cadence(self.state) * self.ui.haul_picnic_factor
        multiplier = 3.0 if "e" in keys.held else 1.0
        step = max(0.0, float(dt)) * multiplier
        if self.ui.haul_index >= len(line.hooks):
            self.ui.mode = "check"
            self.ui.check_i = 0
            return
        if self.ui.haul_phase == "card" and (
                keys.pressed - {"e"} or getattr(keys, "mouse_click", None) is not None):
            # A legendary's framed book page must remain readable before it advances.
            if not (encounter.is_legendary(line.hooks[self.ui.haul_index].catch)
                    and self.ui.haul_phase_timer < encounter.PAGE_SETTLE_S):
                self._next_haul_hook()
                return
        remaining = step
        for _ in range(len(line.hooks) * 3 + 4):
            if remaining <= 1e-9 or self.ui.mode != "haul":
                return
            if self.ui.haul_index >= len(line.hooks):
                self.ui.mode = "check"
                self.ui.check_i = 0
                return
            hook = line.hooks[self.ui.haul_index]
            if self.ui.haul_phase == "encounter":
                return
            if self.ui.haul_phase == "card":
                hold = encounter.PHOTO_S if encounter.is_legendary(hook.catch) else 1.2
                needed = max(0.0, hold - self.ui.haul_phase_timer)
                used = min(remaining, needed)
                self.ui.haul_phase_timer += used
                remaining -= used
                if self.ui.haul_phase_timer + 1e-9 >= hold:
                    self._next_haul_hook()
                    continue
                return
            if self.ui.haul_phase == "surface":
                needed = max(0.0, 0.24 - self.ui.haul_phase_timer)
                used = min(remaining, needed)
                self.ui.haul_phase_timer += used
                remaining -= used
                if self.ui.haul_phase_timer + 1e-9 >= 0.24:
                    self.ui.haul_phase = "card"
                    self.ui.haul_phase_timer = 0.0
                    if hook.catch is not None:
                        self.ui.haul_badge_enabled = not hook.catch.haul_seen
                        hook.catch.haul_seen = True
                    continue
                return
            needed = max(0.0, cadence - self.ui.haul_timer)
            used = min(remaining, needed)
            self.ui.haul_timer += used
            remaining -= used
            if self.ui.haul_timer + 1e-9 < cadence:
                return
            self._start_haul_perk(line)
            if encounter.is_legendary(hook.catch):
                self._begin_encounter(hook)
                return
            if hook.catch is not None:
                self.ui.haul_timer = cadence
                self.ui.haul_phase = "surface"
                self.ui.haul_phase_timer = 0.0
            else:
                self._next_haul_hook()

    def _begin_encounter(self, hook) -> None:
        """The haul slows into the legendary's calm scene (V1-37, 02 §7.2)."""
        self.ui.mode = "haul"
        self.ui.haul_phase = "encounter"
        self.ui.haul_phase_timer = 0.0
        self.ui.haul_timer = haul_cadence(self.state) * self.ui.haul_picnic_factor
        self.ui.haul_legendary = hook.catch.species

    def _encounter_keys(self, keys, dt: float, hook) -> None:
        """Run the encounter clock; only a repeat allows key/click skipping or E hurrying."""
        if not encounter.is_legendary(hook.catch):
            self._next_haul_hook()
            return
        legendary_id = hook.catch.species
        repeat = encounter.presented(self.state.v2, legendary_id)
        if repeat and (keys.pressed - {"e"} or getattr(keys, "mouse_click", None) is not None):
            self._finish_encounter(hook)
            return
        t0 = self.ui.haul_phase_timer
        step = max(0.0, float(dt)) * (3.0 if repeat and "e" in keys.held else 1.0)
        self.ui.haul_phase_timer = min(encounter.SCENE_S, t0 + step)
        if encounter.hum_due(t0, self.ui.haul_phase_timer):
            self.sound = "hum_winch" if encounter.variant(self.state) == "winch" else "hum"
        if t0 < encounter.NAME[0] <= self.ui.haul_phase_timer:
            self.cue("legendary")  # its chord rises with its name (V1-38)
        if self.ui.haul_phase_timer + 1e-9 >= encounter.SCENE_S:
            self._finish_encounter(hook)

    def _finish_encounter(self, hook) -> None:
        """The scene is over: the book page, with the photo and the release, comes up."""
        encounter.mark_presented(self.state.v2, hook.catch.species)
        self.ui.haul_phase = "card"
        self.ui.haul_phase_timer = 0.0
        self.ui.haul_badge_enabled = not hook.catch.haul_seen
        hook.catch.haul_seen = True

    def _next_haul_hook(self) -> None:
        self.ui.haul_index += 1
        self.ui.haul_timer = 0.0
        self.ui.haul_phase = "rise"
        self.ui.haul_phase_timer = 0.0
        self.ui.haul_legendary = ""
        if self.ui.haul_encounter_only:
            # An instant haul played its legendary's first scene; the summary follows.
            self.ui.haul_encounter_only = False
            self.ui.mode = "check"
            self.ui.check_i = 0
            return
        if self.ui.check_line >= len(self.state.lines) or (
                self.ui.check_line < 0
                or self.ui.haul_index >= len(self.state.lines[self.ui.check_line].hooks)):
            self.ui.mode = "check"
            self.ui.check_i = 0
