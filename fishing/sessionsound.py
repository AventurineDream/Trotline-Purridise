"""Session sound cues and captions: the lake's music and calendar cues, and the caption line.

One of the mixins that make up ``game.Session``. ``Session.tick`` calls ``_tick_soundscape``
and ``_tick_caption`` last each frame, so they see every sound the frame queued; the run
loop reports sounds the mixer played on its own through ``hear_ambient`` (V1-38).
"""

from __future__ import annotations

from . import calendar, soundscape
from .data import hour_of_day
from .reading import reading_seconds

CAPTION_SECONDS = 2.4  # the shortest a sound caption shows; longer ones hold to be read


class SoundMixin:
    """Session mixin: music and calendar cues, and captions for every sound heard."""

    def _tick_soundscape(self) -> None:
        """The lake's music and calendar cues (V1-38): its next piece at dawn and dusk, a Lake Day's
        bell and the cookout's triangle, each once a day."""
        state = self.state
        hour = hour_of_day(state.game_minutes)
        previous, self._heard_hour = self._heard_hour, hour
        if self.ui.mode != "play" or previous is None:
            return
        for mark in (6.0, 19.0):  # dawn, dusk
            if previous < mark <= hour or (previous > hour and (mark > previous or mark <= hour)):
                self.cue(soundscape.MUSIC_CUE)
        day = calendar.day_number(state.game_minutes)
        if calendar.lake_day(state.lake_id, state.game_minutes) is not None and self._heard_days.get("lake_day") != (state.lake_id, day):
            self._heard_days["lake_day"] = (state.lake_id, day)
            self.cue("lake_day")
        if calendar.cookout_active(state.game_minutes) and self._heard_days.get("cookout") != (state.lake_id, day):
            self._heard_days["cookout"] = (state.lake_id, day)
            self.cue("cookout")

    def hear_ambient(self, kind: str) -> None:
        """Caption a sound the mixer played on its own: an ambient call or a song start (V1-38).

        A song start follows the same rule as a call: it is captioned only when no caption
        is showing, so one already on screen, such as a bite's, is never replaced; otherwise
        it is dropped, not queued (#168).

        Args:
            kind: The played sound's ``soundscape`` kind, from ``Audio.take_played``.

        Returns:
            None.

        Side effects:
            Sets ``ui.caption`` and its reading time when captions are on and no caption is
            showing; otherwise does nothing. Safe between ticks: the run loop calls it after
            each frame's audio update.
        """
        from .sketches import heard
        heard(self.state, kind)  # C1: in earshot for a sketch, captioned or not
        settings = self.state.v2.get("settings", {}) if isinstance(self.state.v2, dict) else {}
        if not settings.get("captions", True):
            return
        if self.ui.caption_timer <= 0:
            self.ui.caption = soundscape.caption(kind, self.state)
            self.ui.caption_timer = reading_seconds(self.ui.caption, CAPTION_SECONDS)

    def _tick_caption(self, dt: float) -> None:
        settings = self.state.v2.get("settings", {}) if isinstance(self.state.v2, dict) else {}
        if not settings.get("captions", True):
            self.ui.caption = ""
            self.ui.caption_timer = 0.0
            return
        # The music trigger has no caption; the piece it starts announces itself.
        heard = [kind for kind in (self.sound, *getattr(self, "cues", ()))
                 if kind and kind != soundscape.MUSIC_CUE]
        if heard:
            # The SFX sound wins a shared tick; a cue's caption otherwise (V1-38).
            self.ui.caption = soundscape.caption(heard[0], self.state)
            self.ui.caption_timer = reading_seconds(self.ui.caption, CAPTION_SECONDS)
        elif self.ui.caption_timer > 0:
            self.ui.caption_timer = max(0.0, self.ui.caption_timer - max(0.0, float(dt)))
            if self.ui.caption_timer == 0:
                self.ui.caption = ""
